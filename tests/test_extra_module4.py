"""Extra tests for Module 4, kept apart from the locked tests."""

from datetime import date

from claim_rules import decide_claim

RULES = {"meal_limit": {"3": 2500.0}, "max_age_days": 30}
TODAY = date(2026, 12, 9)


def test_a_date_in_the_future_goes_to_the_manager():
    claim = {"employee_id": "E012", "grade": "3", "vendor": "Cafe Aroma",
             "expense_date": "2026-12-20", "amount": 500}
    result = decide_claim(claim, RULES, [], TODAY)
    assert (result["decision"], result["decided_by"]) == ("manager_review", "")
