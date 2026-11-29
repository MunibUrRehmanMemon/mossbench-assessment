"""Copy benchmark records and project an allowlisted Tasks trace for review."""

import argparse
import json
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit


PUBLIC_FILES = ("config.json", "dataset.json", "records.json", "records.csv", "summary.json")
PUBLIC_SITES = {"example.com", "books.toscrape.com", "the-internet.herokuapp.com"}
TOOLS = {"skill", "browser_execute", "browser_open", "browser_navigate", "browser_wait"}


def project_trace(trace):
    timeline = trace.get("timeline", [])
    times = [entry["at"] for entry in timeline if isinstance(entry.get("at"), (int, float))]
    origin = min(times, default=0)
    steps = []
    for entry in timeline:
        at = entry.get("at")
        site = urlsplit(entry.get("url") or "").hostname
        kind = entry.get("kind")
        steps.append({
            "step": entry.get("step") if isinstance(entry.get("step"), int) else None,
            "seconds_since_first_recorded_event": round(at - origin, 3) if isinstance(at, (int, float)) else None,
            "kind": kind if kind in {"tool", "text", "error"} else "other",
            "tool": entry.get("text") if kind == "tool" and entry.get("text") in TOOLS else None,
            "site": site if site in PUBLIC_SITES else None,
        })
    return {
        "source": "Moss SDK tasks.trace()",
        "kind": "projected timeline",
        "reported_step_count": trace.get("steps") if isinstance(trace.get("steps"), int) else None,
        "screenshot_count": len(trace.get("screenshots") or []),
        "timeline": steps,
    }


def export(run, dest):
    if not (run / "records.json").is_file() or not (run / "summary.json").is_file():
        raise SystemExit(f"Run lacks completed record and summary files: {run.name}")
    target = dest / run.name
    target.mkdir(parents=True, exist_ok=True)
    for name in PUBLIC_FILES:
        if (run / name).is_file():
            shutil.copyfile(run / name, target / name)
    usage_rows = []
    for path in sorted((run / "private").glob("*-task.json")):
        if not re.fullmatch(r"[a-z0-9-]+-task\.json", path.name):
            continue
        task = json.loads(path.read_text(encoding="utf-8"))
        usage = task.get("usage") or {}
        costs = usage.get("cost") or {}
        usage_rows.append({
            "case": path.name.removesuffix("-task.json"),
            "cost_usd": numeric(usage.get("cost_usd")),
            "browser_seconds": numeric(usage.get("browser_seconds")),
            "model_calls": numeric(usage.get("model_calls")),
            "cost": {name: numeric(costs.get(name)) for name in ("model_usd", "browser_usd", "traffic_usd", "total_usd")},
        })
    if usage_rows:
        (target / "task-usage.json").write_text(json.dumps(usage_rows, indent=2) + "\n", encoding="utf-8")
    for path in sorted((run / "private").glob("*-trace.json")):
        if not re.fullmatch(r"[a-z0-9-]+-trace\.json", path.name):
            continue
        data = project_trace(json.loads(path.read_text(encoding="utf-8")))
        trace_path = target / "traces" / path.name
        trace_path.parent.mkdir(exist_ok=True)
        trace_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def numeric(value):
    return value if type(value) in {int, float} else None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, nargs="+")
    parser.add_argument("--dest", type=Path, required=True)
    arguments = parser.parse_args()
    for directory in arguments.run:
        export(directory, arguments.dest)
