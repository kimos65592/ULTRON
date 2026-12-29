
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

def main():
    print("=" * 45)
    print("ULTRON - AUTOMATED TEST RUNNER")
    print("=" * 45)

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

    runner = unittest.TextTestRunner(
        verbosity=2
    )

    result = runner.run(suite)

    print("\n" + "=" * 45)
    print(f"Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failed: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("=" * 45)

    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
