"""Word-for-word check: the repaired reference text holds exactly the raw extraction's tokens, page by page."""

import pathlib
import sys
from collections import Counter

from kb.extract import read_pages
from kb.hebrew import tokens


def check_reference(raw: dict[int, str], ref: dict[int, str]) -> list[str]:
    """One message per page whose token multiset differs, and per missing or extra page."""
    msgs = []
    for n in sorted(set(raw) | set(ref)):
        if n not in ref:
            msgs.append(f"page {n}: missing from reference")
            continue
        if n not in raw:
            msgs.append(f"page {n}: not in raw extraction")
            continue
        want, got = Counter(tokens(raw[n])), Counter(tokens(ref[n]))
        missing, extra = want - got, got - want
        if missing or extra:
            fmt = lambda c: " ".join(f"{t}×{k}" if k > 1 else t for t, k in sorted(c.items()))
            msgs.append(f"page {n}: missing [{fmt(missing)}] extra [{fmt(extra)}]")
    return msgs


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    source = pathlib.Path(argv[0] if argv else "source")
    msgs = check_reference(read_pages(source / "guide.raw.txt"), read_pages(source / "guide.txt"))
    for m in msgs:
        print(m)
    return 1 if msgs else 0


if __name__ == "__main__":
    sys.exit(main())
