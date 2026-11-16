
from app.security import search_with_role, can_access_document


def test_employee_cannot_access_hr_data():
    results = search_with_role(
        "What is Ravi's leave balance?",
        user_role="employee",
        top_k=5
    )

    assert all(
        "employee_data.xlsx" not in str(result)
        for result in results
    )


def test_hr_can_access_hr_data():
    assert can_access_document("hr", ["hr"])


def test_employee_cannot_access_hr_only_document():
    assert not can_access_document("employee", ["hr"])
