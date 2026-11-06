"""Command line interface."""

import argparse
import json
import sys
from typing import List, Optional

from .audio import load_wav
from .compare import compare
from .reference import reference_path


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(
        prog="roc-cmp",
        description="Score how much a dumped (received) WAV file was distorted relative to the "
        "reference WAV. 100 = identical, 0 = no transmission detected. Leading/trailing silence "
        "and a partially sent file are not penalised; gaps and distortion inside the received "
        "span are.",
    )
    p.add_argument("reference", nargs="?", help="reference WAV file")
    p.add_argument("dump", nargs="?", help="dumped (received) WAV file")
    p.add_argument("--min-score", type=float, metavar="N", help="exit with status 1 if score is below N")
    p.add_argument("--max-score", type=float, metavar="N", help="exit with status 1 if score is above N")
    p.add_argument(
        "--reference-path",
        nargs="?",
        const="",
        metavar="OUT.wav",
        help="put a reference wav file at the provided path or print the path of the bundled reference mp3",
    )
    p.add_argument("--reference-start", type=float, metavar="SEC", help="with --reference-path OUT.wav: cut the reference from SEC")
    p.add_argument("--reference-end", type=float, metavar="SEC", help="with --reference-path OUT.wav: cut the reference up to SEC")
    p.add_argument("--events", "-e", action="store_true", help="list every detected glitch")
    p.add_argument("--json", action="store_true", help="print machine-readable JSON")
    p.add_argument(
        "--threshold",
        type=float,
        default=2.5,
        metavar="DB",
        help="log-spectral distance (dB) above which a frame is a glitch (default: %(default)s)",
    )
    p.add_argument(
        "--margin",
        type=float,
        default=0.1,
        metavar="SEC",
        help="listening time ruined on each side of a glitch (default: %(default)s)",
    )
    a = p.parse_args(argv)

    if a.reference_path is not None:
        sys.exit(0 if reference_path(a.reference_path or None, a.reference_start, a.reference_end) else 1)
    if a.reference_start is not None or a.reference_end is not None:
        p.error("--reference-start/--reference-end require --reference-path")
    if a.reference is None or a.dump is None:
        p.error("the following arguments are required: reference, dump")

    try:
        ref, dump = load_wav(a.reference), load_wav(a.dump)
    except (OSError, ValueError) as e:
        print("error: {}".format(e), file=sys.stderr)
        return 2

    r = compare(ref, dump, lsd_threshold=a.threshold, margin_s=a.margin)
    if a.json:
        print(json.dumps(r.to_dict(), indent=2))
    else:
        print(r.fmt(a.events))
    lo, hi = a.min_score, a.max_score
    if (lo is not None and r.score < lo) or (hi is not None and r.score > hi):
        return 1
    return 0
