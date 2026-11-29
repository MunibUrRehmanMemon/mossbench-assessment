# MossBench assessment

An AI-assisted, hands-on evaluation of the Moss developer portal, Inference API, local retrieval and Tasks API on 29 November 2026. The live analysis uses the supplied MossBench scaffold, the Moss Python SDK 1.26.0, and a synthetic support corpus. The report outline is a review aid for the applicant's own one-page report.

## Findings

- **Portal.** Onboarding offered a working sample search, and the playground gave a model-specific SDK snippet. The same playground request showed 341 ms to first token in the playground and 48 ms in Logs & Traces. Both fields were labeled “First token.” The inspected request detail also confirmed retrieval ran on a failed-answer example, with no document IDs or ranks shown in that view.
- **Inference.** Fastlane 1 returned 14/14 expected short responses. The two invalid requests were rejected with HTTP 400. Median client-observed first text was 303 ms with reply cache disabled versus 298 ms with cache allowed (5 requests each). No reply-cache hits were confirmed.
- **Retrieval.** With pacing, built-in retrieval improved exact answers from 10/30 to 20/30. It answered 0/10 paraphrases. Explicit local keyword top-five context passed to the same model answered 10/10. Local hybrid and keyword hit@5 on that slice were 0/10 and 10/10. The first unpaced run encountered ten HTTP 429 responses, preserved alongside the paced rerun.
- **Tasks.** Five answer tasks completed and passed schema checks. Four matched their recorded expectations. The mismatch exposed fixture drift and an underspecified goal. The limit probes covered rejection, budget failure and cancellation. The budget failure reported $0.024504 in model usage and $0.024837 total against a $0.01 model budget.
- **Credits.** Billing showed $9.99 before live work and $9.55 at final verification, a $0.44 displayed decrease. Auto-reload was off. The seven created tasks reported $0.303091 in total API usage, including browser time. Account balance is a separate, rounded measure.

See [the run index and detailed results](results/README.md), [the portal audit](portal_observations.md) and [the one-page report outline](report_outline.md).

## Reproduce the experiments

These commands use Windows PowerShell. The recorded run used Python 3.14.7. Install on a platform with a compatible Moss native wheel. All live commands need a Moss project key and enough free credits. Review Billing between batches. Live calls will consume credits.

```powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py bench.py --mode selftest
```

Set `MOSS_PROJECT_ID` and `MOSS_PROJECT_KEY` in the process environment or in a locally managed ignored `.env`. The live evaluation used Windows DPAPI outside the repository. Use the default Moss endpoints and project credentials. No vendor API key is required. Each command below asks the operator to enter the current balance shown on **Settings → Billing**.

```powershell
& $py bench.py --mode smoke --repeats 1 --credit-balance (Read-Host "Current credit balance")
& $py bench.py --mode inference --repeats 5 --credit-balance (Read-Host "Current credit balance")
& $py bench.py --mode rag --questions 30 --keyword-context --credit-balance (Read-Host "Current credit balance")
& $py bench.py --mode tasks --task-count 5 --credit-balance (Read-Host "Current credit balance")
& $py bench.py --mode tasks --task-case public-static-missing --task-case public-budget --task-case public-cancel --credit-balance (Read-Host "Current credit balance")
```

- The first RAG run creates one index with 100 generated documents. To reuse it, read its name from the local run's `private/index.json` and pass `--index-name <name>`. The Developer plan observed during this assessment allowed three indexes per project. The bench keeps the synthetic index available for review.
- The RAG benchmark uses paired, alternating on/off requests, disables the reply cache, and spaces starts by 2.2 seconds. The keyword-context arm grades only the ten paraphrases and adds the five local keyword results directly to the prompt, with server retrieval off. Local hybrid search is a separate measurement. It does not expose the cloud retriever's document order or internal settings.
- The five-task batch includes four answer tasks and a deliberate five-second create validation probe. The follow-up batch checks an explicit no-heading outcome, the smallest model budget tested and asynchronous cancellation. Recheck [Example Domain](https://example.com/), the [book sandbox](https://books.toscrape.com/catalogue/category/books/travel_2/index.html) and the [dynamic-page sandbox](https://the-internet.herokuapp.com/dynamic_loading/2) before grading a fresh run. The initial Example Domain goal intentionally retains the starter wording for replay.
- Task requests are sequential. The runner uses small model budgets and short test windows and records the task handle before polling. Reported usage can exceed a configured limit, as the recorded probe demonstrated. A local timeout is distinct from a server terminal state. Check the locally recorded ID and use the portal if cancellation cannot be confirmed.
- The three `fixtures/` pages are preserved for optional follow-on tests on a public static host you control. Those five controlled-fixture cases did not run in this assessment. Set `MOSS_FIXTURE_URL` to an HTTPS directory containing the files and select case IDs with `--task-case`.
- Default output is ignored under `results/local/`. Each run records JSON, CSV, measurements and a configuration. Task handles, raw traces and request IDs stay under the ignored `private/` directory. To project a run for review, use `python export_evidence.py results/local/<run-id> --dest review` and inspect the exported files before sharing. Trace projections keep event type, relative timing, known tool names, public host and screenshot counts.

Timing samples describe this SDK client, network path and model at one point in time. They do not provide production tail-latency or capacity estimates. The synthetic corpus repeats document and question templates around ten product IDs. The retrieval result warrants evaluation on more diverse queries before changing a production default.

The SDK contract used for this evaluation is documented in the [Moss Python package reference](https://pypi.org/project/moss/1.26.0/).
