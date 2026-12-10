# Requirements - Module 2: RAG over the Handbook

## Goal

Implement three functions that enable FinnacleDesk to answer Finance questions from the company's official handbook instead of from Gemini's training data. The system must split the handbook into searchable rules, find the most relevant rules for a question using semantic search (embeddings and vector similarity), and ensure only rules that were actually found are shown as sources—preventing Gemini from citing made-up rule IDs like FIN-099.

**Why RAG matters:** A finance team must be able to verify every answer against the source document. By giving Gemini only the relevant handbook passages as context, we ensure answers come from official policy, and by filtering citations, we ensure every source reference is real.

## Functional Requirements

### FR1: Split handbook into rule passages
Parse the handbook markdown text into separate rule passages. Each rule starts with a heading matching the pattern `### **RULE-ID Title**` (e.g., `### **FIN-001 Meals**`). Extract the rule_id (FIN-001), title (Meals), and text (everything from the end of the heading to the start of the next heading, or to the end of the handbook, with whitespace trimmed).

Return a list of dicts in handbook order, each with: `rule_id`, `title`, `text`, and `full_content` formatted as `"{rule_id} {title}\n\n{text}"`.

**Test:** `test_the_handbook_splits_into_its_12_rules` checks we get exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text` verifies FIN-001 has title "Meals", contains "2,500", doesn't contain FIN-003 (stops at next heading), and full_content starts with "FIN-001 Meals".

### FR2: Embed question and search index
Take a question string, convert it to a vector using the given `embed_question()` helper (which uses Gemini's embedding model with RETRIEVAL_QUERY task type), query the ChromaDB collection (opened with the given `open_collection()` helper) for the TOP_K (5) closest passages, and return them sorted best match first.

**Test:** `test_the_closest_rule_comes_first` with a fake index verifies the best match (FIN-003) comes first.

### FR3: Return passages with metadata and scores
Each returned passage must include the metadata fields (`rule_id`, `title`, `text`, `source`) from ChromaDB plus a `score` field: how close the passage is to the question, calculated as `1 - cosine_distance` from ChromaDB, clamped to [0, 1].

**Test:** `test_passages_are_best_first_with_all_their_fields` checks scores are sorted descending, all between 0 and 1, and all required fields are present. `test_the_closest_rule_comes_first` checks the top score is > 0.99 for a perfect match.

### FR4: Filter reply to real rule IDs only
Given Gemini's reply text and the list of passages the search returned, extract all rule IDs mentioned in the reply (using the RULE_ID pattern `[A-Z]+-\d{3}`), keep only those that appear in the search results (by matching against each passage's `rule_id` field exactly and case-sensitively), and return them in the order the reply first mentions them (deduplicated).

Rule IDs are matched case-sensitively: only FIN-001 matches FIN-001, not fin-001 or Fin-001.

**Test:** `test_only_rule_ids_the_search_found_are_kept` checks that when passages contain FIN-001 and FIN-003, and the reply mentions "FIN-099 and FIN-001", only FIN-001 is kept. `test_a_made_up_rule_is_never_shown_as_a_source` does an end-to-end test where Gemini mentions FIN-099, confirming it's not shown as a citation.

### FR5: Propagate missing index error
If the index hasn't been built yet, `open_collection()` raises FileNotFoundError with a clear message asking to run `build_index.py`. The `search()` function must not catch this error—let it propagate so the user sees the instruction.

Return an empty list [] only when the index exists but the search finds no matching passages (n_results=0).

**Test:** Manual verification that calling `search()` without an index shows the FileNotFoundError message. When the index exists, `test_passages_are_best_first_with_all_their_fields` confirms search returns results (or [] if truly empty).

## Guardrails

### G1: No rule swallowing
When extracting a rule's text, it must stop at the next rule heading, not continue to the end of the file. This prevents one rule from swallowing the next rule's content.

**Enforcement:** Use regex to find all rule headings, extract text between consecutive headings. The last rule gets text to the end of the file.

**Test:** `test_each_rule_has_its_id_title_and_text` verifies FIN-001 text doesn't contain "FIN-003", proving it stops at the next heading.

### G2: Made-up rule IDs never cited
A rule ID that appears in Gemini's reply but was not in the search results must never appear in the final citations list. This prevents showing FIN-099 or any other non-existent rule as a source.

Rule IDs are matched exactly and case-sensitively: FIN-001 only matches FIN-001, not fin-001 or Fin-001.

**Enforcement:** `found_rule_ids()` only returns IDs that exist in the passages list, using exact string matching. Plain Python matching, no AI call.

**Test:** `test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` both verify made-up IDs are filtered out.

### G3: Score validity
Scores must be between 0 and 1. Chroma sometimes returns distances with small floating-point errors outside [0, 1], so clamp the score to prevent displaying invalid values like -0.02 or 1.03.

**Enforcement:** Calculate score as `max(0, min(1, 1 - distance))`.

**Test:** `test_passages_are_best_first_with_all_their_fields` checks all scores satisfy `0.0 <= s <= 1.0`.

### G4: Use given helpers unchanged
Don't modify the given helpers: `RULE_ID_PATTERN` in build_index.py, `open_collection()` and `embed_question()` in handbook_search.py, the download/cleaning/embedding logic in build_index.py, or the handler logic.

**Enforcement:** Only implement the three specified functions. No changes to given code.

**Test:** Visual inspection during code review and execution plan check.

### G5: API key security
The GEMINI_API_KEY must only be read from `.env` via `os.getenv()`. Never print, log, or save the key.

**Enforcement:** Use existing `embed_question()` and `embed_passages()` helpers that handle the API key. No new key access in our code.

**Test:** Key check command at Finish stage.

## Success Criteria

1. All tests in `tests/test_module2.py` pass (live test skipped without RUN_LIVE=1)
2. `uv run build_index.py` ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and citations list only rules the reply names
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. `uv run check.py` passes all checks

## Technical Details

**Splitting algorithm:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from end of heading to start of next heading (or end of file)
- Strip whitespace from text
- Format full_content as `f"{rule_id} {title}\n\n{text}"`

**Search algorithm:**
- Call `embed_question(question)` to get query vector
- Call `open_collection()` to get ChromaDB collection (if index missing, FileNotFoundError propagates - don't catch it)
- Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- If no results returned, return empty list []
- Extract metadata and distances from results
- Build passage dicts with metadata fields plus `score = max(0, min(1, 1 - distance))`
- Return sorted by score descending

**ID filtering algorithm:**
- Use `RULE_ID.findall(reply)` to get all rule IDs mentioned in reply
- Build set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- Keep only IDs that are in both the reply and the passages set (exact case-sensitive match)
- Preserve first-mention order (deduplicate with dict.fromkeys() or similar)
