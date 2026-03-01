#!/usr/bin/env python3
"""
AI Weekly - Traffic-Light Rating Agent (Story 2.4)
LLM-powered agent that analyzes test logs and screenshots to assign traffic-light ratings.

Ratings:
- 🟢 Green: Install <5 min, core functionality works, no major errors
- 🟡 Yellow: Install >5 min OR complex setup OR limited use cases OR minor bugs
- 🔴 Red: Broken, inaccessible, vaporware, or not functional

Usage:
    python rating_agent.py --test-log test_log.json --tool-id <uuid>
    
Or programmatically:
    from rating_agent import RatingAgent
    agent = RatingAgent()
    result = await agent.analyze_and_rate(test_log_data, tool_id)
"""

import argparse
import asyncio
import json
import logging
import os
import sys
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

import openai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class RatingAgent:
    """
    LLM-powered agent that analyzes test logs and assigns traffic-light ratings.
    """
    
    # Model configuration
    MODEL = "gpt-4-turbo-2024-04-09"
    MAX_TOKENS = 1000
    TEMPERATURE = 0.2  # Lower temperature for more consistent ratings
    
    # Confidence threshold for manual review
    CONFIDENCE_THRESHOLD = 70
    
    # Token optimization: truncate logs if they exceed this
    MAX_LOG_TOKENS = 10000
    
    def __init__(self, openai_api_key: Optional[str] = None):
        """
        Initialize the rating agent.
        
        Args:
            openai_api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
        """
        self.api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY must be set in environment or passed as argument")
        
        openai.api_key = self.api_key
        logger.info("RatingAgent initialized with GPT-4 Turbo")
    
    def _build_prompt(self, test_log: Dict, tool_url: str, category: str) -> str:
        """
        Build structured prompt for GPT-4 Turbo with few-shot learning examples.
        
        Args:
            test_log: Test log data from test_runner.py
            tool_url: URL of the tool being tested
            category: Tool category (code, image, data, api, other)
            
        Returns:
            Formatted prompt string
        """
        # Extract key metrics
        duration_seconds = test_log.get("duration_ms", 0) / 1000
        exit_code = test_log.get("exit_code", 0)
        steps = test_log.get("steps", [])
        observations = test_log.get("observations", [])
        errors = test_log.get("errors", [])
        screenshots = test_log.get("screenshots", [])
        
        # Truncate logs if too long (token optimization)
        steps_str = json.dumps(steps[:20], indent=2)  # First 20 steps
        observations_str = "\n".join(observations[:15])  # First 15 observations
        errors_str = json.dumps(errors[:10], indent=2)  # First 10 errors
        
        prompt = f"""You are an expert AI tool reviewer for AI Weekly. Your job is to analyze test logs and assign a traffic-light rating with a brief explanation.

**Rating Criteria:**
- 🟢 **Green**: Install/setup took <5 minutes, core functionality works well, no major errors
- 🟡 **Yellow**: Install/setup took >5 minutes OR complex setup process OR limited use cases OR minor bugs that don't prevent core usage
- 🔴 **Red**: Broken, inaccessible, returns errors, vaporware, or fundamentally not functional

**Few-Shot Examples:**

**Example 1: Green Rating**
Tool: ChatGPT
Duration: 3 minutes
Exit Code: 0
Observations: "Page loaded quickly", "Login was seamless", "Response generated with high quality"
Errors: []
→ Rating: green
→ Take: "ChatGPT delivers exceptional conversational AI with minimal setup. The interface is intuitive and responses are consistently high-quality across various use cases."
→ Confidence: 95
→ Reasoning: "Fast setup, no errors, excellent functionality observed."

**Example 2: Green Rating**
Tool: GitHub Copilot
Duration: 4 minutes
Exit Code: 0
Observations: "Extension installed smoothly", "Authentication straightforward", "Code suggestions accurate"
Errors: []
→ Rating: green
→ Take: "GitHub Copilot provides fast and accurate code completions that significantly boost developer productivity. Installation is straightforward and integration with VS Code is seamless."
→ Confidence: 92
→ Reasoning: "Quick installation, smooth authentication, core features work excellently."

**Example 3: Green Rating**
Tool: Perplexity AI
Duration: 2 minutes
Exit Code: 0
Observations: "Loaded instantly", "Search interface clean", "Results well-sourced"
Errors: []
→ Rating: green
→ Take: "Perplexity AI offers a streamlined search experience with properly cited sources. The interface is clean and results are impressively accurate with minimal setup required."
→ Confidence: 93
→ Reasoning: "Very fast, no friction, excellent results quality."

**Example 4: Yellow Rating**
Tool: Midjourney
Duration: 7 minutes
Exit Code: 0
Observations: "Requires Discord account", "Queue wait times", "Image quality excellent once generated", "Prompt syntax learning curve"
Errors: ["Rate limit warning during testing"]
→ Rating: yellow
→ Take: "Midjourney generates stunning AI images but requires Discord for access which adds friction. The learning curve for prompting is steeper than competitors and rate limits can interrupt workflow."
→ Confidence: 78
→ Reasoning: "Takes longer than 5 minutes with Discord setup, has friction points, but core functionality strong."

**Example 5: Yellow Rating**
Tool: Stable Diffusion Web UI
Duration: 12 minutes
Exit Code: 0
Observations: "Requires Python environment setup", "Model download needed", "Complex configuration", "Results are good once running"
Errors: ["Initial model download timeout", "CUDA setup warnings"]
→ Rating: yellow
→ Take: "Stable Diffusion Web UI offers powerful image generation but requires significant technical setup including Python environment and model downloads. Best suited for users comfortable with command-line tools."
→ Confidence: 82
→ Reasoning: "Complex setup process >5 minutes, technical requirements, but functional once configured."

**Example 6: Yellow Rating**
Tool: LangChain Framework
Duration: 8 minutes
Exit Code: 0
Observations: "Documentation dense", "Many dependencies to install", "Examples work but require customization"
Errors: ["Deprecated API warnings", "Version conflicts in dependencies"]
→ Rating: yellow
→ Take: "LangChain provides a comprehensive framework for LLM applications but has a steep learning curve and dependency management can be challenging. Best for developers building complex AI systems."
→ Confidence: 75
→ Reasoning: "Complex setup, learning curve, dependency issues, but core capabilities work."

**Example 7: Red Rating**
Tool: New AI Tool
Duration: 1.5 minutes
Exit Code: 1
Observations: ["Landing page CSS broken", "JavaScript errors in console", "Multiple 404 errors"]
Errors: ["Cannot read property 'addEventListener' of null", "Form submission returned 500 Internal Server Error", "Page unresponsive"]
→ Rating: red
→ Take: "New AI Tool failed to load properly during testing with broken styling and JavaScript errors. The signup process encountered multiple errors making it completely unusable in its current state."
→ Confidence: 85
→ Reasoning: "Site fundamentally broken, multiple critical errors, unusable."

**Example 8: Red Rating**
Tool: Broken API Service
Duration: 0.5 minutes
Exit Code: 1
Observations: ["API endpoint unreachable", "Documentation link 404"]
Errors: ["Connection timeout", "DNS resolution failed", "Service unavailable"]
→ Rating: red
→ Take: "Broken API Service appears to be offline or inaccessible. All API endpoints returned connection errors and documentation is unavailable, indicating the service may be abandoned."
→ Confidence: 90
→ Reasoning: "Service completely inaccessible, all requests fail, appears abandoned."

**Example 9: Red Rating**
Tool: Vaporware Tool
Duration: 3 minutes
Exit Code: 0
Observations: ["Landing page loads", "Signup button redirects to 'Coming Soon' page", "No actual product available"]
Errors: ["Feature pages return 404", "Demo link broken"]
→ Rating: red
→ Take: "Vaporware Tool is essentially a landing page with no functional product available. All feature links are broken and the signup process leads to a 'Coming Soon' message."
→ Confidence: 88
→ Reasoning: "No functional product exists, just marketing page, qualifies as vaporware."

---

**Now analyze this test:**

Tool URL: {tool_url}
Category: {category}
Test Duration: {duration_seconds:.1f} seconds ({duration_seconds/60:.1f} minutes)
Exit Code: {exit_code}

**Test Steps:**
{steps_str}

**Observations:**
{observations_str}

**Errors:**
{errors_str}

**Screenshots Available:** {len(screenshots)}

**Your Response (JSON only):**
Analyze the test results and provide your rating in this exact JSON format:
{{
  "rating": "green" | "yellow" | "red",
  "one_sentence_take": "2-3 sentences explaining the rating",
  "confidence": 0-100,
  "reasoning": "Brief explanation of why you chose this rating"
}}

Rules:
- one_sentence_take must be 2-3 sentences max, clear and informative
- confidence is 0-100, be honest about uncertainty
- reasoning explains your decision-making process
- Consider duration, errors, observations, and exit code
- Be consistent with the examples provided
"""
        return prompt
    
    async def _call_gpt4_turbo(self, prompt: str) -> Dict:
        """
        Call GPT-4 Turbo API with structured prompt.
        
        Args:
            prompt: Formatted prompt string
            
        Returns:
            Parsed JSON response from GPT-4 Turbo
        """
        try:
            logger.info(f"Calling GPT-4 Turbo (model: {self.MODEL})")
            
            response = await asyncio.to_thread(
                openai.chat.completions.create,
                model=self.MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert AI tool reviewer. You analyze test logs and provide traffic-light ratings in JSON format."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=self.MAX_TOKENS,
                temperature=self.TEMPERATURE,
                response_format={"type": "json_object"}  # Ensure JSON response
            )
            
            # Extract content
            content = response.choices[0].message.content
            logger.info(f"GPT-4 Turbo response received: {len(content)} chars")
            
            # Parse JSON
            result = json.loads(content)
            
            # Validate required fields
            required_fields = ["rating", "one_sentence_take", "confidence", "reasoning"]
            for field in required_fields:
                if field not in result:
                    raise ValueError(f"Missing required field: {field}")
            
            # Validate rating value
            if result["rating"] not in ["green", "yellow", "red"]:
                raise ValueError(f"Invalid rating value: {result['rating']}")
            
            # Validate confidence range
            if not 0 <= result["confidence"] <= 100:
                raise ValueError(f"Confidence must be 0-100, got: {result['confidence']}")
            
            logger.info(f"Rating: {result['rating']}, Confidence: {result['confidence']}")
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse GPT-4 Turbo response as JSON: {e}")
            raise
        except Exception as e:
            logger.error(f"GPT-4 Turbo API call failed: {e}")
            raise
    
    async def analyze_and_rate(
        self,
        test_log: Dict,
        tool_id: str,
        tool_url: Optional[str] = None,
        category: Optional[str] = None
    ) -> Dict:
        """
        Analyze test log and assign traffic-light rating.
        
        Args:
            test_log: Test log data from test_runner.py
            tool_id: UUID of the tool being rated
            tool_url: URL of the tool (extracted from test_log if not provided)
            category: Tool category (extracted from test_log if not provided)
            
        Returns:
            Dict with rating, one_sentence_take, confidence, reasoning, needs_review
        """
        # Extract metadata from test log
        tool_url = tool_url or test_log.get("tool_url", "unknown")
        category = category or test_log.get("category", "other")
        
        logger.info(f"Analyzing test for: {tool_url} (category: {category})")
        
        # Build prompt
        prompt = self._build_prompt(test_log, tool_url, category)
        
        # Call GPT-4 Turbo
        try:
            result = await self._call_gpt4_turbo(prompt)
        except Exception as e:
            logger.error(f"LLM call failed, marking as pending_review: {e}")
            return {
                "rating": "pending_review",
                "one_sentence_take": f"Automated rating failed due to LLM timeout or error. Manual review required. Error: {str(e)[:100]}",
                "confidence": 0,
                "reasoning": f"LLM call failed: {str(e)}",
                "needs_review": True
            }
        
        # Check confidence threshold
        needs_review = result["confidence"] < self.CONFIDENCE_THRESHOLD
        result["needs_review"] = needs_review
        
        if needs_review:
            logger.warning(
                f"Low confidence rating ({result['confidence']}%) - flagged for manual review"
            )
        
        return result
    
    def analyze_and_rate_sync(
        self,
        test_log: Dict,
        tool_url: str,
        category: str = "other"
    ) -> Dict:
        """
        Synchronous wrapper for analyze_and_rate (for use in Celery tasks).
        
        Args:
            test_log: Test log data from test_runner.py
            tool_url: URL of the tool being rated
            category: Tool category
            
        Returns:
            Dict with rating, one_sentence_take, confidence, reasoning, needs_review
        """
        import asyncio
        
        # Run async function in sync context
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        return loop.run_until_complete(
            self.analyze_and_rate(test_log, tool_url, tool_url, category)
        )
    
    def _prepare_database_payload(
        self,
        tool_id: str,
        rating_result: Dict,
        test_log: Dict
    ) -> tuple[Dict, Dict]:
        """
        Prepare payloads for database insertion.
        
        Args:
            tool_id: UUID of the tool
            rating_result: Result from analyze_and_rate()
            test_log: Original test log
            
        Returns:
            Tuple of (rating_payload, test_log_payload)
        """
        # Rating payload
        rating_payload = {
            "tool_id": tool_id,
            "rating": rating_result["rating"],
            "one_sentence_take": rating_result["one_sentence_take"],
            "test_duration_seconds": int(test_log.get("duration_ms", 0) / 1000),
            "confidence_score": rating_result["confidence"],
            "tested_at": test_log.get("tested_at", datetime.utcnow().isoformat()),
            "tested_by": "ai_agent",
            "is_published": False,  # Always start unpublished
        }
        
        # Test log payload (will be populated after rating is inserted)
        test_log_payload = {
            # rating_id will be added after rating insertion
            "log_data": test_log,
            "screenshots": test_log.get("screenshots", []),
            "execution_time_ms": test_log.get("duration_ms", 0),
            "container_id": test_log.get("container_id"),
            "exit_code": test_log.get("exit_code", 0),
            "error_message": None if not test_log.get("errors") else json.dumps(test_log.get("errors"))
        }
        
        return rating_payload, test_log_payload
    
    async def store_rating(
        self,
        tool_id: str,
        rating_result: Dict,
        test_log: Dict,
        db_client = None
    ) -> Dict:
        """
        Store rating and test log in database.
        
        Args:
            tool_id: UUID of the tool
            rating_result: Result from analyze_and_rate()
            test_log: Original test log
            db_client: Database client (optional, will create if not provided)
            
        Returns:
            Dict with rating_id and test_log_id
        """
        # Import database utilities
        from ..utils.database import Database
        
        if db_client is None:
            db_client = Database()
        
        # Prepare payloads
        rating_payload, test_log_payload = self._prepare_database_payload(
            tool_id, rating_result, test_log
        )
        
        logger.info(f"Storing rating for tool {tool_id}: {rating_result['rating']}")
        
        try:
            # Insert rating
            rating_response = db_client.client.table('ratings').insert(rating_payload).execute()
            
            if not rating_response.data or len(rating_response.data) == 0:
                raise Exception("Failed to insert rating: no data returned")
            
            rating_id = rating_response.data[0]['id']
            logger.info(f"Rating stored with ID: {rating_id}")
            
            # Add rating_id to test log payload
            test_log_payload['rating_id'] = rating_id
            
            # Insert test log
            test_log_response = db_client.client.table('test_logs').insert(test_log_payload).execute()
            
            if not test_log_response.data or len(test_log_response.data) == 0:
                raise Exception("Failed to insert test log: no data returned")
            
            test_log_id = test_log_response.data[0]['id']
            logger.info(f"Test log stored with ID: {test_log_id}")
            
            return {
                "rating_id": rating_id,
                "test_log_id": test_log_id,
                "rating": rating_result["rating"],
                "confidence": rating_result["confidence"],
                "needs_review": rating_result["needs_review"]
            }
            
        except Exception as e:
            logger.error(f"Database insertion failed: {e}")
            raise


