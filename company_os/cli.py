import argparse
from datetime import date, timedelta
import json
from pathlib import Path
from .catalog import SkillCatalog
from .planner import DemoPlanner, OpenAICompatiblePlanner
from .runtime import Company
from .store import Store


def main(argv=None):
    p=argparse.ArgumentParser(description="Run a self-operating simulated company")
    p.add_argument("--root", type=Path, default=Path.cwd(), help="directory with config/ and skills/")
    p.add_argument("--db", type=Path, default=Path("company.sqlite"))
    p.add_argument("--backend", choices=["demo","model"], default="demo")
    subs=p.add_subparsers(dest="command",required=True)
    run=subs.add_parser("run", help="run business days")
    run.add_argument("--date",type=date.fromisoformat,default=date.today())
    run.add_argument("--days",type=int,default=1)
    for name in ("status","trace","artifacts"):
        s=subs.add_parser(name)
        s.add_argument("--date",type=date.fromisoformat,default=date.today())
    for name in ("approve","reject"):
        s=subs.add_parser(name)
        s.add_argument("approval_id")
    args=p.parse_args(argv)
    config=json.loads((args.root/"config/company.json").read_text())
    fixtures=json.loads((args.root/"config/fixtures.json").read_text())
    store=Store(args.db)
    planner=OpenAICompatiblePlanner() if args.backend=="model" and args.command=="run" else DemoPlanner()
    company=Company(config,fixtures,SkillCatalog(args.root/"skills"),store,planner)
    failed=False
    if args.command=="run":
        if not 1<=args.days<=30: p.error("--days must be between 1 and 30")
        result=[company.run_day((args.date+timedelta(days=i)).isoformat()) for i in range(args.days)]
        failed=any(t["status"]!="done" for day in result for t in day["tasks"])
    elif args.command=="status":
        result=company.summary(args.date.isoformat())
    elif args.command=="trace":
        result=store.traces(args.date.isoformat())
    elif args.command=="artifacts":
        result=store.artifacts(args.date.isoformat())
    else:
        result={"approval":args.approval_id,"status":store.decide(args.approval_id,args.command=="approve"),
                "simulation":True,"actual_external_actions":0}
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return 1 if failed else 0


if __name__=="__main__":
    raise SystemExit(main())
