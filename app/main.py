#!/usr/bin/env python3
# CLI:  python3 -m app.main "50-00-0,106-99-0"  |  --file cases.txt  |  --llm anthropic|openai|ollama
import sys, argparse
from . import robust_runner
from . import pipeline

def parse_ids(args):
    ids = []
    for raw in args.identifiers or []:
        ids += [x.strip() for x in raw.replace(";",",").replace("\n",",").split(",") if x.strip()]
    if args.file:
        with open(args.file) as f:
            ids += [x.strip() for x in f if x.strip() and not x.startswith("#")]
    return ids

def main():
    ap = argparse.ArgumentParser(description="Skin Sensitization predictor (multi-CAS)")
    ap.add_argument("identifiers", nargs="*", help="CAS or names, comma/space separated")
    ap.add_argument("--file", help="text file with CAS entries, one per line")
    ap.add_argument("--llm", default="offline", choices=["offline","anthropic","openai","ollama"])
    ap.add_argument("--detail", action="store_true", help="full per-CAS verbose report")
    args = ap.parse_args()

    ids = parse_ids(args)
    if not ids:
        ap.print_help(); sys.exit(1)

    if args.detail:
        for r in robust_runner.run_many(ids, llm_mode=args.llm):
            print(pipeline.pretty_report(r))
            print()
    else:
        rows = robust_runner.run_many(ids, llm_mode=args.llm)
        robust_runner.print_table(rows)

if __name__ == "__main__":
    main()
