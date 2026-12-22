
from app.services.judge0_service import execute_code
from app.services.code_execution_service import validate_language


def normalize_output(output):
    return (output or "").strip()


async def evaluate_submission(source_code, language, question):

    language_config = validate_language(language)

    test_cases = (
        question.get("sample_test_cases", [])
        + question.get("hidden_test_cases", [])
    )

    if not test_cases:
        raise ValueError("Question has no test cases")

    # Calculate total possible marks before execution.
    total_marks = sum(
        test_case.get("marks", 1)
        for test_case in test_cases
    )

    obtained_marks = 0
    passed_count = 0

    total_execution_time = 0
    max_memory = 0

    test_results = []

    for index, test_case in enumerate(test_cases):

        result = await execute_code(
            source_code=source_code,
            language_id=language_config["language_id"],
            stdin=test_case["input"]
        )

        status_description = (
            result.get("status", {}).get(
                "description",
                "Unknown"
            )
        )

        actual_output = result.get("stdout") or ""
        expected_output = test_case["expected_output"]

        marks = test_case.get("marks", 1)

        passed = (
            status_description == "Accepted"
            and normalize_output(actual_output)
            == normalize_output(expected_output)
        )

        if passed:
            passed_count += 1
            obtained_marks += marks

        execution_time = float(result.get("time") or 0) * 1000
        memory = float(result.get("memory") or 0)

        total_execution_time += execution_time
        max_memory = max(max_memory, memory)

        test_results.append({
            "test_case_number": index + 1,
            "passed": passed,
            "execution_status": status_description,
            "execution_time_ms": round(execution_time, 2),
            "memory_kb": memory
        })

        # Stop when compilation or resource limits fail.
        if status_description in [
            "Compilation Error",
            "Time Limit Exceeded",
            "Memory Limit Exceeded"
        ]:
            break

    score = 0

    if total_marks > 0:
        score = round(
            (obtained_marks / total_marks) * 100,
            2
        )

    if passed_count == len(test_cases):
        final_status = "accepted"
    elif passed_count == 0:
        final_status = "failed"
    else:
        final_status = "partially_accepted"

    return {
        "status": final_status,
        "score": score,
        "test_cases_passed": passed_count,
        "total_test_cases": len(test_cases),
        "execution_time_ms": round(total_execution_time, 2),
        "memory_kb": max_memory,
        "test_results": test_results
    }
