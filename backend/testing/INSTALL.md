# Story 2.1 Installation & Validation Guide

## Prerequisites

1. **Docker** - Install Docker Desktop or Docker Engine
   ```bash
   # macOS
   brew install --cask docker
   
   # Or download from: https://www.docker.com/products/docker-desktop
   ```

2. **Python 3.11+**
   ```bash
   python3 --version  # Should be 3.11 or higher
   ```

## Installation Steps

### 1. Install Python Dependencies

```bash
cd /Users/austenallred/clawd/bmad-factory/projects/aiweekly/backend
pip3 install docker==7.0.0 python-dotenv
```

### 2. Verify Installation

```bash
python3 testing/quick_test.py
```

Expected output:
```
============================================================
Story 2.1 Quick Validation Test
============================================================

✓ TestContainerManager imported successfully
✓ Docker client initialized
✓ Project root: /Users/austenallred/clawd/bmad-factory/projects/aiweekly/backend

Configuration:
  - Memory limit: 2g
  - CPU count: 2
  - Disk limit: 10g
  - Timeout: 3600s (60 min)

✅ Story 2.1 components installed correctly!
```

### 3. Run Full Validation (Optional)

```bash
cd testing
python3 demo_container_spawn.py
```

This runs 6 comprehensive demos (takes ~3-5 minutes):
1. ✅ Basic Container Spawn
2. ✅ Timeout Handling (60-min limit)
3. ✅ Resource Limits (2GB RAM, 2 vCPU)
4. ✅ Screenshot Capture
5. ✅ Exit Code Capture (0/1/124)
6. ✅ Container Cleanup

## Troubleshooting

### "Docker daemon not running"

```bash
# macOS - Open Docker Desktop
open -a Docker

# Linux - Start Docker service
sudo systemctl start docker

# Verify Docker is running
docker ps
```

### "Permission denied"

```bash
# Add user to docker group (Linux)
sudo usermod -aG docker $USER
# Then logout and login again

# macOS - Docker Desktop handles permissions automatically
```

### "Module 'docker' not found"

```bash
# Install Docker SDK for Python
pip3 install docker==7.0.0

# Verify installation
python3 -c "import docker; print(docker.__version__)"
```

## What's Next?

Story 2.1 is complete! Ready for:
- **Story 2.2:** Database schema for test logs
- **Story 2.3:** Playwright automation scripts
- **Story 2.10:** Celery orchestration

## Quick Reference

**Start Docker:**
```bash
open -a Docker  # macOS
```

**Quick test:**
```bash
python3 backend/testing/quick_test.py
```

**Full validation:**
```bash
python3 backend/testing/demo_container_spawn.py
```

**Usage in code:**
```python
from testing.container_manager import TestContainerManager

manager = TestContainerManager()
manager.build_image()

container_id, exit_code, logs = manager.spawn_container(
    tool_slug="test-tool",
    test_command="python /app/test_scripts/demo_test.py"
)
```

---

**Questions?** See `backend/testing/README.md` for comprehensive documentation.
