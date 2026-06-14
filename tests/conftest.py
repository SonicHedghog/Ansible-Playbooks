"""Shared helpers for loading skill modules by file path."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / ".github" / "skills"

# Track which scripts dirs have been added to sys.path
_added_paths: list[str] = []


def _load_module(name: str, file_path: Path) -> ModuleType:
    """Import a Python module from an absolute file path under a unique name."""
    spec = importlib.util.spec_from_file_location(name, file_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load_skill_module(skill: str, dotted_path: str) -> ModuleType:
    """Load ``dotted_path`` from ``.github/skills/<skill>/scripts/``.

    Temporarily puts the skill's scripts directory at the front of
    ``sys.path`` and clears any cached bare package names (``utils``,
    ``git_providers``) so that the module's own internal imports resolve
    to the correct skill copy.

    Example::

        mod = load_skill_module("fix-pipeline", "utils.error_signature")
    """
    parts = dotted_path.split(".")
    file_path = SKILLS_DIR / skill / "scripts" / Path(*parts[:-1]) / f"{parts[-1]}.py"
    unique_name = f"_skill_{skill.replace('-', '_')}_{dotted_path}"

    scripts_dir = str(SKILLS_DIR / skill / "scripts")

    # Remove other skills' scripts dirs from sys.path to avoid cross-imports
    for prev in _added_paths:
        if prev in sys.path:
            sys.path.remove(prev)
    _added_paths.clear()

    # Add this skill's scripts dir at the front
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    _added_paths.append(scripts_dir)

    # Clear cached bare package names that could resolve to a different skill
    for mod_name in list(sys.modules):
        if mod_name in ("utils", "git_providers") or mod_name.startswith(("utils.", "git_providers.")):
            del sys.modules[mod_name]

    return _load_module(unique_name, file_path)
