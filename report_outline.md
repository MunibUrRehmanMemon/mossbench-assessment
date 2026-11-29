# Moss one-page report outline

Use this as a prompt sheet for your own one-page write-up after reading the logs and trying the workflow yourself. The report should cover the portal, Inference API and Tasks API. Choose one concrete positive observation and one engineering improvement per section. Keep the strongest measurements and a link to the evidence.

## 1. Portal

- **What helped.** The sample index returned ranked results before an upload. The playground returned `ORBIT` and generated a Fastlane 1 SDK example.
- **What I would change.** The same request showed “First token” as 341 ms in the playground and 48 ms in Logs & Traces. Total was 349 ms versus 61 ms. Add timer-boundary labels and a deep link from the playground to the correlated trace. The two UI measurements alone cannot establish each clock's origin.
- **Optional credit detail.** $9.99 was visible before live work and $9.55 after all runs. Auto-reload stayed off. [Portal audit](portal_observations.md)

## 2. Inference API and retrieval

- **What worked.** Fastlane 1 streamed the expected text on 14/14 positive requests. At five trials per cache setting, median client time to first text was 303 ms disabled versus 298 ms allowed. Cache hits were unconfirmed. Both invalid inputs produced HTTP 400. Issuing 60 RAG calls without spacing yielded ten HTTP 429s. A 2.2-second interval eliminated the observed rejections in the 70-request rerun.
- **What I would change.** On the 100-document corpus, built-in RAG improved from 10/30 to 20/30 overall but returned `UNKNOWN` for all ten paraphrases. For Orbit-101, hybrid top five contained only archived policies, while keyword search put the correct document second. Explicit keyword context lifted this paraphrase slice from 0/10 to 10/10 with the same model. Add an opt-in retrieval trace and evaluate entity-aware lexical fallback or current-policy metadata filtering on held-out queries before changing defaults. Local ranking and the hosted retrieval log are separate evidence. [Runs and methodology](results/README.md)

## 3. Tasks API

- **What I tested and liked.** Static extraction, sandbox navigation, delayed rendering, abstention, runtime validation, low-budget stopping and cancellation. Seven tasks were created and one request was rejected. Five answer tasks completed and were schema-valid. Four matched their original references. Trace projections show which tools ran and when.
- **What broke.** The starter expected an H1 on Example Domain. The page now has only a title and body copy. The vague initial goal returned body copy with “Matches the schema.” A more precise goal allowing `UNKNOWN` passed. Keep the initial output as evidence and discuss the fixture drift and the difference between output shape and correctness.
- **Strongest engineering fix.** On the sandbox dynamic page with a $0.01 model budget, the task failed with `budget_exceeded` after two model calls. The API reported $0.024504 model spend and $0.024837 total. Reserve the next call's maximum cost before dispatch and show the component amounts in the failure. Test that the next call is blocked when it cannot fit within the budget. The immediate-cancel probe reached terminal `cancelled` and reported $0. [Tasks results and trace paths](results/README.md)

Repository for review: [MossBench assessment](https://github.com/MunibUrRehmanMemon/mossbench-assessment). It is private while you review it. The original brief asks for a GitHub link with the one-page report. Raw task IDs remain in local run folders and the signed-in Tasks portal.
