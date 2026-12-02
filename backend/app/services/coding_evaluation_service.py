def normalize_output(output):
    return output.strip()


def evaluate_test_cases(test_cases, actual_outputs):

    total_test_cases = len(test_cases)

    if total_test_cases != len(actual_outputs):
        raise ValueError(
            "Number of outputs does not match test cases"
        )

    test_cases_passed = 0
    total_marks = 0
    obtained_marks = 0

    results = []

    for test_case, actual_output in zip(
        test_cases,
        actual_outputs
    ):

        expected = normalize_output(
            test_case["expected_output"]
        )

        actual = normalize_output(actual_output)

        marks = test_case.get("marks", 1)

        total_marks += marks

        passed = expected == actual

        if passed:
            test_cases_passed += 1
            obtained_marks += marks

        results.append({
            "passed": passed,
            "marks": marks if passed else 0
        })

    score = 0

    if total_marks > 0:
        score = round(
            (obtained_marks / total_marks) * 100,
            2
        )

    return {
        "total_test_cases": total_test_cases,
        "test_cases_passed": test_cases_passed,
        "test_cases_failed": (
            total_test_cases - test_cases_passed
        ),
        "score": score,
        "status": (
            "accepted"
            if test_cases_passed == total_test_cases
            else "failed"
        ),
        "results": results
    }