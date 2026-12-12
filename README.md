# Microfinance Borrower Portal – Security Refactor, Retest & Detection

**Intern:** Amaan Jahangir  
**Organisation:** Ezitech Software House  
**Technology:** Cyber Security (Advanced)  
**Project:** Secure Refactor and Retest of a Sample Lending Portal (XSS and IDOR)  

**Demo Video (2–3 min):** [Watch Walkthrough Demo](demo/lending-portal-demo.mp4)

## Overview
A local Flask + SQLite web portal for a fictional microfinance lender, built for incremental security testing, remediation, before/after retesting, and access-log detection. All user, borrower, and loan records are generated sample data running strictly on a local machine.

## Repository Structure
- `app/app.py` – Flask application with login (`/login`), profile (`/profile`), loan detail (`/loans/<int:loan_id>`), and admin borrower/loan list (`/admin`) pages, plus request access logging
- `app/seed.py` – Script that creates `app/portal.db` and seeds sample users and loans
- `app/requirements.txt` – Python dependencies (`Flask`)
- `rules/` – Detection rule modules (`xss_payload_rule.py`, `idor_enumeration_rule.py`, `run_rules.py`, `__init__.py`)
- `findings-task-2.md` – Baseline XSS and IDOR proof-of-concept findings
- `retest_log_task4.md` – Before/after retest evidence for XSS, IDOR, and session controls
- `secure-coding-note.md` – Developer guidance for each fix and session safeguard
- `detection-results-task5.md` – Access-log replay alert counts, true/false positives, and tuning results
- `handover-note.md` – Concise summary of findings, fixes, retest results, and detection rules
- `.gitignore` – Ignores virtual environments, cache files, local SQLite databases (`*.db`), logs, and temporary cookie files
- `README.md` – Setup, run, retest, detection rule, and demo instructions
- `demo/` - demo video (`lending-portal-demo.mp4`)
## Seeded Sample Data
Running `app/seed.py` populates `app/portal.db` with:
- **1 Admin account:** `admin` (`Admin@123`)
- **15 Sample borrower accounts:** `borrower1` through `borrower15` (`Pass@101` through `Pass@115`), each with a clearly marked sample full name (e.g., `Tariq Mahmood (Sample)`), fake national ID (`99101-1000001-1` to `99101-1000015-6`), and fake bank account (`PK00-LAB0-100000000001` to `PK00-LAB0-100000000015`)
- **15 Sample loan records:** Loan IDs `101` through `115` linked to `borrower1` through `borrower15` with sample loan types, principal/balance amounts in USD, statuses, and repayment histories

### Sample Logins (Local Lab Only)
| Username | Password | Role | Notes |
|---|---|---|---|
| `admin` | `Admin@123` | `admin` | Sample operations account |
| `borrower1` | `Pass@101` | `borrower` | Linked to sample Loan `#101` |
| `borrower2` | `Pass@102` | `borrower` | Linked to sample Loan `#102` |
| `borrower3`–`borrower15` | `Pass@103`–`Pass@115` | `borrower` | Linked to sample Loans `#103`–`#115` |

## Security Fixes Applied (Task 3)
- **Reflected XSS:** Server-side input validation on `msg` plus Jinja template auto-escaping (without `| safe`) on `/profile`.
- **IDOR:** Ownership and `admin` role checks on `/loans/<int:loan_id>`, returning `403` when an unauthorized user requests another borrower's loan.
- **SQL Injection:** Parameterized `?` placeholders across SQLite queries.
- **Session Safeguards:** Session rotation (`session.clear()` and new `session_id`) on `/login` and explicit session/cookie invalidation on `/logout`.

## How to Run Locally

### Windows (PowerShell / CMD)
```powershell
python -m venv app\.venv
app\.venv\Scripts\activate
pip install -r app\requirements.txt
py app\seed.py
py app\app.py
```

### macOS / Linux
```bash
python3 -m venv app/.venv
source app/.venv/bin/activate
pip install -r app/requirements.txt
python3 app/seed.py
python3 app/app.py
```

Open `http://127.0.0.1:5000` in your browser to test `/login`, `/profile`, `/loans/<int:loan_id>`, and `/admin`.

## Repeat the Retest (Task 4)
With the app running on `http://127.0.0.1:5000`:

```powershell
curl.exe -i -c cookies_retest.txt -d "username=borrower1&password=Pass@101" [http://127.0.0.1:5000/login](http://127.0.0.1:5000/login)
curl.exe -i -b cookies_retest.txt "[http://127.0.0.1:5000/loans/101](http://127.0.0.1:5000/loans/101)"
curl.exe -i -b cookies_retest.txt "[http://127.0.0.1:5000/loans/102](http://127.0.0.1:5000/loans/102)"
curl.exe -i -b cookies_retest.txt --get --data-urlencode "msg=<script>alert('xss-lab')</script>" "[http://127.0.0.1:5000/profile](http://127.0.0.1:5000/profile)"
curl.exe -i -b cookies_retest.txt "[http://127.0.0.1:5000/logout](http://127.0.0.1:5000/logout)"
```

## Detection Rules & Log Replay (Task 5)

1. Start the Flask app (`py app/app.py`) to generate request entries in `logs/access.log`.
2. Replay sample requests against `http://127.0.0.1:5000` (login, benign `/profile?msg=Welcome`, XSS payload on `/profile?msg=`, own loan `/loans/101`, and unauthorized loans `/loans/102`, `/loans/103`).
3. Run the detection rules against the log file:

```powershell
py rules/run_rules.py logs/access.log
py rules/run_rules.py logs/access.log --tuned
```

## Lab Isolation
All testing runs locally on my own laptop using generated sample data only. No real systems, real individuals, or real personal/financial records are involved.