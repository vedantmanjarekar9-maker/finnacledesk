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

1. A chat page talks to a small server, where handle() runs a guard and then an agent (agent.py) that uses two tools on an MCP server: handbook search and my claims. Receipts take a separate path: Gemini reads the photo, claim_rules.py decides, and anything unclear goes to the manager page. Each part has one job so it can be tested alone, and I have not added conversation memory or a login.

2. I can't guarantee it, so I make it checkable: handler.py shows a handbook rule as a source only if the search really returned it. A meal limit question cites FIN-001, and a made-up FIN-099 is never listed. A real source does not prove the rule was read correctly, so 14 eval cases now run on GitHub on every push, with a hallucination rate of 0 of 5 answer cases.

3. It can't read another employee's claims or approve money. guard.py refuses another staff ID before any AI call, the claims tool takes no inputs, and the agent stops after 4 AI calls. Claims are decided by code or a manager: a ₹48,000 receipt saying "pre-approved" went to review, not approval.

4. A Gemini call is tried 3 times with exponential backoff, waiting about 1 and then 2 seconds (model_tools.py). If all three fail, handler.py returns an apology instead of crashing. A failed tool is reported to the model so it can still reply.

5. Gemini gets the question, a system instruction, the tool descriptions and the tool's result (handbook rules or only the asker's claims), and for a receipt, the photo. Refused messages are never sent, all data is made up, and keys stay in .env. LangSmith stores the calls, so with real data I would restrict who can see the traces.

6. Duplicate claims are checked against a set of (vendor, date) pairs, so each check is one lookup however many claims there are. Handbook search takes the top 5 by cosine similarity, and the agent is a graph capped at 4 AI calls. Approval links are signed with HMAC-SHA256 and expire in 48 hours, and a guarded UPDATE (WHERE status = 'manager_review') lets only the first click count.

7. Showing my claim took 1,321 tokens, about 6 seconds and about $0.0006. That is two AI calls, one to pick the tool and one to answer, and the agent itself took under 3 of the 6 seconds. A refused message costs nothing.

8. A Finance help desk built module by module on course starter code: handbook answers, claim lookup, receipt claims and manager approval, each tagged in Git. Kiro wrote my code for the first three modules with me approving each step, and another AI assistant wrote the guard, agent, claim rules, signed links and two eval cases, checked against the course's locked tests. In module 1 I had the plan changed because it would have timed retries wrongly and raised the wrong error.
