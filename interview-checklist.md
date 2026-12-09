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

1.WE HAVE A CHAT PAGE IN THE BROWSER THI built FinnacleDesk, a chat help desk for a company's Finance team. As of Module 1, it has four parts in a straight line.

1.First, a chat page in the browser, where an employee picks who they are and types a question. Second, a small server that receives the message. Third, a function called handle() that checks the message, for example it politely refuses images and empty messages. Fourth, call_gemini(), which is the only place that talks to the AI model. It retries up to three times if the call fails, and it returns the answer along with the real token counts and the time taken.  
Each part has one job, so I can test each one separately, and the AI sits behind one function, so I can change or trace it in one place. LangSmith records every call, and my API keys stay in a .env file that Git never uploads.
2.
3.
4.If a call to Gemini fails, my function call_gemini() doesn't give up straight away. It tries up to three times in all, waiting a little longer each time, about one second and then two. That's called exponential backoff, and it gives a busy service time to recover. If all three tries fail, it raises my own GeminiAPIError, and handler.py turns that into a polite apology instead of a crash. The retry code is in gemini_client.py, and the tests prove it makes exactly three attempts.
5.Right now only two things go to Gemini: the employee's typed question and a fixed system instruction that says what the assistant is. No employee records are sent yet. All the data in the project is made up for the course. My API keys stay in a .env file that Git never uploads, so they're not in my code or on GitHub. With real company data, I'd send only what the model needs, and I'd check what the provider does with it
6.
7.My first test question used 72 tokens in total and took about 1.5 seconds. I don't estimate the tokens. Gemini reports them in its response, and my code passes them on. The chat page shows them under each answer, and LangSmith records every call, so I can see the cost per call. Output tokens usually cost more than input tokens, so shorter answers are cheaper. Later modules make more than one AI call per question, so the cost goes up
8.
