# Microfinance Borrower Portal – Security Refactor, Retest & Detection

**Intern:** Amaan Jahangir  
**Organisation:** Ezitech Software House  
**Technology:** Cyber Security (Advanced)  
**Project:** Secure Refactor and Retest of a Sample Lending Portal (XSS and IDOR)  

## Overview
A small local Flask + SQLite web portal for a fictional microfinance lender, built to establish a vulnerable baseline commit for incremental security testing and remediation. All user, borrower, and loan records are generated sample data running strictly on a local machine.

## Repository Structure
* `app/app.py` – Flask application with login (`/login`), profile (`/profile`), loan detail (`/loans/<int:loan_id>`), and admin borrower/loan list (`/admin`) pages
* `app/seed.py` – script that creates `app/portal.db` and seeds sample users and loans
* `app/requirements.txt` – Python dependencies (`Flask`)
* `.gitignore` – ignores virtual environments, cache files, and local SQLite database (`*.db`)
* `README.md` – setup instructions and sample data summary
* `findings-task-2.md` - baseline XSS and IDOR proof-of-concept findings

## Seeded Sample Data
Running `app/seed.py` populates `app/portal.db` with:
* **1 Admin account:** `admin` (`Admin@123`)
* **15 Sample borrower accounts:** `borrower1` through `borrower15` (`Pass@101` through `Pass@115`), each with a clearly marked sample full name (e.g., `Tariq Mahmood (Sample)`), fake national ID (`99101-1000001-1` to `99101-1000015-6`), and fake bank account (`PK00-LAB0-100000000001` to `PK00-LAB0-100000000015`)
* **15 Sample loan records:** Loan IDs `101` through `115` linked to `borrower1` through `borrower15` with sample loan types, principal/balance amounts in USD, statuses, and repayment histories

### Sample Logins (Local Lab Only)
| Username | Password | Role | Notes |
|---|---|---|---|
| `admin` | `Admin@123` | `admin` | Sample operations account |
| `borrower1` | `Pass@101` | `borrower` | Linked to sample Loan `#101` |
| `borrower2` | `Pass@102` | `borrower` | Linked to sample Loan `#102` |
| `borrower3`–`borrower15` | `Pass@103`–`Pass@115` | `borrower` | Linked to sample Loans `#103`–`#115` |

## Deliberate Baseline Flaws (For Later Remediation)
* **Reflected XSS:** The `/profile` route reads the `msg` query parameter and renders it directly into HTML without escaping.
* **IDOR:** The `/loans/<int:loan_id>` route fetches any loan by ID without checking whether the signed-in user owns the loan or has an `admin` role.

## How to Run Locally

### Windows (PowerShell / CMD)
```powershell
python -m venv app\.venv
app\.venv\Scripts\activate
pip install -r app\requirements.txt
python app\seed.py
python app\app.py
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