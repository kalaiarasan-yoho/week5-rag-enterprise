
from app.sql_tools import get_leave_balance


def test_sql_injection_is_blocked():
    result = get_leave_balance("101 OR 1=1")

    assert result is None
