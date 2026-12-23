"""Review one of this repo's own pull requests (read-only).

Usage: python scripts/review_pr.py [<pr-number>] [--run-checks] [--json]

Factory development only; it is not a factory command and needs no target.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from factory.prreview import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
