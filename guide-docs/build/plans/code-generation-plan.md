# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement split_into_rules() - Find all rule headings
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all matches of rule headings
- [x] Store each match with its start position, rule_id (group 1), and title (group 2)
- [x] Convert iterator to list so we can access next heading positions

**Why first:** We need all heading positions before we can extract text between them.

**Explanation for student:** The regex pattern `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` matches headings like "### **FIN-001 Meals**". Group 1 captures the ID (FIN-001), group 2 captures the title (Meals). We use `finditer()` to get both the matched text and its position in the document.

### Step 2: Implement split_into_rules() - Extract text for each rule
- [x] Loop through matches with index to access current and next heading
- [x] For each rule, find where its heading ends (match.end())
- [x] Find where next heading starts (next match.start()) or end of text for last rule
- [x] Extract text slice `text[heading_end:next_heading_start]`
- [x] Strip whitespace from extracted text

**Why here:** Now that we have heading positions, we extract the text between consecutive headings.

**Explanation for student:** A rule's text is everything between its heading and the next heading. For the last rule (AUTO-001), there's no next heading, so we take text to the end of the file. We strip whitespace so passages don't start or end with blank lines.

### Step 3: Implement split_into_rules() - Build rule dicts and return
- [x] For each rule, build dict with rule_id, title, text (stripped)
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Add dict to results list
- [x] Return list of rule dicts

**Why at end:** Once we have all the components, we assemble the final data structure.

**Explanation for student:** The full_content field is what gets embedded into vectors. It includes the ID and title so the embedding captures both the rule number and what it's about, plus the full text. This format helps the search match questions to the right rules.

### Step 4: Implement search() - Embed question and query collection
- [x] Call `embedding = embed_question(question)` to get query vector
- [x] Call `collection = open_collection()` to get ChromaDB collection (don't catch FileNotFoundError)
- [x] Call `results = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Check if results contain any passages; if not, return empty list []

**Why this order:** We need the query vector and collection before we can search. We let errors propagate so users know if the index is missing.

**Explanation for student:** The embedding model converts the question text into a vector (a list of numbers). ChromaDB then finds the 5 handbook passages whose vectors are closest to the question's vector using cosine similarity. This finds rules by meaning, not just keyword matching.

### Step 5: Implement search() - Extract results and calculate scores
- [x] Extract metadata dicts from results (rule_id, title, text, source)
- [x] Extract distances from results (one per passage)
- [x] For each passage, calculate score as `max(0, min(1, 1 - distance))`
- [x] Build passage dict combining metadata and score

**Why here:** ChromaDB returns distances (how far apart the vectors are). We convert to scores (how similar they are) with 1 - distance, clamped to [0, 1].

**Explanation for student:** Cosine distance tells us how far apart two vectors are (0 = identical direction, 1 = opposite). We want similarity scores instead, where 1 = perfect match, 0 = no match. So we subtract from 1. Clamping handles tiny floating-point errors that might give -0.001 or 1.001.

### Step 6: Implement search() - Sort and return passages
- [x] Sort passage dicts by score in descending order (best match first)
- [x] Return sorted list

**Why at end:** Users need to see the most relevant rule first.

**Explanation for student:** The handbook might have several rules that partially match the question. We show the best match first so employees get the most relevant answer immediately.

### Step 7: Implement found_rule_ids() - Extract IDs from reply
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in Gemini's reply
- [x] This returns a list of IDs in the order they appear

**Why first:** We need to know what IDs Gemini mentioned before we can filter them.

**Explanation for student:** Gemini's reply might say "Per FIN-001 and FIN-003, your limit is ₹2,500. See also FIN-099." The regex finds all strings matching the pattern [A-Z]+-\d{3}, giving us ["FIN-001", "FIN-003", "FIN-099"].

### Step 8: Implement found_rule_ids() - Build set of valid IDs from passages
- [x] Extract rule_id from each passage dict: `{p["rule_id"] for p in passages}`
- [x] This creates a set of IDs that the search actually found

**Why here:** We need to know which IDs are real (came from the search) to filter out made-up ones.

**Explanation for student:** The passages list contains only rules that actually exist in the handbook and matched the question. If Gemini mentions FIN-099 but it wasn't in the passages, it's made up and we must not show it as a source.

### Step 9: Implement found_rule_ids() - Filter and deduplicate
- [x] Filter mentioned IDs to keep only those in the valid set (case-sensitive string match)
- [x] Preserve order of first mention, removing duplicates
- [x] Use `dict.fromkeys(filtered_ids)` to deduplicate while preserving order
- [x] Convert back to list and return

**Why at end:** We now have only real, non-duplicate IDs in the order Gemini first mentioned them.

**Explanation for student:** If Gemini says "FIN-001... and also FIN-001 again", we show FIN-001 once in the citations. We use dict.fromkeys() because dicts preserve insertion order in Python 3.7+, so it's a simple way to deduplicate while keeping first occurrence order.

### Step 10: Verify implementation
- [x] Remove all `raise NotImplementedError(...)` lines
- [x] Check no given helpers or patterns were modified
- [x] Verify FileNotFoundError is not caught in search()
- [x] Confirm score calculation includes clamping
- [x] Confirm case-sensitive ID matching

**Why final check:** Ensures we meet all guardrails before running tests.

## Code Structure

### split_into_rules(text) in build_index.py
```python
def split_into_rules(text: str) -> list[dict]:
    matches = list(RULE_ID_PATTERN.finditer(text))
    rules = []
    
    for i, match in enumerate(matches):
        rule_id = match.group(1)
        title = match.group(2)
        
        # Extract text from end of heading to start of next heading
        text_start = match.end()
        text_end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        rule_text = text[text_start:text_end].strip()
        
        # Build full_content for embedding
        full_content = f"{rule_id} {title}\n\n{rule_text}"
        
        rules.append({
            "rule_id": rule_id,
            "title": title,
            "text": rule_text,
            "full_content": full_content
        })
    
    return rules
```

### search(question) in handbook_search.py
```python
def search(question: str) -> List[dict]:
    # Embed question
    embedding = embed_question(question)
    
    # Open collection (let FileNotFoundError propagate)
    collection = open_collection()
    
    # Query
    results = collection.query(query_embeddings=[embedding], n_results=TOP_K)
    
    # Handle empty results
    if not results["ids"] or len(results["ids"][0]) == 0:
        return []
    
    # Build passage dicts
    passages = []
    for i in range(len(results["ids"][0])):
        metadata = results["metadatas"][0][i]
        distance = results["distances"][0][i]
        score = max(0, min(1, 1 - distance))
        
        passages.append({
            "rule_id": metadata["rule_id"],
            "title": metadata["title"],
            "text": metadata["text"],
            "source": metadata["source"],
            "score": score
        })
    
    # Sort by score descending
    passages.sort(key=lambda p: p["score"], reverse=True)
    
    return passages
```

### found_rule_ids(reply, passages) in handbook_search.py
```python
def found_rule_ids(reply: str, passages: List[dict]) -> List[str]:
    # Extract all rule IDs from reply
    mentioned_ids = RULE_ID.findall(reply)
    
    # Build set of valid IDs from passages
    valid_ids = {p["rule_id"] for p in passages}
    
    # Filter to only valid IDs, deduplicate, preserve order
    filtered = [id for id in mentioned_ids if id in valid_ids]
    
    # Remove duplicates while preserving order
    return list(dict.fromkeys(filtered))
```

## Estimated Size
Approximately 50-70 lines of code total:
- `split_into_rules()`: ~20-25 lines
- `search()`: ~25-30 lines  
- `found_rule_ids()`: ~10-12 lines
