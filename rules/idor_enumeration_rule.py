"""Rule 2 (IDOR Probing): Flags /loans/<id> probing across distinct IDs or 403 denials."""

import re
from collections import defaultdict

DESCRIPTION = (
    "Detects a user querying multiple distinct /loans/<id> targets or hitting 403 "
    "on /loans/<id> (tuned to ignore repeated views of a single loan ID)."
)

LINE_RE = re.compile(
    r'^\S+\s+ip=(?P<ip>\S+)\s+user=(?P<user>\S+)\s+method=(?P<method>\S+)\s+path="(?P<path>[^"]+)"\s+status=(?P<status>\d+)'
)
LOAN_RE = re.compile(r"/loans/(\d+)")


def find_alerts(lines: list[str], tuned: bool = False) -> list[str]:
    """
    tuned=False (v1): flags any /loans/<id> hit once a user makes >=2 /loans/<id> requests
                    (even to the same ID) or gets a 403.
    tuned=True  (v2): flags only when a user queries >1 distinct /loans/<id> ID or gets a 403.
    """
    counts_by_user = defaultdict(int)
    distinct_ids_by_user = defaultdict(set)
    alerts = []

    for line in lines:
        m = LINE_RE.match(line.strip())
        if not m:
            continue
        user = m.group("user")
        path = m.group("path")
        status = int(m.group("status"))

        lm = LOAN_RE.search(path)
        if not lm:
            continue
        loan_id = lm.group(1)
        counts_by_user[user] += 1
        distinct_ids_by_user[user].add(loan_id)

        if not tuned:
            if status == 403 or counts_by_user[user] >= 2:
                alerts.append(line.strip())
        else:
            if status == 403 or len(distinct_ids_by_user[user]) > 1:
                alerts.append(line.strip())

    return alerts