# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py`
**Function to implement:** `split_into_rules(text)` (starting at line ~56)

**Current state:** Function raises `NotImplementedError("Module 2: fill in split_into_rules()")`.

**After change:** Function will:
- Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from end of current heading to start of next heading (or end of file for last rule)
- Strip whitespace from extracted text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with rule_id, title, text, full_content

**Why this file:** This is the only place that parses the handbook into rule passages for indexing.

### 2. `handbook_search.py`
**Functions to implement:** `search(question)` (starting at line ~49) and `found_rule_ids(reply, passages)` (starting at line ~62)

**Current state:** Both functions raise `NotImplementedError("Module 2: fill in ...")`.

**After change:**

`search(question)` will:
- Call `embed_question(question)` to get query vector
- Call `open_collection()` to get ChromaDB collection (let FileNotFoundError propagate if index missing)
- Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Handle empty results by returning []
- For each result, extract metadata (rule_id, title, text, source) and distance
- Calculate score as `max(0, min(1, 1 - distance))`
- Build passage dicts and return sorted by score descending

`found_rule_ids(reply, passages)` will:
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in reply
- Build set of valid rule IDs from passages
- Filter mentioned IDs to keep only those in the valid set (case-sensitive match)
- Preserve order of first mention (deduplicate)
- Return filtered list

**Why this file:** These are the search and filtering functions that the handler calls.

## Tests to Write

No new test files needed. All tests already exist in `tests/test_module2.py` (locked file, cannot modify):
- `test_the_handbook_splits_into_its_12_rules` - checks 12 rules with valid IDs
- `test_each_rule_has_its_id_title_and_text` - validates FIN-001 structure
- `test_the_closest_rule_comes_first` - verifies best match first
- `test_passages_are_best_first_with_all_their_fields` - checks scores and fields
- `test_only_rule_ids_the_search_found_are_kept` - filters to real IDs only
- `test_a_made_up_rule_is_never_shown_as_a_source` - end-to-end citation filtering
- `test_live_the_meal_question_finds_fin_001` - manual test with real index (requires RUN_LIVE=1)

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py` (all 6 non-live tests must pass)
2. **Build index:** `uv run build_index.py` (must end with "Rules indexed: 12")
3. **CLI test 1:** `uv run ask.py "What is my meal limit?" --as E012` (must cite FIN-001, citations list only rules reply names)
4. **CLI test 2:** `uv run ask.py "What does rule FIN-099 say?" --as E012` (must show no citation for FIN-099)
5. **Integration check:** `uv run check.py` (all checks must pass)

## What We Will Not Do

- **Not changing** any given parts: download/cleaning/embedding in `build_index.py`, `open_collection()` and `embed_question()` in `handbook_search.py`, `handler.py`, `main.py`, `ui/`, `tests/test_module2.py`
- **Not modifying** the RULE_ID_PATTERN or RULE_ID constants
- **Not changing** TOP_K = 5 constant
- **Not changing** ChromaDB distance metric (stays cosine)
- **Not modifying** library versions in `pyproject.toml` (chromadb stays at 1.5.9)
- **Not adding** error handling to catch FileNotFoundError in `search()` - let it propagate
- **Not creating** additional test files (existing tests cover all requirements)

## Work Units

This is one small-to-medium unit of work: implementing three functions across two files:
- `split_into_rules()`: ~20-30 lines (regex matching, text extraction, list building)
- `search()`: ~20-25 lines (embedding, query, score calculation, sorting)
- `found_rule_ids()`: ~10-15 lines (regex extraction, set filtering, deduplication)

Total approximately 50-70 lines of code.

## Dependencies

**Before implementation:**
- Handbook file exists at `handbook/finance-policy.md` (already present)
- Tests use fake embedder and throwaway collection, so no index needed for unit tests

**After implementation, before full testing:**
- Must run `uv run build_index.py` to create the ChromaDB index in `chroma_data/`
- This uses the real GEMINI_API_KEY to embed 12 rules
- Takes ~10-15 seconds to complete

**Testing sequence:**
1. First: Run unit tests (no index needed, uses fake data)
2. Then: Build index (requires API key)
3. Finally: Run CLI tests and check.py (require index)
