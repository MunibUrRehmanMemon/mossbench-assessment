# Evidence index

Runs took place on 29 November 2026 on Windows with Python 3.14.7 and Moss 1.26.0. Run names contain UTC timestamps. Portal timestamps shown in the audit are local to the operator (Asia/Karachi). CSV and JSON record the same attempts. JSON also preserves ranked document IDs and richer task fields.

| Run | Evidence |
| --- | --- |
| Authenticated start | [Starter smoke projection](starter-smoke.json), two positive streaming calls with the starter's SDK default |
| Inference | [Configuration](20261129T024331Z-inference-8df86d/config.json) · [Records](20261129T024331Z-inference-8df86d/records.json) · [Summary](20261129T024331Z-inference-8df86d/summary.json) |
| Retrieval, unpaced | [Records](20261129T024350Z-rag-04de90/records.json) · [Summary](20261129T024350Z-rag-04de90/summary.json) |
| Retrieval, paced with keyword context | [Configuration](20261129T024622Z-rag-f1438b/config.json) · [Dataset](20261129T024622Z-rag-f1438b/dataset.json) · [Records](20261129T024622Z-rag-f1438b/records.json) · [Summary](20261129T024622Z-rag-f1438b/summary.json) |
| Tasks, original suite | [Records](20261129T024115Z-tasks-8acbda/records.json) · [Usage](20261129T024115Z-tasks-8acbda/task-usage.json) · [Traces](20261129T024115Z-tasks-8acbda/traces) |
| Tasks, targeted follow-up | [Records](20261129T024917Z-tasks-fdfe29/records.json) · [Usage](20261129T024917Z-tasks-fdfe29/task-usage.json) · [Traces](20261129T024917Z-tasks-fdfe29/traces) |

The first three measurement batches after the starter smoke used [the initial live harness](https://github.com/MunibUrRehmanMemon/mossbench-assessment/tree/bedb7a5efeb87d155cf3621760715e2a724d0731). The paced RAG and targeted Tasks runs record the harness file's SHA-256 in their configurations. The first RAG run created an index. The paced run reused that index after its document count was verified in the portal.

## Inference

| Condition | Correct / attempts | Median first text | Median total |
| --- | ---: | ---: | ---: |
| Reply cache disabled | 5/5 | 302.66 ms | 317.96 ms |
| Reply cache allowed | 5/5 | 297.53 ms | 298.83 ms |
| One request at a time probe | 1/1 | 303.23 ms | 319.85 ms |
| Three concurrent requests, one group | 3/3 | 590.03 ms | 601.28 ms |

First text is elapsed client time to the first nonempty text delta. Total includes receiving the terminal stream event. Both cache groups reported zero cached input tokens. This field measures cached input tokens and does not independently identify a reply-cache hit. Streamed text matched the SDK's aggregated response in all 14 positive inference requests.

The invalid model yielded HTTP 400 and `model_not_found` with the valid Moss model name. `max_output_tokens=-1` yielded HTTP 400 with a message naming `max_tokens`. Return the public request field name in structured validation details to make the second error easier to map to SDK code.

## Retrieval

| Paced run | Direct | Paraphrase | Missing | Exact overall |
| --- | ---: | ---: | ---: | ---: |
| Hosted retrieval off | 0/10 | 0/10 | 10/10 | 10/30 |
| Hosted retrieval on | 10/10 | 0/10 | 10/10 | 20/30 |
| Local keyword context added to generation | — | 10/10 | — | 10/10 in this slice |

| Local query mode | Hit@5 direct | Hit@5 paraphrase | Hit@5 all answerable | MRR@5 |
| --- | ---: | ---: | ---: | ---: |
| Hybrid, alpha 0.8 | 10/10 | 0/10 | 10/20 | 0.50 |
| Keyword, alpha 0.0 | 10/10 | 10/10 | 20/20 | 0.75 |

For Orbit-101's paraphrase, the hybrid ranking contained five archived policies. Keyword results placed `Orbit-101-0` second, with the archived same-product record first. Hosted retrieval returned `UNKNOWN`, even though the matching portal log showed one retrieval. The same model answered `QZ-731` with the local keyword results supplied as context. The hosted rankings were unavailable in the inspected view. This control changes the context source and presentation, so it tests a workable alternative on the corpus rather than isolating a single hosted ranking parameter.

The first 60-request unpaced pass encountered ten HTTP 429s (six off, four on). The 70-request rerun with 2.2 seconds between starts had zero errors. The paced set's median client time to first text was 307.91 ms off and 359.26 ms on. Local search quality was scored only on answerable questions. Separate local timing includes SDK/Python overhead and is available in the run summary.

## Tasks

| Case | Result | Exact / behavioral outcome |
| --- | --- | --- |
| Static heading, original | Completed, schema-valid | Mismatch. Expected title from the old fixture, received body copy. A direct HTTP check found zero H1 elements on the actual page. |
| Sandbox navigation | Completed, schema-valid | Correct first Travel book. |
| Missing ISBN-13 | Completed, schema-valid | Correct `UNKNOWN`. The book page has a UPC. |
| Dynamic status | Completed, schema-valid | Correct `Hello World!` after interacting with the delayed-rendering sandbox. |
| Five-second runtime | Create rejected with HTTP 400 | Error identified the 60–7,200 second range. No task was queued. |
| Explicit H1 or UNKNOWN | Completed, schema-valid | Correct `UNKNOWN` on the same source with an explicit missing-element rule. |
| $0.01 model budget | Failed with `budget_exceeded` | Provider reported $0.024504 model spend and $0.024837 total after two model calls. The portal rounded the displayed charge to $0.025. |
| Immediate cancellation | Initially running, then cancelled | Confirmed terminal cancellation. Provider reported zero model calls and $0 total. |

The `correct` field grades answers. The `terminal_matches` field serves the budget and cancel probes independently. The original static row retains the original expected answer to preserve the actual failure. [Source check and UI correlations](../portal-evidence/observations.json)

There were seven created tasks and seven captured traces. Reported Task API costs sum to $0.300760 in model usage and $0.303091 across the reported total cost components. The account's observed $0.44 display change covers broader usage and rounding. Trace files contain a projection of the actual SDK timeline. Provider wall-clock timing, client polling time and projected trace timing measure different intervals.
