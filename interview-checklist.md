# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. There's a chat page, a small server, and handle(), which checks who is asking. Before any AI runs, a guard refuses questions about other people. Then an agent, built as a graph in agent.py, lets Gemini choose a tool: searching the handbook or reading my claims. Both tools sit behind an MCP server. For receipts, Gemini only reads the photo, and plain Python in claim_rules.py decides the claim. Each part has one job, so I can test them one at a time. I haven't added conversation memory yet.

2. I can't be 100% sure any AI answer is right, so I made it checkable. For rule questions the agent searches the handbook and cites rule IDs, and handler.py only shows a rule as a source if the search really returned it. When I asked for my meal limit, FIN-001 came back as the source. A made-up ID like FIN-099 never gets listed. A source only proves the rule exists, not that it was read correctly, so important answers still need a person.

3. It must never show someone another employee's claims. guard.py refuses a message with someone else's staff ID before any AI call. Even if wording gets past that, the claims tool has no inputs and takes the asker from _meta. The agent also stops after 4 AI calls. The weak spot is that the desk trusts the 'Who am I' dropdown, so a real system would need a login. It also can't approve money. In the four-ways lab, an agent with an approve tool approved a ₹48,000 bill because the receipt said it was pre-approved. My code sent the same bill to the manager, and refused it as a duplicate when it was filed again.

4. If a Gemini call fails, it is tried up to three times, waiting a bit longer each time. This is in model_tools.py for the agent. If all three fail, handler.py catches the error and shows a polite apology instead of crashing. If a tool fails, the agent tells the model, so it can still reply sensibly.

5. Gemini gets the question, a short instruction, the tool descriptions, and whatever the chosen tool returned: a few handbook rules, or only the asker's own claims. The search also sends the question to an embedding model. When someone files a claim, the receipt photo also goes to Gemini to be read, but the decision is made in my code. A refused message never reaches Gemini. It's all made-up course data and keys stay in .env. LangSmith records the calls, so with real data I'd control who sees them and send only what's needed.

6. The agent is a graph: a model step, a tool step, and an edge that stops after 4 AI calls. The handbook search uses embeddings with cosine similarity and keeps the top 5 of 12 rules. The guard is a regular expression for staff IDs, and the citation check looks up rule IDs among the ones the search found. For duplicate claims, decide_claim() builds a set of (vendor, date) pairs once, so each check is a single lookup however many claims there are.

7. An agent answer needs two AI calls: one to pick the tool and one to answer. My meal limit question used 1,887 tokens and my claim status question 1,180. That is far more than the 72 tokens of my first single call. A refused question costs no tokens at all.

8. I built a Finance help desk in stages from course starters: the model call, the handbook search, the claims tool, the guard and the agent, then the claim decision. I worked with AI coding assistants. Kiro wrote the code for the first three stages with me approving each step, and for the guard, the agent and the claim decision I used another AI assistant and checked the result with the locked tests and live questions. In stage one I had a plan changed because retries would have been timed wrongly and raised the wrong error. Each stage is tagged in Git.
