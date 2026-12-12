# Task 5 – Access Log Detection Rules & Replay Results

**Intern:** Amaan Jahangir  
**Organisation:** Ezitech Software House  
**Project:** Secure Refactor and Retest of a Sample Lending Portal (XSS and IDOR)  
**Log Source:** `logs/access.log` (local replay of benign traffic + XSS and IDOR requests)

---

## Detection Rules Added (`rules/`)

- `rules/xss_payload_rule.py` — Flags logged request paths/queries matching script tags (literal or URL-encoded), `javascript:` schemes, or inline event handlers (`onerror=`, `onload=`, `mouseover=`, `focus=`).
- `rules/idor_enumeration_rule.py` — Flags `/loans/<id>` requests that receive `403` or indicate probing across `/loans/<id>` endpoints (`v1` flags repeated `/loans/<id>` hits by the same user after the first request or any `403`; `--tuned` / `v2` flags `403`s or when a user accesses more than one distinct loan ID).
- `rules/run_rules.py` — CLI runner that evaluates both rules against a target log file in baseline (`v1`) or `--tuned` (`v2`) mode.

---

## Log Replay Results (Before & After Tuning)

| Rule / Mode | Alerts Fired | True Positives (TP) | False Positives (FP) | Tuning & Notes |
| :--- | :---: | :---: | :---: | :--- |
| XSS Rule (`v1`) | 1 | 1 | 0 | Caught `/profile?msg=%3Cscript%3Ealert%28%27xss-lab%27%29%3C%2Fscript%3E`; ignored `/profile?msg=Welcome`. |
| IDOR Rule — Baseline (`v1`) | 2 | 2 | 0 | Flagged `/loans/102` (`403`) and `/loans/103` (`403`); would over-alert if a user revisits their own single loan ID multiple times. |
| IDOR Rule — Tuned (`--tuned` / `v2`) | 2 | 2 | 0 | Requires `>1` distinct loan ID for a user or a `403` status on `/loans/<id>`, reducing false positives on repeated single-loan views. |