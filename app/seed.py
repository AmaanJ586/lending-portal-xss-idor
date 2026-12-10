import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "portal.db")

USERS = [
    # (username, password, role, full_name, national_id, bank_account)
    ("admin", "Admin@123", "admin", "Portal Operations Admin", "00000-0000000-0", "PK00-LAB0-000000000000"),
    ("borrower1", "Pass@101", "borrower", "Tariq Mahmood (Sample)", "99101-1000001-1", "PK00-LAB0-100000000001"),
    ("borrower2", "Pass@102", "borrower", "Sadia Tariq (Sample)", "99101-1000002-2", "PK00-LAB0-100000000002"),
    ("borrower3", "Pass@103", "borrower", "Kamran Raza (Sample)", "99101-1000003-3", "PK00-LAB0-100000000003"),
    ("borrower4", "Pass@104", "borrower", "Nadia Hussain (Sample)", "99101-1000004-4", "PK00-LAB0-100000000004"),
    ("borrower5", "Pass@105", "borrower", "Faisal Iqbal (Sample)", "99101-1000005-5", "PK00-LAB0-100000000005"),
    ("borrower6", "Pass@106", "borrower", "Hina Siddiqui (Sample)", "99101-1000006-6", "PK00-LAB0-100000000006"),
    ("borrower7", "Pass@107", "borrower", "Asadullah Khan (Sample)", "99101-1000007-7", "PK00-LAB0-100000000007"),
    ("borrower8", "Pass@108", "borrower", "Rabia Nawaz (Sample)", "99101-1000008-8", "PK00-LAB0-100000000008"),
    ("borrower9", "Pass@109", "borrower", "Zeeshan Ahmed (Sample)", "99101-1000009-9", "PK00-LAB0-100000000009"),
    ("borrower10", "Pass@110", "borrower", "Mehwish Javed (Sample)", "99101-1000010-1", "PK00-LAB0-100000000010"),
    ("borrower11", "Pass@111", "borrower", "Salman Farooq (Sample)", "99101-1000011-2", "PK00-LAB0-100000000011"),
    ("borrower12", "Pass@112", "borrower", "Ayesha Baig (Sample)", "99101-1000012-3", "PK00-LAB0-100000000012"),
    ("borrower13", "Pass@113", "borrower", "Hamza Qureshi (Sample)", "99101-1000013-4", "PK00-LAB0-100000000013"),
    ("borrower14", "Pass@114", "borrower", "Sana Mir (Sample)", "99101-1000014-5", "PK00-LAB0-100000000014"),
    ("borrower15", "Pass@115", "borrower", "Danial Cheema (Sample)", "99101-1000015-6", "PK00-LAB0-100000000015"),
]

# (loan_id, borrower_username, loan_type, principal_usd, balance_usd, status, repayment_history)
LOANS = [
    (101, "borrower1", "Micro-Enterprise Working Capital", 2500, 1400, "Active", "6 of 12 monthly installments paid on time"),
    (102, "borrower2", "Sewing Machine Upgrade Loan", 1200, 600, "Active", "5 of 10 installments paid on time"),
    (103, "borrower3", "Retail Inventory Advance", 3000, 900, "Active", "7 of 10 installments paid on time"),
    (104, "borrower4", "Solar Pump Support Loan", 1800, 0, "Closed", "12 of 12 installments paid in full"),
    (105, "borrower5", "Dairy Livestock Loan", 2200, 1540, "Active", "3 of 10 installments paid on time"),
    (106, "borrower6", "Home Loom Expansion Loan", 1500, 750, "Active", "4 of 8 installments paid on time"),
    (107, "borrower7", "Agro Seed & Fertilizer Loan", 1000, 250, "Active", "6 of 8 installments paid on time"),
    (108, "borrower8", "Tailoring Shop Equipment Loan", 1600, 1200, "Late (5d)", "2 of 8 installments paid; 1 slightly late"),
    (109, "borrower9", "Small Fleet Delivery Loan", 4000, 2800, "Active", "3 of 10 installments paid on time"),
    (110, "borrower10", "Handicraft Raw Material Loan", 950, 0, "Closed", "6 of 6 installments paid in full"),
    (111, "borrower11", "Cold Storage Crate Loan", 2100, 1470, "Active", "3 of 10 installments paid on time"),
    (112, "borrower12", "Bakery Oven Upgrade Loan", 1750, 875, "Active", "4 of 8 installments paid on time"),
    (113, "borrower13", "Packaging Press Loan", 2600, 1820, "Active", "3 of 10 installments paid on time"),
    (114, "borrower14", "Textile Sample Loom Loan", 1400, 700, "Active", "4 of 8 installments paid on time"),
    (115, "borrower15", "Local Market Stall Loan", 1100, 550, "Active", "3 of 6 installments paid on time"),
]


def seed_database():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            full_name TEXT NOT NULL,
            national_id TEXT NOT NULL,
            bank_account TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE loans (
            id INTEGER PRIMARY KEY,
            borrower_id INTEGER NOT NULL,
            loan_type TEXT NOT NULL,
            principal_usd INTEGER NOT NULL,
            balance_usd INTEGER NOT NULL,
            status TEXT NOT NULL,
            repayment_history TEXT NOT NULL,
            FOREIGN KEY (borrower_id) REFERENCES users (id)
        )
    """)

    cur.executemany(
        """
        INSERT INTO users (username, password, role, full_name, national_id, bank_account)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        USERS,
    )

    cur.execute("SELECT id, username FROM users")
    user_map = {row[1]: row[0] for row in cur.fetchall()}

    loan_rows = [
        (
            loan_id,
            user_map[borrower_username],
            loan_type,
            principal_usd,
            balance_usd,
            status,
            repayment_history,
        )
        for (
            loan_id,
            borrower_username,
            loan_type,
            principal_usd,
            balance_usd,
            status,
            repayment_history,
        ) in LOANS
    ]

    cur.executemany(
        """
        INSERT INTO loans (id, borrower_id, loan_type, principal_usd, balance_usd, status, repayment_history)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        loan_rows,
    )

    conn.commit()
    conn.close()
    print(f"Seeded {DB_PATH} with {len(USERS) - 1} sample borrowers, 1 admin, and {len(LOANS)} loans.")


if __name__ == "__main__":
    seed_database()