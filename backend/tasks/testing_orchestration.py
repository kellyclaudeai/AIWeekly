"""
AI Weekly - Testing Orchestration Tasks (Story 2.10)
Celery tasks for orchestrating the automated testing pipeline.

Task Workflow:
1. Fetch tool from database (status=pending)
2. Spawn Docker container (Story 2.1)
3. Run Playwright test (Story 2.3)
4. Parse test log JSON
5. Invoke rating agent (Story 2.4)
6. Store rating + test log in database
7. Update tool status to "tested"

Usage:
    # Run single tool test
    from tasks.testing_orchestration import run_tool_test
    result = run_tool_test.delay(tool_id="f47ac10b-58cc-4372-a567-0e02b2c3d479")
    
    # Queue daily batch
    from tasks.testing_orchestration import queue_daily_tests
    queue_daily_tests.delay()
"""

import json
import logging
import os
import sys
from datetime import datetime
from typing import Dict, Optional, Tuple

from celery import Task
from supabase import create_client

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from celery_app import app
from testing.container_manager import TestContainerManager
from testing.rating_agent import RatingAgent
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TestingTask(Task):
    """Base task class with shared state for testing tasks."""
    
    _container_manager = None
    _rating_agent = None
    _supabase_client = None
    
    @property
    def container_manager(self) -> TestContainerManager:
        """Lazy-load container manager (singleton per worker)."""
        if self._container_manager is None:
            self._container_manager = TestContainerManager()
            logger.info("Container manager initialized")
        return self._container_manager
    
    @property
    def rating_agent(self) -> RatingAgent:
        """Lazy-load rating agent (singleton per worker)."""
        if self._rating_agent is None:
            self._rating_agent = RatingAgent()
            logger.info("Rating agent initialized")
        return self._rating_agent
    
    @property
    def supabase(self):
        """Lazy-load Supabase client (singleton per worker)."""
        if self._supabase_client is None:
            url = os.getenv("SUPABASE_URL")
            key = os.getenv("SUPABASE_SERVICE_KEY")
            
            if not url or not key:
                raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set")
            
            self._supabase_client = create_client(url, key)
            logger.info("Supabase client initialized")
        
        return self._supabase_client


