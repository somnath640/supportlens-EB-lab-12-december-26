import argparse, json
from .app import make_answer, activate, set_chaos, read_active

def main():
    p=argparse.ArgumentParser(prog="supportlens")
    sub=p.add_subparsers(dest="cmd",required=True)
    ask=sub.add_parser("ask"); ask.add_argument("question"); ask.add_argument("--tier",default="L1",choices=["public","L1","L2","security"]); ask.add_argument("--version")
    versions=sub.add_parser("versions"); versions.add_argument("action",choices=["list","activate","rollback"]); versions.add_argument("--to",default="v1")
    chaos=sub.add_parser("chaos"); chaos.add_argument("action",choices=["set","clear"]); chaos.add_argument("--component"); chaos.add_argument("--mode")
    demo=sub.add_parser("demo")
    args=p.parse_args()
    if args.cmd=="ask": print(json.dumps(make_answer(args.question,args.tier,args.version),indent=2))
    elif args.cmd=="versions":
        if args.action=="list": print(json.dumps({"versions":["v1","v2"],"active":read_active()},indent=2))
        else: print(json.dumps(activate(args.to,"cli "+args.action),indent=2))
    elif args.cmd=="chaos":
        if args.action=="clear": set_chaos()
        else:
            set_chaos(args.component,args.mode)
            # Store simple live state for process-local demos.
        print(json.dumps({"chaos_action":args.action,"component":args.component,"mode":args.mode}))
    elif args.cmd=="demo":
        from scripts.run_demo import run
        run()
