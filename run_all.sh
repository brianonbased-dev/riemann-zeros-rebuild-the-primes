#!/bin/sh
# Re-run the whole rung-1 pipeline from a cold checkout:
# ingest -> selfcheck -> sweep -> verification tier -> fault suite.
# Exit code is the fault suite's (nonzero while its verdict is FAIL —
# see fault-suite/FS_FINDINGS.md). Requires: python3 with numpy and
# mpmath (pip install -r requirements.txt). Matplotlib is needed
# only for render/plate.py, not for the numbers.
set -e
cd "$(dirname "$0")"
python3 reference/ingest.py > results/ingest_report.json
python3 reference/selfcheck.py
python3 reference/sweep.py
python3 reference/verify_tier.py
python3 fault-suite/fault_suite.py --sides pipeline --out-prefix fault_results
