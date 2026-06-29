"""Shared test fixtures and configuration for Driftly backend tests."""

import sys
from pathlib import Path

# Ensure the backend root is on sys.path for imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
