"""Run Task 5 detection rules against an access log file."""
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from rules import idor_enumeration_rule
from rules import xss_payload_rule


def main():
    log_path = sys.argv[1] if len(sys.argv) > 1 else "logs/access.log"
    tuned = "--tuned" in sys.argv

    with open(log_path, encoding="utf-8") as f:
        lines = [ln for ln in f if ln.strip()]

    xss_alerts = [ln.strip() for ln in lines if xss_payload_rule.match_line(ln)]
    idor_alerts = idor_enumeration_rule.find_alerts(lines, tuned=tuned)

    mode = "TUNED (v2)" if tuned else "BASELINE (v1)"
    print(f"=== Detection Replay [{mode}] on {log_path} ===")
    print(f"XSS rule: {xss_payload_rule.DESCRIPTION}")
    print(f"  Alerts fired: {len(xss_alerts)}")
    for a in xss_alerts:
        print(f"    - {a}")

    print(f"IDOR rule: {idor_enumeration_rule.DESCRIPTION}")
    print(f"  Alerts fired: {len(idor_alerts)}")
    for a in idor_alerts:
        print(f"    - {a}")


if __name__ == "__main__":
    main()