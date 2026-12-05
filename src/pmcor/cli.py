"""Command-line interface.

  pmcor compute record.json [--boundary reaction,workup] [--json]
  pmcor compare a.json b.json [--boundary reaction,workup]
  pmcor scenarios batch.json flow.json [--post workup,purification]
  pmcor examples
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict

from .metrics import compare, compute
from .record import load
from .report import summary
from .scenarios import boundary_scenarios


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="pmcor", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("compute"); c.add_argument("records", nargs="+")
    c.add_argument("--boundary"); c.add_argument("--json", action="store_true")
    k = sub.add_parser("compare"); k.add_argument("a"); k.add_argument("b"); k.add_argument("--boundary")
    s = sub.add_parser("scenarios"); s.add_argument("batch"); s.add_argument("flow"); s.add_argument("--post")
    sub.add_parser("examples")
    args = ap.parse_args(argv)
    bnd = args.boundary.split(",") if getattr(args, "boundary", None) else None

    if args.cmd == "compute":
        for path in args.records:
            proc = load(path)
            res = compute(proc, bnd)
            print(json.dumps(asdict(res), indent=2) if args.json else summary(res, proc))
            print()
    elif args.cmd == "examples":
        from . import list_examples
        print("\n".join(list_examples()))
    elif args.cmd == "scenarios":
        post = args.post.split(",") if args.post else None
        ss = boundary_scenarios(load(args.batch), load(args.flow), post)
        print(f"batch: {ss.batch_name}\nflow:  {ss.flow_name}\n")
        for r in ss.rows():
            print(f"{r['scenario']:<3} {r['description']:<48} batch {r['batch_pmi']:8.1f}  flow {r['flow_pmi']:8.1f}  ratio {r['ratio_batch_over_flow']:6.2f}  -> {r['favoured']}")
        print(f"\nAsymmetric boundaries move the ratio by up to {ss.max_shift:.1f}x relative to C."
              + (" The favoured route REVERSES with the boundary." if ss.reverses else " The favoured route does not change."))
    else:
        cmp = compare(load(args.a), load(args.b), bnd)
        print(summary(cmp.a)); print(); print(summary(cmp.b)); print()
        for w in cmp.warnings:
            print("WARNING:", w)
        for m, r in cmp.ratios.items():
            print(f"{m}: A/B = {'n/a' if r is None else f'{r:.2f}'}  ->  {cmp.verdict(m)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
