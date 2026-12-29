import sys
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

def try_pytest():
    try:
        import pytest
    except ImportError:
        return None
    print("Runner: pytest")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=str(ROOT)
    )
    return result.returncode

def try_unittest():
    import unittest
    print("Runner: unittest (pytest غير متوفر)")
    loader = unittest.TestLoader()
    suite = loader.discover(
        start_dir=str(ROOT / "tests"),
        pattern="test_*.py",
        top_level_dir=str(ROOT)
    )
    total = suite.countTestCases()
    print(f"Discovered tests: {total}")
    if total == 0:
        print("ERROR: No tests discovered.")
        return 2
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1

def main():
    print("=" * 45)
    print("ULTRON - AUTOMATED TEST RUNNER")
    print("=" * 45)
    code = try_pytest()
    if code is None:
        code = try_unittest()
    print("=" * 45)
    print(f"Exit code: {code}")
    print("=" * 45)
    return code

if __name__ == "__main__":
    sys.exit(main())
