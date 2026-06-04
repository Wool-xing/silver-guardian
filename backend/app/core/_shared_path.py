"""Resolve _shared/ path — works in monorepo AND standalone GitHub clone.

In monorepo (五个项目/): _shared/ is at grandparent of backend/
In standalone: _shared/ is inside the repo root alongside backend/
"""
import sys
from pathlib import Path

_backend_dir = Path(__file__).resolve().parent.parent  # backend/


def setup_shared_path():
    """Add _shared/ to sys.path. Returns True if found."""
    candidates = [
        _backend_dir.parent / "_shared",           # standalone: subsai/_shared/
        _backend_dir.parent.parent / "_shared",    # monorepo:  五个项目/_shared/
        _backend_dir.parent.parent.parent / "_shared",  # nested monorepo
    ]
    for p in candidates:
        if (p / "i18n.py").exists():
            if str(p.parent) not in sys.path:
                sys.path.insert(0, str(p.parent))
            return True
    return False
