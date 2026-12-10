"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    spent_on = date.fromisoformat(claim["expense_date"])
    amount = claim["amount"]
    grade = claim["grade"]
    checks = []

    # FIN-001: the meal limit for this grade. No known limit means we can't approve it.
    limit = rules["meal_limit"].get(grade)
    within_limit = limit is not None and amount <= limit
    if limit is None:
        compared = f"{_rupees(amount)}, but there is no meal limit for grade '{grade or 'unknown'}'"
    else:
        compared = f"{_rupees(amount)} against the grade {grade} limit of {_rupees(limit)}"
    checks.append(_check("FIN-001", "Meal limit", compared, within_limit))

    # FIN-003: the deadline. A date in the future is not late, but it is not clearly fine either.
    age = (today - spent_on).days
    late = age > rules["max_age_days"]
    in_time = 0 <= age <= rules["max_age_days"]
    days_old = f"{age} day old" if age == 1 else f"{age} days old"
    compared = f"expense of {spent_on} is {days_old}; the limit is {rules['max_age_days']} days"
    checks.append(_check("FIN-003", "Submission deadline", compared, in_time))

    # FIN-008: duplicates. The set is built once, so looking a claim up is a single step.
    seen = {(_vendor_key(c["vendor"]), date.fromisoformat(c["expense_date"])) for c in earlier_claims}
    duplicate = (_vendor_key(claim["vendor"]), spent_on) in seen
    pairs = "pair" if len(seen) == 1 else "pairs"
    compared = f"{claim['vendor']} on {spent_on} against {len(seen)} earlier vendor and date {pairs}"
    checks.append(_check("FIN-008", "Not a duplicate", compared, not duplicate))

    if duplicate:
        decision, decided_by = "refused", "FIN-008"
    elif late:
        decision, decided_by = "refused", "FIN-003"
    elif within_limit and in_time:
        decision, decided_by = "approved", "AUTO-001"
    else:
        decision, decided_by = "manager_review", ""
    return {"decision": decision, "decided_by": decided_by, "checks": checks}


def _vendor_key(vendor: str) -> str:
    """The vendor name without differences in capitals or spaces."""
    return " ".join(vendor.split()).upper()


def _rupees(amount: float) -> str:
    return f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"


def _check(rule_id: str, name: str, checked: str, passed: bool) -> dict:
    return {"rule_id": rule_id, "name": name, "checked": checked, "passed": passed}
