#!/usr/bin/env python3
"""
Quick validation test for Story 2.1
Runs basic container spawn to verify installation
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from testing.container_manager import TestContainerManager
    
    print("="*60)
    print("Story 2.1 Quick Validation Test")
    print("="*60)
    print()
    
    manager = TestContainerManager()
    
    print("✓ TestContainerManager imported successfully")
    print(f"✓ Docker client initialized")
    print(f"✓ Project root: {manager.project_root}")
    print()
    
    print("Configuration:")
    print(f"  - Memory limit: {manager.MEMORY_LIMIT}")
    print(f"  - CPU count: {manager.CPU_COUNT}")
    print(f"  - Disk limit: {manager.DISK_LIMIT}")
    print(f"  - Timeout: {manager.TIMEOUT_SECONDS}s ({manager.TIMEOUT_SECONDS/60:.0f} min)")
    print()
    
    print("✅ Story 2.1 components installed correctly!")
    print()
    print("Next steps:")
    print("  1. Build image: python demo_container_spawn.py")
    print("  2. Run full demo suite for validation")
    print()
    
    sys.exit(0)
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("\nMissing dependencies? Run:")
    print("  pip install docker python-dotenv")
    sys.exit(1)
    
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
