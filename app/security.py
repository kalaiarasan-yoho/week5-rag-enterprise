from app.search import collection


def search_with_role(question, user_role="employee", top_k=5):

    if user_role not in ["employee", "hr"]:
        raise ValueError("Invalid user role")

    results = collection.query(
        query_texts=[question],
        n_results=top_k,
        where={
            "allowed_roles": {
                "$contains": user_role
            }
        }
    )

    return results


def can_access_document(user_role, allowed_roles):
    return user_role in allowed_roles


if __name__ == "__main__":

    print(
        "Employee access:",
        can_access_document("employee", ["employee", "hr"])
    )

    print(
        "HR access:",
        can_access_document("hr", ["hr"])
    )

    print(
        "Employee accessing HR-only document:",
        can_access_document("employee", ["hr"])
    )