@app.task(
    bind=True,
    base=TestingTask,
    max_retries=1,
    default_retry_delay=600,  # 10 minutes
    time_limit=900,  # 15 minutes (10 min test + 5 min overhead)
    soft_time_limit=840,  # 14 minutes soft limit
    name='tasks.testing_orchestration.run_tool_test'
)
def run_tool_test(self, tool_id: str) -> Dict:
    """
    Orchestrate complete testing workflow for a single tool.
    
    Args:
        tool_id: UUID of tool to test
        
    Returns:
        Dict with test results and metadata
        
    Raises:
        Exception: On fatal errors (will trigger retry)
    """
    logger.info(f"Starting test workflow for tool_id={tool_id}")
    
    try:
        # Step 1: Fetch tool from database
        logger.info(f"[1/6] Fetching tool {tool_id} from database")
        tool = _fetch_tool(self.supabase, tool_id)
        
        if not tool:
            error_msg = f"Tool {tool_id} not found in database"
            logger.error(error_msg)
            return {"status": "error", "error": error_msg}
        
        tool_slug = tool.get('slug')
        tool_url = tool.get('url')
        tool_category = tool.get('category', 'other')
        
        logger.info(f"Tool fetched: {tool.get('name')} | slug={tool_slug} | url={tool_url}")
        
        # Check if already tested
        current_status = tool.get('status', 'pending')
        if current_status not in ['pending', 'failed']:
            logger.warning(f"Tool {tool_id} has status '{current_status}', skipping")
            return {"status": "skipped", "reason": f"Tool status is '{current_status}'"}
        
        # Step 2: Spawn Docker container and run Playwright test
        logger.info(f"[2/6] Spawning Docker container for {tool_slug}")
        
        # Build test command (runs test_runner.py inside container)
        test_command = (
            f"python -m testing.test_runner "
            f"--url {tool_url} "
            f"--category {tool_category} "
            f"--slug {tool_slug}"
        )
        
        container_id, exit_code, container_logs = self.container_manager.spawn_container(
            tool_slug=tool_slug,
            test_command=test_command,
            environment={
                'TOOL_ID': tool_id,
                'TOOL_URL': tool_url,
                'CATEGORY': tool_category
            },
            timeout_override=600  # 10 minutes for test execution
        )
        
        if container_id is None:
            error_msg = f"Failed to spawn container for {tool_slug}"
            logger.error(error_msg)
            _mark_tool_failed(self.supabase, tool_id, error_msg)
            return {"status": "error", "error": error_msg}
        
        logger.info(f"Container {container_id} finished with exit_code={exit_code}")
        
        # Step 3: Parse test log JSON from container output
        logger.info(f"[3/6] Parsing test log from container output")
        test_log = _parse_test_log(container_logs)
        
        if not test_log:
            error_msg = f"Failed to parse test log from container output"
            logger.error(error_msg)
            logger.debug(f"Container logs (first 500 chars):\n{container_logs[:500]}")
            _mark_tool_failed(self.supabase, tool_id, error_msg)
            return {"status": "error", "error": error_msg}
        
        logger.info(f"Test log parsed: {len(test_log.get('steps', []))} steps, "
                   f"{len(test_log.get('errors', []))} errors")
        
        # Step 4: Invoke rating agent
        logger.info(f"[4/6] Invoking rating agent for {tool_slug}")
        
        try:
            rating_result = self.rating_agent.analyze_and_rate_sync(
                test_log=test_log,
                tool_url=tool_url,
                category=tool_category
            )
            
            logger.info(f"Rating agent result: {rating_result.get('rating')} "
                       f"(confidence: {rating_result.get('confidence')}%)")
        
        except Exception as rating_error:
            logger.error(f"Rating agent failed: {rating_error}")
            rating_result = {
                "rating": "red",
                "take": f"Rating failed: {str(rating_error)}",
                "confidence": 0,
                "reasoning": "Error during rating analysis"
            }
        
        # Step 5: Store results in database
        logger.info(f"[5/6] Storing test results in database")
        
        test_results_data = {
            "test_log": test_log,
            "rating": rating_result.get("rating"),
            "rating_take": rating_result.get("take"),
            "rating_confidence": rating_result.get("confidence"),
            "rating_reasoning": rating_result.get("reasoning"),
            "container_id": container_id,
            "exit_code": exit_code,
            "tested_at": datetime.utcnow().isoformat()
        }
        
        _store_test_results(self.supabase, tool_id, test_results_data)
        
        # Step 6: Update tool status
        logger.info(f"[6/6] Updating tool status to 'tested'")
        _update_tool_status(self.supabase, tool_id, "tested")
        
        logger.info(f"✅ Test workflow complete for {tool_slug} | rating={rating_result.get('rating')}")
        
        return {
            "status": "success",
            "tool_id": tool_id,
            "tool_slug": tool_slug,
            "rating": rating_result.get("rating"),
            "confidence": rating_result.get("confidence"),
            "exit_code": exit_code,
            "container_id": container_id
        }
    
    except Exception as e:
        logger.error(f"Fatal error in test workflow: {e}", exc_info=True)
        
        # Mark tool as failed in database
        try:
            _mark_tool_failed(self.supabase, tool_id, str(e))
        except Exception as db_error:
            logger.error(f"Failed to mark tool as failed: {db_error}")
        
        # Retry if we have retries left
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying task (attempt {self.request.retries + 1}/{self.max_retries})")
            raise self.retry(exc=e)
        
        return {
            "status": "error",
            "tool_id": tool_id,
            "error": str(e),
            "retries_exhausted": True
        }


@app.task(
    bind=True,
    base=TestingTask,
    name='tasks.testing_orchestration.queue_daily_tests'
)
def queue_daily_tests(self) -> Dict:
    """
    Queue top 25 priority tools for testing (runs daily at 06:00 UTC).
    
    Returns:
        Dict with count of queued tools
    """
    logger.info("Starting daily test batch queue")
    
    try:
        # Fetch top 25 pending tools by priority
        response = self.supabase.table('tools') \
            .select('id, slug, name, priority') \
            .eq('status', 'pending') \
            .order('priority', desc=True) \
            .order('discovered_at', desc=False) \
            .limit(25) \
            .execute()
        
        tools = response.data
        logger.info(f"Found {len(tools)} pending tools to queue")
        
        if not tools:
            logger.info("No pending tools to queue")
            return {"status": "success", "queued_count": 0}
        
        # Queue each tool for testing
        queued_count = 0
        for tool in tools:
            try:
                run_tool_test.delay(tool['id'])
                logger.info(f"Queued tool: {tool['name']} (priority={tool['priority']})")
                queued_count += 1
            except Exception as queue_error:
                logger.error(f"Failed to queue tool {tool['id']}: {queue_error}")
        
        logger.info(f"✅ Daily batch complete: queued {queued_count}/{len(tools)} tools")
        
        return {
            "status": "success",
            "queued_count": queued_count,
            "total_found": len(tools)
        }
    
    except Exception as e:
        logger.error(f"Error in daily batch queue: {e}", exc_info=True)
        return {
            "status": "error",
            "error": str(e)
        }


