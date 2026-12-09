"""pipeline ingest <file> | pipeline rebuild [--from s02]"""
import argparse
import sys
from pathlib import Path

from . import runner
from .db import RunInProgress, connect
from .modelcheck import ModelHashError
from .stages.s01_fit_dataset import AlreadyIngested


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="pipeline", description="Load hotel reviews and rank hotels per aspect.")
    sub = parser.add_subparsers(dest="command", required=True)
    p_ingest = sub.add_parser("ingest", help="load a review batch CSV, then run s01 to s05 on it")
    p_ingest.add_argument("file", type=Path)
    p_rebuild = sub.add_parser("rebuild", help="recompute every score after a scoring change")
    p_rebuild.add_argument("--from", dest="from_stage", choices=["s02", "s03"], default="s03",
                           help="s02 also re-punctuates every review first")
    args = parser.parse_args(argv)

    try:
        if args.command == "ingest" and not args.file.is_file():
            raise FileNotFoundError(f"{args.file} doesn't exist. Batch files go in data/incoming/.")
        runner.verify_models()
        with connect() as conn:
            models = runner.Models()
            if args.command == "ingest":
                run_id = runner.ingest(conn, args.file, models)
            else:
                run_id = runner.rebuild(conn, models, args.from_stage)
        print(f"run {run_id} succeeded")
        return 0
    except (RunInProgress, AlreadyIngested, ModelHashError, FileNotFoundError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
