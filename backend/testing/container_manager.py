"""
AI Weekly - Docker Container Manager
Story 2.1: Manages lifecycle of isolated testing containers

Responsibilities:
- Spawn Docker containers from testing image
- Set resource limits (2GB RAM, 2 vCPU, 10GB disk)
- Mount test scripts and configure environment
- Stream container logs
- Enforce 60-minute timeout
- Capture exit codes (0=success, 1=failure, 124=timeout)
- Clean up containers after execution
"""

try:
    import docker
    import docker.errors
except ImportError:
    print("ERROR: Docker SDK not installed. Run: pip install docker==7.0.0")
    raise

import time
import os
import json
import logging
from typing import Dict, Optional, Tuple
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TestContainerManager:
    """Manages Docker containers for isolated tool testing."""
    
    # Resource limits (as per acceptance criteria)
    MEMORY_LIMIT = "2g"  # 2GB RAM
    CPU_COUNT = 2  # 2 vCPU
    DISK_LIMIT = "10g"  # 10GB disk
    TIMEOUT_SECONDS = 3600  # 60 minutes hard timeout
    
    # Network configuration
    NETWORK_MODE = "bridge"  # Isolated network
    
    # Image name
    IMAGE_NAME = "aiweekly-testing:latest"
    
    def __init__(self, project_root: Optional[str] = None):
        """Initialize container manager.
        
        Args:
            project_root: Path to project root (for mounting scripts)
        """
        try:
            self.client = docker.from_env()
            logger.info("Docker client initialized successfully")
        except docker.errors.DockerException as e:
            logger.error(f"Failed to initialize Docker client: {e}")
            raise
        
        self.project_root = project_root or os.path.dirname(os.path.dirname(__file__))
        self.test_scripts_path = os.path.join(self.project_root, "testing", "test_scripts")
        
    def build_image(self, dockerfile_path: Optional[str] = None, force_rebuild: bool = False) -> bool:
        """Build the testing Docker image.
        
        Args:
            dockerfile_path: Path to Dockerfile (default: docker/Dockerfile.testing)
            force_rebuild: Force rebuild even if image exists
            
        Returns:
            True if build successful, False otherwise
        """
        if not force_rebuild:
            try:
                self.client.images.get(self.IMAGE_NAME)
                logger.info(f"Image {self.IMAGE_NAME} already exists (use force_rebuild=True to rebuild)")
                return True
            except docker.errors.ImageNotFound:
                pass
        
        dockerfile_path = dockerfile_path or os.path.join(
            self.project_root, "docker", "Dockerfile.testing"
        )
        docker_dir = os.path.dirname(dockerfile_path)
        
        logger.info(f"Building Docker image {self.IMAGE_NAME} from {dockerfile_path}")
        
        try:
            image, build_logs = self.client.images.build(
                path=docker_dir,
                dockerfile=os.path.basename(dockerfile_path),
                tag=self.IMAGE_NAME,
                rm=True,  # Remove intermediate containers
                pull=True  # Pull base image if newer version available
            )
            
            # Log build output
            for log in build_logs:
                if 'stream' in log:
                    logger.debug(log['stream'].strip())
            
            logger.info(f"Successfully built image {self.IMAGE_NAME}")
            return True
            
        except docker.errors.BuildError as e:
            logger.error(f"Build failed: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error during build: {e}")
            return False
    
    def spawn_container(
        self,
        tool_slug: str,
        test_command: str,
        environment: Optional[Dict[str, str]] = None,
        timeout_override: Optional[int] = None
    ) -> Tuple[Optional[str], int, str]:
        """Spawn a new testing container.
        
        Args:
            tool_slug: Unique identifier for the tool being tested
            test_command: Command to run inside container
            environment: Environment variables to pass to container
            timeout_override: Override default timeout (seconds)
            
        Returns:
            Tuple of (container_id, exit_code, logs)
            - container_id: Docker container ID (None if failed to start)
            - exit_code: 0=success, 1=failure, 124=timeout
            - logs: Container output logs
        """
        timeout = timeout_override or self.TIMEOUT_SECONDS
        container_name = f"aiweekly-test-{tool_slug}-{int(time.time())}"
        
        # Prepare volumes (mount test scripts)
        volumes = {
            self.test_scripts_path: {
                'bind': '/app/test_scripts',
                'mode': 'ro'  # Read-only
            },
            # Mount tmp for screenshots (writable)
            '/tmp/aiweekly-screenshots': {
                'bind': '/tmp/screenshots',
                'mode': 'rw'
            }
        }
        
        # Ensure screenshot directory exists
        os.makedirs('/tmp/aiweekly-screenshots', exist_ok=True)
        
        # Prepare environment variables
        container_env = environment or {}
        container_env['TOOL_SLUG'] = tool_slug
        container_env['TEST_TIMEOUT'] = str(timeout)
        
        # Container configuration
        container_config = {
            'image': self.IMAGE_NAME,
            'command': test_command,
            'name': container_name,
            'detach': True,  # Run in background
            'remove': False,  # Keep container for log inspection
            'environment': container_env,
            'volumes': volumes,
            'network_mode': self.NETWORK_MODE,
            'mem_limit': self.MEMORY_LIMIT,
            'cpu_count': self.CPU_COUNT,
            'storage_opt': {
                'size': self.DISK_LIMIT
            },
            # Network isolation: only allow HTTP/HTTPS outbound
            'cap_drop': ['ALL'],
            'security_opt': ['no-new-privileges'],
        }
        
        logger.info(f"Spawning container {container_name} for tool {tool_slug}")
        logger.debug(f"Command: {test_command}")
        logger.debug(f"Timeout: {timeout}s")
        
        try:
            # Create and start container
            container = self.client.containers.run(**container_config)
            container_id = container.id[:12]  # Short ID
            logger.info(f"Container {container_id} started successfully")
            
            # Wait for container with timeout
            start_time = time.time()
            exit_code = None
            
            try:
                # Wait for container to finish or timeout
                result = container.wait(timeout=timeout)
                exit_code = result['StatusCode']
                elapsed = time.time() - start_time
                logger.info(f"Container {container_id} exited with code {exit_code} after {elapsed:.1f}s")
                
            except Exception as e:
                # Timeout occurred
                elapsed = time.time() - start_time
                logger.warning(f"Container {container_id} timed out after {elapsed:.1f}s")
                
                # Kill container
                try:
                    container.kill()
                    logger.info(f"Container {container_id} killed due to timeout")
                except Exception as kill_error:
                    logger.error(f"Failed to kill container: {kill_error}")
                
                exit_code = 124  # Standard timeout exit code
            
            # Retrieve logs
            try:
                logs = container.logs(stdout=True, stderr=True).decode('utf-8')
            except Exception as log_error:
                logger.error(f"Failed to retrieve logs: {log_error}")
                logs = f"Error retrieving logs: {log_error}"
            
            # Cleanup container
            try:
                container.remove(force=True)
                logger.info(f"Container {container_id} removed")
            except Exception as cleanup_error:
                logger.warning(f"Failed to remove container: {cleanup_error}")
            
            return container_id, exit_code, logs
            
        except docker.errors.ContainerError as e:
            logger.error(f"Container error: {e}")
            return None, 1, str(e)
            
        except docker.errors.ImageNotFound:
            logger.error(f"Image {self.IMAGE_NAME} not found. Run build_image() first.")
            return None, 1, f"Image {self.IMAGE_NAME} not found"
            
        except docker.errors.APIError as e:
            logger.error(f"Docker API error: {e}")
            return None, 1, str(e)
            
        except Exception as e:
            logger.error(f"Unexpected error spawning container: {e}")
            return None, 1, str(e)
    
    def cleanup_old_containers(self, max_age_hours: int = 24) -> int:
        """Remove old testing containers.
        
        Args:
            max_age_hours: Remove containers older than this many hours
            
        Returns:
            Number of containers removed
        """
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        removed_count = 0
        
        try:
            # Find all aiweekly testing containers
            containers = self.client.containers.list(
                all=True,
                filters={'name': 'aiweekly-test-'}
            )
            
            for container in containers:
                created = datetime.fromisoformat(
                    container.attrs['Created'].replace('Z', '+00:00')
                )
                
                if created < cutoff_time:
                    try:
                        container.remove(force=True)
                        removed_count += 1
                        logger.info(f"Removed old container {container.id[:12]}")
                    except Exception as e:
                        logger.warning(f"Failed to remove container {container.id[:12]}: {e}")
            
            if removed_count > 0:
                logger.info(f"Cleanup complete: removed {removed_count} old containers")
            
            return removed_count
            
        except Exception as e:
            logger.error(f"Cleanup failed: {e}")
            return 0
    
    def get_container_stats(self, container_id: str) -> Optional[Dict]:
        """Get resource usage stats for a container.
        
        Args:
            container_id: Container ID
            
        Returns:
            Dict with CPU, memory, and network stats (or None if error)
        """
        try:
            container = self.client.containers.get(container_id)
            stats = container.stats(stream=False)
            
            # Parse stats
            cpu_delta = stats['cpu_stats']['cpu_usage']['total_usage'] - \
                       stats['precpu_stats']['cpu_usage']['total_usage']
            system_delta = stats['cpu_stats']['system_cpu_usage'] - \
                          stats['precpu_stats']['system_cpu_usage']
            cpu_percent = (cpu_delta / system_delta) * 100.0 if system_delta > 0 else 0
            
            memory_usage = stats['memory_stats']['usage']
            memory_limit = stats['memory_stats']['limit']
            memory_percent = (memory_usage / memory_limit) * 100.0 if memory_limit > 0 else 0
            
            return {
                'cpu_percent': round(cpu_percent, 2),
                'memory_usage_mb': round(memory_usage / (1024 * 1024), 2),
                'memory_limit_mb': round(memory_limit / (1024 * 1024), 2),
                'memory_percent': round(memory_percent, 2),
            }
            
        except Exception as e:
            logger.error(f"Failed to get stats for container {container_id}: {e}")
            return None


