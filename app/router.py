from app.security import search_with_role
from app.sql_tools import get_leave_balance, count_employees


def route_question(question):
    text = question.lower()

    has_policy = any(word in text for word in [
        "policy", "rules", "documents"
    ])

    has_data = any(word in text for word in [
        "leave balance",
        "employee count",
        "how many employees",
        "department count"
    ])

    if has_policy and has_data:
        return "both"

    if has_data:
        return "sql"

    return "rag"


def answer_question(
    question,
    emp_id=None,
    department=None,
    user_role="employee"
):
    route = route_question(question)

    if route == "sql":
        if emp_id is not None:
            return {
                "route": "sql",
                "answer": get_leave_balance(emp_id)
            }

        if department is not None:
            return {
                "route": "sql",
                "answer": count_employees(department)
            }

        return {
            "route": "sql",
            "answer": "Employee ID or department is required."
        }

    if route == "rag":
        return {
            "route": "rag",
            "answer": search_with_role(
                question, user_role, top_k=3
            )
        }

    return {
        "route": "both",
        "rag": search_with_role(
            question, user_role, top_k=3
        ),
        "sql": get_leave_balance(emp_id) if emp_id is not None else None
    }


if __name__ == "__main__":
    questions = [
        "What is the annual leave policy?",
        "What is Ravi's leave balance?",
        "Explain the leave policy and Ravi's leave balance.",
        "How many employees are in HR?",
        "What documents are required for sick leave?",
        "Who approves leave requests?"
    ]

    for question in questions:
        print("\nQuestion:", question)
        print("Route:", route_question(question))