# Helper Functions

def _fetch_tool(supabase, tool_id: str) -> Optional[Dict]:
    """Fetch tool from database by ID."""
    try:
        response = supabase.table('tools').select('*').eq('id', tool_id).limit(1).execute()
        
        if response.data and len(response.data) > 0:
            return response.data[0]
        
        return None
    except Exception as e:
        logger.error(f"Database error fetching tool: {e}")
        raise


def _parse_test_log(container_logs: str) -> Optional[Dict]:
    """
    Parse test log JSON from container output.
    
    The test_runner.py script outputs JSON to stdout, so we need to extract it
    from the container logs (which may contain other output).
    """
    try:
        # Look for JSON in the logs (test_runner.py outputs JSON at the end)
        # Try to find the last valid JSON object
        lines = container_logs.strip().split('\n')
        
        # Scan from the end backwards to find the first valid JSON
        for i in range(len(lines) - 1, -1, -1):
            line = lines[i].strip()
            if line.startswith('{'):
                try:
                    # Try to parse this line and subsequent lines as JSON
                    json_str = '\n'.join(lines[i:])
                    test_log = json.loads(json_str)
                    
                    # Validate it looks like a test log
                    if 'tool_url' in test_log and 'steps' in test_log:
                        return test_log
                except json.JSONDecodeError:
                    continue
        
        # Fallback: try parsing the entire output as JSON
        return json.loads(container_logs)
    
    except Exception as e:
        logger.error(f"Failed to parse test log JSON: {e}")
        return None


def _store_test_results(supabase, tool_id: str, results: Dict):
    """Store test results in database (updates tool record with test metadata)."""
    try:
        # Update tool record with test results
        update_data = {
            "test_log": results.get("test_log"),
            "rating": results.get("rating"),
            "rating_take": results.get("rating_take"),
            "rating_confidence": results.get("rating_confidence"),
            "rating_reasoning": results.get("rating_reasoning"),
            "tested_at": results.get("tested_at"),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        # Add metadata
        metadata_update = {
            "container_id": results.get("container_id"),
            "exit_code": results.get("exit_code")
        }
        
        # Merge with existing metadata
        tool_response = supabase.table('tools').select('metadata').eq('id', tool_id).limit(1).execute()
        if tool_response.data and len(tool_response.data) > 0:
            existing_metadata = tool_response.data[0].get('metadata', {})
            metadata_update = {**existing_metadata, **metadata_update}
        
        update_data['metadata'] = metadata_update
        
        response = supabase.table('tools').update(update_data).eq('id', tool_id).execute()
        
        if response.data:
            logger.info(f"Test results stored for tool {tool_id}")
        else:
            logger.warning(f"No data returned when storing results for tool {tool_id}")
    
    except Exception as e:
        logger.error(f"Failed to store test results: {e}")
        raise


def _update_tool_status(supabase, tool_id: str, status: str):
    """Update tool status in database."""
    try:
        response = supabase.table('tools').update({
            "status": status,
            "updated_at": datetime.utcnow().isoformat()
        }).eq('id', tool_id).execute()
        
        if response.data:
            logger.info(f"Tool {tool_id} status updated to '{status}'")
        else:
            logger.warning(f"No data returned when updating status for tool {tool_id}")
    
    except Exception as e:
        logger.error(f"Failed to update tool status: {e}")
        raise


def _mark_tool_failed(supabase, tool_id: str, error_message: str):
    """Mark tool as failed in database."""
    try:
        response = supabase.table('tools').update({
            "status": "failed",
            "metadata": {
                "error": error_message,
                "failed_at": datetime.utcnow().isoformat()
            },
            "updated_at": datetime.utcnow().isoformat()
        }).eq('id', tool_id).execute()
        
        if response.data:
            logger.info(f"Tool {tool_id} marked as failed")
    
    except Exception as e:
        logger.error(f"Failed to mark tool as failed: {e}")
