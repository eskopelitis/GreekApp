"""Shared pytest fixtures and path setup.

Adds the backend root to sys.path so tests can import the application modules
(`config`, `database`, `pipeline.*`, `main`) regardless of where pytest is run.
"""
import os
import sys

# Backend root = parent of this tests/ directory.
BACKEND_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_ROOT not in sys.path:
    sys.path.insert(0, BACKEND_ROOT)
