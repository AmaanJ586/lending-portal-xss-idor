# Handover Note – Microfinance Borrower Portal Security Engagement

**Intern:** Amaan Jahangir  
**Organisation:** Ezitech Software House  
**Project:** Secure Refactor and Retest of a Sample Lending Portal (XSS and IDOR)  
**Scope:** Local lab instance only (`http://127.0.0.1:5000`) using generated sample data.

---

## 1. Findings
- **Reflected XSS (`/profile?msg=`):** Unescaped query input rendered into the profile notice box allowed script injection in the baseline build.
- **Broken Object Level Authorization / IDOR (`/loans/<int:loan_id>`):** Authenticated borrowers could request other borrowers' loan records by changing the numeric loan ID without ownership or admin checks.
- **Session & Query Hardening Gaps:** Baseline session handling lacked explicit login session rotation and logout cookie invalidation, alongside ensuring all SQLite queries stay strictly parameterized.

## 2. Fixes Applied (`app/app.py`)
- **XSS Mitigation:** Added server-side length/character validation on `msg` and rendered notice text through Jinja template escaping without `| safe`.
- **IDOR Mitigation:** Enforced borrower ownership (`loan["borrower_id"] == session.get("user_id")`) or `session.get("role") == "admin"` on `/loans/<int:loan_id>`, returning `403 Forbidden` for unauthorized loan IDs.
- **Parameterized Queries:** Kept SQLite queries bound with `?` parameters.
- **Session Safeguards:** Cleared prior session state and generated a new `session_id` token on `/login`; cleared session state and expired the session cookie on `/logout`.

## 3. Retest Result (`RETEST_LOG_TASK4.md`)
- **IDOR:** `GET /loans/101` for `borrower1` returns `200 OK`; `GET /loans/102` for `borrower1` changed from `200 OK` (exposing `borrower2` sample data) to `403 FORBIDDEN` (`Access Denied`).
- **Reflected XSS:** `GET /profile?msg=<script>alert('xss-lab')</script>` no longer injects `<script>` into the response HTML.
- **Sessions:** Login issues a new session cookie/ID, and `/logout` expires the cookie so subsequent `/profile` requests redirect to `/login`.

## 4. Detection Rules (`rules/` & `DETECTION_RESULTS_TASK5.md`)
- **`rules/xss_payload_rule.py`:** Flags script tags (plain or URL-encoded), `javascript:` URIs, and common inline event handlers in logged request paths.
- **`rules/idor_enumeration_rule.py`:** Flags `/loans/<id>` `403` responses and repeated/multi-ID loan lookups (`--tuned` focuses on `403`s or `>1` distinct loan ID per user to cut repeated single-loan false positives).
- **`rules/run_rules.py`:** Replays access logs (`logs/access.log`) in baseline or `--tuned` mode and reports alert counts.