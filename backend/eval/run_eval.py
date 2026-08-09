import argparse
import json
import time
from pathlib import Path

from eval.baseline import baseline_answer

HERE = Path(__file__).parent


def grade(answer: str, case: dict) -> bool:
    text = answer.lower()
    for kw in case.get("expect_all", []):
        if kw.lower() not in text:
            return False
    any_kws = case.get("expect_any", [])
    if any_kws and not any(kw.lower() in text for kw in any_kws):
        return False
    return True


def run_config(name: str, answer_fn, cases: list[dict], sleep_s: float) -> dict:
    results = []
    for i, case in enumerate(cases):
        try:
            answer = answer_fn(case["question"])
        except Exception as e:
            answer = f"[error: {e}]"
        passed = grade(answer, case)
        results.append(
            {
                "id": case["id"],
                "kind": case["kind"],
                "question": case["question"],
                "answer": answer,
                "passed": passed,
            }
        )
        mark = "pass" if passed else "FAIL"
        print(f"  [{name}] {i + 1}/{len(cases)} q{case['id']} {mark}")
        if i < len(cases) - 1:
            time.sleep(sleep_s)
    return summarize(name, results)


def summarize(name: str, results: list[dict]) -> dict:
    total = len(results)
    passed = sum(r["passed"] for r in results)
    by_kind: dict[str, list[bool]] = {}
    for r in results:
        by_kind.setdefault(r["kind"], []).append(r["passed"])
    return {
        "config": name,
        "total": total,
        "passed": passed,
        "accuracy": round(passed / total, 4) if total else 0.0,
        "by_kind": {
            k: {"passed": sum(v), "total": len(v), "accuracy": round(sum(v) / len(v), 4)}
            for k, v in sorted(by_kind.items())
        },
        "results": results,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Run the eval set against both configs")
    ap.add_argument("--set", default=str(HERE / "testset.json"))
    ap.add_argument("--limit", type=int, default=None, help="run only the first N cases")
    ap.add_argument(
        "--sleep",
        type=float,
        default=7.0,
        help="seconds between queries; keep >=6 on free-tier API keys",
    )
    ap.add_argument("--config", choices=["both", "supervisor", "baseline"], default="both")
    args = ap.parse_args()

    cases = json.loads(Path(args.set).read_text())
    if args.limit:
        cases = cases[: args.limit]

    # imported here so --help works without a database or API key configured
    from app.agents.graph import answer_query

    reports = []
    if args.config in ("both", "supervisor"):
        print(f"\nsupervisor/worker config ({len(cases)} questions)")
        reports.append(
            run_config("supervisor", lambda q: answer_query(q)["answer"], cases, args.sleep)
        )
    if args.config in ("both", "baseline"):
        print(f"\nsingle-agent baseline ({len(cases)} questions)")
        reports.append(run_config("baseline", baseline_answer, cases, args.sleep))

    out_dir = HERE / "results"
    out_dir.mkdir(exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    out_file = out_dir / f"run_{stamp}.json"
    out_file.write_text(json.dumps(reports, indent=2))

    print("\n" + "=" * 52)
    for r in reports:
        print(f"{r['config']:>12}: {r['passed']}/{r['total']}  ({r['accuracy'] * 100:.1f}%)")
        for kind, s in r["by_kind"].items():
            print(f"{'':>14}{kind}: {s['passed']}/{s['total']}")
    print(f"\nfull results: {out_file}")


if __name__ == "__main__":
    main()
