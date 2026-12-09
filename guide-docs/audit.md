# G.U.I.D.E. Audit Trail - Module 2

## Start, 2026-12-09T16:15:56Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the workflow, existing code (build_index.py, handbook_search.py, handler.py, tests/test_module2.py, handbook), and Module 2 checklist. Created guide-docs/ folder and guide-state.md for Module 2.

**Decision:** Starting Module 2. Next stage is Requirements.

## Requirements - Questions, 2026-12-09T16:21:12Z
**Student said:** "NEXT"

**Done:** Created requirement-verification-questions.md with 6 questions about rule text boundaries, score clamping, ID deduplication, case sensitivity, empty results, and whitespace handling. Listed 8 assumptions.

**Decision:** Waiting for answers to questions before writing requirements.md.

## Requirements - Answers Received, 2026-12-09T16:26:14Z
**Student said:** "DONE"

**Done:** Received all answers (A for questions 1-3, 5-6, B for question 4). Wrote requirements.md with goal, 4 functional requirements (FR1-FR4), 5 guardrails (G1-G5), success criteria, and technical details.

**Decision:** Checking requirements against checklist, then waiting for approval.

## Requirements - Updated, 2026-12-09T16:37:24Z
**Student said:** "Before I approve: please add one requirement. If the index hasn't been built, the given open_collection() raises a clear error asking me to run build_index.py, and search() must not catch that error, so I see it. Returning [] is only for when the index exists but the search finds nothing. Also state in the requirements that rule IDs are matched exactly, case-sensitively. Update requirements.md and show the PASS/FAIL list against checklists/module-2.md. Don't write any code yet."

**Done:** Added FR5 (propagate missing index error), clarified FR4 and G2 state case-sensitive matching, updated search algorithm to show when to return [] vs propagate error.

**Decision:** Checking updated requirements against checklist.

## Requirements - Approved, 2026-12-09T16:41:16Z
**Student said:** "DONE NEXTT"

**Done:** Requirements approved. Created execution-plan.md listing two files to change (build_index.py and handbook_search.py with three functions), existing tests to run, what we will not do, and testing sequence.

**Decision:** Checking execution plan against checklist, then waiting for approval.

## Execution Plan - Approved, 2026-12-09T16:46:25Z
**Student said:** "GOO"

**Done:** Execution plan approved. Created code-generation-plan.md with 10 steps covering split_into_rules (find headings, extract text, build dicts), search (embed, query, calculate scores, sort), and found_rule_ids (extract IDs, filter, deduplicate). Included code structure outlines and explanations for learning RAG concepts.

**Decision:** Checking code generation plan against checklist, then waiting for approval.

## Code Generation Plan - Approved, 2026-12-09T16:48:16Z
**Student said:** "READYY"

**Done:** Code generation plan approved. All 3 checklist items PASS.

**Decision:** Moving to Code and Test Run stage.

## Code and Test Run, 2026-12-09T16:54:46Z
**Student said:** (continuing from approved code generation plan)

**Done:** Implemented three functions: split_into_rules() (finds rule headings, extracts text, builds dicts), search() (embeds question, queries ChromaDB, calculates scores 0-1, sorts), found_rule_ids() (extracts IDs from reply, filters to valid ones, deduplicates). Ran all tests: 6/6 unit tests pass, index builds with 12 rules, CLI test 1 cites FIN-001 correctly, CLI test 2 shows no citation for FIN-099, 8/8 integration checks pass. Created test-report.md. All checkboxes in code-generation-plan.md ticked.

**Decision:** Checking code and test run against checklist, then waiting for student to run done checks.

## Finish - Complete, 2026-12-09T17:16:28Z

**Module 2 Complete**

### What Was Built
Implemented three functions that enable retrieval-augmented generation (RAG) over the Finance handbook: split_into_rules() parses the handbook into searchable passages, search() finds relevant rules by semantic similarity using embeddings, and found_rule_ids() ensures only real rule IDs are shown as sources.

**Key implementation details:**
- **split_into_rules()**: Uses RULE_ID_PATTERN regex to find rule headings, extracts text from heading end to next heading start (or EOF), builds dicts with rule_id, title, text, and full_content for embedding
- **search()**: Embeds question with RETRIEVAL_QUERY task type, queries ChromaDB for TOP_K (5) closest passages using cosine similarity, calculates scores as max(0, min(1, 1 - distance)), returns sorted by score descending
- **found_rule_ids()**: Extracts rule IDs from reply with regex, filters to only IDs present in search results (case-sensitive match), deduplicates while preserving first-mention order

**Why RAG matters:** Instead of Gemini answering from its training data, the desk searches the official handbook for relevant rules, gives them as context, and filters citations to prevent made-up rule IDs. Finance teams can verify every answer against the source.

### Files Changed
- `build_index.py` - implemented split_into_rules() function
- `handbook_search.py` - implemented search() and found_rule_ids() functions

### Tests Passed
- 6/6 unit tests in `tests/test_module2.py` (1 live test skipped)
- Index builds successfully with 12 rules
- CLI test 1: "What is my meal limit?" cites FIN-001 correctly
- CLI test 2: "What does rule FIN-099 say?" shows no citation for made-up FIN-099
- 8/8 integration checks in `check.py` (including new handbook index check)

### Requirements Met
- **FR1:** Split handbook into 12 rule passages with rule_id, title, text, full_content ✓
- **FR2:** Embed question and search index using given helpers ✓
- **FR3:** Return passages with metadata and scores 0-1 (1 - distance, clamped) ✓
- **FR4:** Filter reply to real rule IDs only, case-sensitively matched ✓
- **FR5:** Propagate FileNotFoundError when index missing (not caught in search()) ✓
- **G1:** No rule swallowing (text stops at next heading) ✓
- **G2:** Made-up IDs never cited (FIN-099 filtered out) ✓
- **G3:** Score validity (clamped to [0, 1]) ✓
- **G4:** Use given helpers unchanged ✓
- **G5:** API key security (use existing helpers only) ✓

### Success Criteria Met
1. ✓ `uv run pytest tests/test_module2.py` passes (6 passed, 1 skipped)
2. ✓ `uv run build_index.py` ends with "Rules indexed: 12"
3. ✓ `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 correctly
4. ✓ `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. ✓ `uv run check.py` passes all 8 checks

**Decision:** Module 2 is complete. Ready to stage files and commit.
