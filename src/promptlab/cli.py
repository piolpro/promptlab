import argparse
import json
import sys
from .core import diff_reports, load_cases, run_cases


def main(argv=None):
    parser = argparse.ArgumentParser(prog="promptlab")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run")
    run.add_argument("cases")
    run.add_argument("--base-url")
    run.add_argument("--model")
    run.add_argument("--output")
    diff = sub.add_parser("diff")
    diff.add_argument("before")
    diff.add_argument("after")
    args = parser.parse_args(argv)
    if args.command == "run":
        report = run_cases(load_cases(args.cases), args.base_url, args.model)
        text = json.dumps(report, indent=2)
        if args.output:
            open(args.output, "w", encoding="utf-8").write(text + "\n")
        print(text)
        return 0 if report["failed"] == 0 else 1
    result = diff_reports(json.load(open(args.before, encoding="utf-8")), json.load(open(args.after, encoding="utf-8")))
    print(json.dumps(result, indent=2))
    return 1 if result["changed"] else 0

if __name__ == "__main__":
    sys.exit(main())
