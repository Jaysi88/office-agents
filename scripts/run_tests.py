#!/usr/bin/env python3
"""Run every skill test module and the repository link checks. No third-party packages."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(path: Path):
    name = "office_agents_" + "_".join(path.relative_to(ROOT).with_suffix("").parts)
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    paths = sorted(ROOT.glob("skills/*/tests/test_*.py"))
    paths += sorted((ROOT / "tests").glob("test_*.py"))
    suite = unittest.TestSuite()
    loader = unittest.defaultTestLoader
    for path in paths:
        suite.addTests(loader.loadTestsFromModule(load(path)))
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
