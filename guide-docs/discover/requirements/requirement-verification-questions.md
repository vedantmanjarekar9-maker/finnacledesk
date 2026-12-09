# Requirements Verification Questions - Module 2

## Question 1: Handling the last rule's text boundary
When splitting rules, the last rule (AUTO-001) doesn't have a next heading after it. Should its text include everything to the end of the file, or stop at some other marker?

**Options:**
- A. Include everything to the end of the file (simplest, matches the pattern)
- B. Stop at the "## How to claim" heading (non-rule section)
- C. Stop when we see bullet points starting with ">" (the claim instructions)
- D. Other (please describe)

**Recommended:** A — The docstring says "to the start of the next heading (or to the end of the handbook)", so the last rule gets all remaining text after its heading, trimmed.

**Why:** This is explicit in the requirements. The "How to claim" section at the end is part of the handbook context for AUTO-001.

[Answer]:A 

---

## Question 2: Score calculation when distance is negative or > 1
Chroma sometimes returns distances slightly outside [0, 1] due to floating-point precision. Should we clamp the score to [0, 1]?

**Options:**
- A. Clamp: `max(0, min(1, 1 - distance))` (safest, prevents impossible scores)
- B. Trust the distance: `1 - distance` without clamping
- C. Clamp only if distance is outside [0, 1]: `1 - distance if 0 <= distance <= 1 else ...`
- D. Other (please describe)

**Recommended:** A — The rules say "kept between 0 and 1", which means clamp. This prevents displaying scores like -0.02 or 1.03 to users.

**Why:** The requirement explicitly states scores should be "from 0 to 1" and "kept between 0 and 1". Floating-point errors can cause small violations.

[Answer]: A

---

## Question 3: Order of rule IDs in found_rule_ids()
When the reply mentions the same rule ID multiple times, should it appear once in the list (first occurrence) or multiple times?

**Options:**
- A. Each ID appears once, in the order of its first mention (most useful for citations)
- B. Each ID appears every time the reply mentions it (preserves all references)
- C. Other (please describe)

**Recommended:** A — The docstring says "in the order the reply first names them", which means first occurrence only. This gives a clean citation list.

**Why:** "First names them" implies deduplication. Citations typically list each source once.

[Answer]: A

---

## Question 4: Case sensitivity for rule ID matching
Should we match rule IDs case-insensitively (fin-001 matches FIN-001) or only exact case?

**Options:**
- A. Case-insensitive matching (fin-001, Fin-001, FIN-001 all match)
- B. Exact case only (only FIN-001 matches, as per RULE_ID pattern)
- C. Other (please describe)

**Recommended:** B — The RULE_ID pattern is `[A-Z]+-\d{3}` (capital letters only), and handbook rules use capitals. Gemini should cite them correctly.

**Why:** The pattern enforces capitals. If Gemini writes "fin-001", that's a different string and shouldn't match (though in practice Gemini uses correct casing).

[Answer]: B

---

## Question 5: Handling empty search results
If the index is empty or the search returns 0 results, should `search()` return an empty list or raise an error?

**Options:**
- A. Return empty list [] (graceful, handler already handles this)
- B. Raise an exception to signal missing index
- C. Other (please describe)

**Recommended:** A — The handler already checks `if passages:` and handles empty results by calling Gemini without handbook context. Return [] for consistency.

**Why:** The existing code in handler.py has logic for empty passages. Raising an error would break that flow.

[Answer]: A

---

## Question 6: Whitespace handling in rule text
Should we strip leading/trailing whitespace from each rule's text, or preserve it exactly as it appears?

**Options:**
- A. Strip whitespace: `text.strip()` (cleaner, matches docstring "with spaces trimmed")
- B. Preserve exactly as extracted
- C. Other (please describe)

**Recommended:** A — The docstring says "with spaces trimmed", so strip whitespace from the beginning and end of each rule's text.

**Why:** The requirement is explicit. Trimming prevents passages from starting/ending with blank lines.

[Answer]: A

---

## Assumptions

1. **Rule heading format:** All rules follow the pattern `### **RULE-ID Title**` with capital letters, hyphen, 3 digits. No other headings match this pattern.

2. **Handbook structure:** The handbook has exactly 12 rules (FIN-001 through FIN-014, AUTO-001), as confirmed by the test expecting 12 rules.

3. **Embedding model consistency:** The same Gemini embedding model (gemini-embedding-2) is used for both indexing (RETRIEVAL_DOCUMENT) and querying (RETRIEVAL_QUERY).

4. **ChromaDB distance metric:** The collection uses cosine distance (as set in build_index.py with `"hnsw:space": "cosine"`).

5. **TOP_K constant:** We use the given TOP_K = 5 constant from handbook_search.py without changing it.

6. **Rule ID pattern in replies:** Gemini's replies will contain rule IDs in the format FIN-001, AUTO-001, etc., which the RULE_ID regex in handbook_search.py will find.

7. **No duplicate rule IDs:** Each rule ID appears only once in the handbook, so we don't need to handle multiple rules with the same ID.

8. **Full content format:** The full_content field format is `"{rule_id} {title}\n\n{text}"` as specified in the docstring, which is what gets embedded.
