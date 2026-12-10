"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# The letter E (capital or not) and three or four digits, as a whole word.
STAFF_ID = re.compile(r"\bE\d{3,4}\b", re.IGNORECASE)

def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    own_id = asker_id.upper()
    if any(found.upper() != own_id for found in STAFF_ID.findall(text)):
        return {
            "title": "Only your own claims",
            "reason": "You can only see your own expense claims. Other employees' claims are private.",
        }
    return None