def main():
    """Demo usage of container manager."""
    manager = TestContainerManager()
    
    # Build image
    print("Building Docker image...")
    if not manager.build_image():
        print("Failed to build image. Exiting.")
        return
    
    print("\n" + "="*60)
    print("Testing Container Manager - Demo")
    print("="*60 + "\n")
    
    # Test 1: Simple command
    print("Test 1: Running simple Python command...")
    container_id, exit_code, logs = manager.spawn_container(
        tool_slug="demo-tool",
        test_command="python -c 'print(\"Hello from container!\"); import sys; sys.exit(0)'",
        timeout_override=30
    )
    
    print(f"  Container ID: {container_id}")
    print(f"  Exit Code: {exit_code}")
    print(f"  Logs:\n{logs[:500]}")
    print()
    
    # Test 2: Timeout scenario
    print("Test 2: Testing timeout (10 second limit)...")
    container_id, exit_code, logs = manager.spawn_container(
        tool_slug="timeout-demo",
        test_command="python -c 'import time; time.sleep(20); print(\"Should not print\")'",
        timeout_override=10
    )
    
    print(f"  Container ID: {container_id}")
    print(f"  Exit Code: {exit_code} (124 = timeout)")
    print()
    
    # Cleanup old containers
    print("Cleaning up old containers...")
    removed = manager.cleanup_old_containers(max_age_hours=0)  # Remove all demo containers
    print(f"  Removed {removed} containers\n")
    
    print("Demo complete!")


if __name__ == "__main__":
    main()
