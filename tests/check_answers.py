"""Check the answers of the slider-crank program (lab 01, variant 10).

Usage: python3 tests/check_answers.py ./solution

Exit code: 0 - all tests passed, 1 - at least one test failed.
"""

import re
import subprocess
import sys

TIMEOUT_SECONDS = 10

# Tolerance from the lab 01 guide: |actual - expected| <= 1e-6 * max(1, |expected|)
RELATIVE_TOLERANCE = 1e-6

# The input order is: r (cm), l (cm), t (s), phi (degrees).
# The expected answers do NOT come from the program, see README.md.
TESTS = [
    {
        "name": "TEST 1",
        "source": "manual calculation, triangle 3-4-5",
        "input": "3 5 1 90\n",
        "expected": {
            "Exact velocity": -0.047124,
            "Approximate velocity": -0.047124,
            "Acceleration": 0.044413,
        },
    },
    {
        "name": "TEST 2",
        "source": "answers from the task book, variant 10",
        "input": "3.7 16.4 1.6 335\n",
        "expected": {
            "Exact velocity": 0.068878,
            "Approximate velocity": 0.068825,
            "Acceleration": -0.519450,
        },
    },
]


def is_close(actual, expected):
    """Compare two numbers with the tolerance from the lab guide."""
    return abs(actual - expected) <= RELATIVE_TOLERANCE * max(1.0, abs(expected))


def find_answer(output, label):
    """Return the number from the line 'label = number' or None."""
    match = re.search(rf"^{re.escape(label)} = (\S+)\s*$", output, re.MULTILINE)
    if match is None:
        return None
    try:
        return float(match.group(1))
    except ValueError:
        return None


def run_test(program, test):
    """Run the program once and return the list of found problems."""
    try:
        result = subprocess.run(
            [program],
            input=test["input"],
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return [f"The program did not finish in {TIMEOUT_SECONDS} seconds"]
    except OSError as error:
        return [f"The program did not start: {error}"]

    problems = []
    if result.returncode != 0:
        problems.append(f"Exit code: expected 0, actual {result.returncode}")

    for label, expected in test["expected"].items():
        actual = find_answer(result.stdout, label)
        if actual is None:
            problems.append(f"{label}: no number found in the output")
        elif not is_close(actual, expected):
            problems.append(f"{label}\n    Expected: {expected:.6f}\n    Actual:   {actual}")

    if problems:
        problems.append(f"Full stdout:\n{result.stdout.rstrip()}")
        if result.stderr:
            problems.append(f"Full stderr:\n{result.stderr.rstrip()}")

    return problems


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 tests/check_answers.py <program>")
        return 1

    failed_count = 0
    for test in TESTS:
        problems = run_test(sys.argv[1], test)
        status = "FAIL" if problems else "PASS"
        print(f"{test['name']}: {status} ({test['source']})")

        if problems:
            failed_count += 1
            print(f"  Input (r l t phi): {test['input'].strip()}")
            for problem in problems:
                print(f"  {problem}")

    print()
    if failed_count:
        print(f"TEST SUITE FAILED: {failed_count} of {len(TESTS)}")
        return 1

    print("ALL TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
