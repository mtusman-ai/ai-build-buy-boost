"""Add the repository root to sys.path so that `model` is importable from any directory."""

from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
