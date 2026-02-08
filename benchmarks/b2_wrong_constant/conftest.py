"""Pytest configuration for benchmark tests."""
import sys
from pathlib import Path

# Add current directory to path so imports work
sys.path.insert(0, str(Path(__file__).parent))
