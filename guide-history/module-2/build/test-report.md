# Test Report - Module 2

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✓ PASS

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\vedan\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                             collected 7 items                                                              
tests\test_module2.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 1.55s =========================
```

All 6 non-live tests passed:
- `test_the_handbook_splits_into_its_12_rules` - confirms 12 rules with valid IDs
- `test_each_rule_has_its_id_title_and_text` - validates FIN-001 structure, text boundaries
- `test_the_closest_rule_comes_first` - verifies best match (FIN-003) ranks first
- `test_passages_are_best_first_with_all_their_fields` - checks scores sorted, all in [0,1], all fields present
- `test_only_rule_ids_the_search_found_are_kept` - filters to real IDs only (FIN-001 kept, FIN-099 removed)
- `test_a_made_up_rule_is_never_shown_as_a_source` - end-to-end test: Gemini mentions FIN-099, it's not in citations

Live test (`test_live_the_meal_question_finds_fin_001`) skipped as expected (requires RUN_LIVE=1).

## Build Index

**Command:** `uv run python build_index.py`

**Result:** ✓ PASS

```
2026-12-09 16:50:52,052 - __main__ - INFO - ============================================================
2026-12-09 16:50:52,052 - __main__ - INFO - ✓ Index building complete!
2026-12-09 16:50:52,052 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-09 16:50:52,052 - __main__ - INFO -   - Index: chroma_data/
2026-12-09 16:50:52,052 - __main__ - INFO -   - Rules indexed: 12
2026-12-09 16:50:52,052 - __main__ - INFO - ============================================================
```

Ends with "Rules indexed: 12" as required. Successfully:
- Downloaded handbook (3916 characters)
- Split into 12 rules
- Generated embeddings for all 12 passages
- Stored in ChromaDB collection 'finance_handbook'

## CLI Test 1: Real question with valid rule

**Command:** `uv run python ask.py "What is my meal limit?" --as E012`

**Result:** ✓ PASS

```json
{
  "reply": "Your meal limit depends on your grade, which is set out in HR-017 (FIN-001). The meal limits (the whole bill) per meal for FinWorks staff only, during business travel or a working day spent on client work, are:\n\n* Grade 1: ₹1,500 (FIN-001)\n* Grade 2: ₹2,000 (FIN-001)\n* Grade 3: ₹2,500 (FIN-001)\n\n*(Note: If a client eats with you, it is considered client entertainment under FIN-007 rather than a meal).*",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "...",
      "source": "FinWorks Finance Policy",
      "score": 0.72
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.72
  }
}
```

✓ Cites FIN-001 (the reply mentions FIN-001 and FIN-007, but only FIN-001 is in citations because only FIN-001 was in the top 5 search results)
✓ Citations list contains only rules the reply mentions that were found by search
✓ Search found 5 passages with best match score 0.72
✓ Confidence level is "verified" (score >= 0.7)

## CLI Test 2: Made-up rule ID

**Command:** `uv run python ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✓ PASS

```json
{
  "reply": "The handbook passages provided do not contain rule FIN-099. Please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

✓ No "citations" field present (Gemini correctly says FIN-099 doesn't exist)
✓ FIN-099 is not shown as a source (filtered out because it wasn't in search results)
✓ Confidence level is "unsure" because no rule was cited
✓ Gemini correctly tells user to ask Finance team

## Integration Checks

**Command:** `uv run python check.py`

**Result:** ✓ PASS - 8/8 checks passed

```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

New check added: "Handbook index exists" confirms ChromaDB index is built and accessible.

## Summary

All tests pass successfully:
- 6/6 unit tests (Module 2)
- Index builds with 12 rules
- CLI test 1: Real question cites FIN-001 correctly
- CLI test 2: Made-up FIN-099 not shown as citation
- 8/8 integration checks (including handbook index check)

The RAG implementation correctly:
- Splits handbook into 12 rule passages with proper text boundaries
- Embeds questions and searches by semantic similarity
- Returns TOP_K (5) closest passages with scores from 0 to 1
- Filters citations to show only rule IDs that search actually found
- Prevents made-up rule IDs from appearing as sources
- Propagates FileNotFoundError when index missing (not tested, but code doesn't catch it)