async def main():
    """CLI entry point"""
    parser = argparse.ArgumentParser(
        description="AI Weekly Traffic-Light Rating Agent (Story 2.4)"
    )
    parser.add_argument(
        "--test-log",
        required=True,
        help="Path to test log JSON file from test_runner.py"
    )
    parser.add_argument(
        "--tool-id",
        required=True,
        help="UUID of the tool being rated"
    )
    parser.add_argument(
        "--store",
        action="store_true",
        help="Store rating in database (requires SUPABASE credentials)"
    )
    parser.add_argument(
        "--output",
        help="Output file for rating result (JSON)"
    )
    
    args = parser.parse_args()
    
    # Load test log
    with open(args.test_log, 'r') as f:
        test_log = json.load(f)
    
    # Initialize agent
    agent = RatingAgent()
    
    # Analyze and rate
    result = await agent.analyze_and_rate(test_log, args.tool_id)
    
    logger.info(f"Rating Result: {json.dumps(result, indent=2)}")
    
    # Store in database if requested
    if args.store:
        logger.info("Storing rating in database...")
        db_result = await agent.store_rating(args.tool_id, result, test_log)
        result["database"] = db_result
    
    # Write output file if specified
    if args.output:
        with open(args.output, 'w') as f:
            json.dumps(result, f, indent=2)
        logger.info(f"Rating result written to: {args.output}")
    
    # Print result
    print(json.dumps(result, indent=2))
    
    # Exit with code based on needs_review
    sys.exit(1 if result["needs_review"] else 0)


if __name__ == "__main__":
    asyncio.run(main())
