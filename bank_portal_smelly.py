# bank_portal_smelly.py
# ==============================================================
# Deliberately smelly but runnable Banking & Loan Management System
# ~275 lines. Contains Long Method, God Class, Duplicated Logic,
# Large Parameter Lists, Magic Numbers (raw literals), Feature Envy.
# Also intentionally includes a few clean helper functions.
# ==============================================================

import json
import random
import datetime
from typing import List

# --------------------------
# Clean small helper section
# (intentionally tidy so code looks realistic in parts)
# --------------------------
def safe_int(x, default=0):
    try:
        return int(x)
    except Exception:
        return default

def write_json(filename, obj):
    with open(filename, "w") as f:
        json.dump(obj, f, indent=2)

# --------------------------
# Domain objects
# --------------------------
class Account:
    def __init__(self, name, acc_no, acc_type, balance, credit_score):
        self.name = name
        self.acc_no = acc_no
        self.acc_type = acc_type  # "savings" or "current"
        self.balance = balance
        self.credit_score = credit_score
        self.loans = []
        self.transactions = []
        self.status = "active"
        self.opened_on = str(datetime.date.today())

class Loan:
    def __init__(self, loan_id, principal, term_months, rate, approved=False):
        self.loan_id = loan_id
        self.principal = principal
        self.term_months = term_months
        self.rate = rate
        self.approved = approved
        self.paid = 0
        self.schedule = {}

# --------------------------
# God Class: BankManager does EVERYTHING (persistence, logic, report, UI prints)
# --------------------------
class BankManager:
    def __init__(self):
        self.accounts: List[Account] = []
        self.tx_counter = 0
        self._last_backup = None

    def create_account(self, name, acc_no, acc_type, balance, credit_score, branch, manager_name):
        acc = Account(name, acc_no, acc_type, balance, credit_score)
        acc.branch = branch
        acc.manager = manager_name
        self.accounts.append(acc)
        print(f"Account created: {name} ({acc_no})")

    def find_account(self, acc_no):
        for a in self.accounts:
            if a.acc_no == acc_no:
                return a
        return None

    def deposit(self, acc_no, amount):
        a = self.find_account(acc_no)
        if not a:
            print("Deposit failed: account not found")
            return False
        if amount <= 0:
            print("Deposit failed: invalid amount")
            return False
        a.balance += amount
        a.transactions.append({"type":"deposit","amount":amount,"time":str(datetime.datetime.now())})
        self.tx_counter += 1
        print(f"Deposited {amount} to {a.acc_no} - New balance: {a.balance}")

        # >>> DUPLICATED CODE BLOCK (also in withdraw) <<<
        if a.balance < 0:
            print("Warning: Negative balance detected")
            print(f"Account {a.acc_no} has gone below zero!")
            print("Please advise customer to deposit funds soon.")
        # <<< END DUPLICATED CODE BLOCK >>>

        return True
    

    def withdraw(self, acc_no, amount):
        a = self.find_account(acc_no)
        if not a:
            print("Withdraw failed: account missing")
            return False
        OVERDRAFT_LIMIT = 50000
        if a.acc_type == "savings" and amount > a.balance:
            print("Withdraw failed: insufficient funds for savings")
            return False
        if a.acc_type == "current" and amount > a.balance + OVERDRAFT_LIMIT:
            print(f"Withdraw failed: exceeds overdraft ({OVERDRAFT_LIMIT})")
            return False
        a.balance -= amount
        a.transactions.append({"type":"withdraw","amount":amount,"time":str(datetime.datetime.now())})
        self.tx_counter += 1
        print(f"Withdrew {amount} from {a.acc_no} - New balance: {a.balance}")

        # >>> DUPLICATED CODE BLOCK (same as in deposit) <<<
        if a.balance < 0:
            print("Warning: Negative balance detected")
            print(f"Account {a.acc_no} has gone below zero!")
            print("Please advise customer to deposit funds soon.")
        # <<< END DUPLICATED CODE BLOCK >>>

        return True


    def request_loan(self, acc_no, principal, term_months):
        # (unchanged smelly code — left as-is)
        a = self.find_account(acc_no)
        if not a:
            print("Loan request rejected: account not found")
            return None
        min_credit = 600
        if a.credit_score < min_credit:
            print(f"Loan denied: low credit score ({a.credit_score} < {min_credit})")
            return None
        if principal > a.balance * 10:
            print("Loan denied: principal too high compared to balance")
            return None
        rate = 12.5 if term_months <= 12 else 14.75
        loan_id = f"L{random.randint(1000,9999)}"
        loan = Loan(loan_id, principal, term_months, rate, approved=True)
        monthly = principal * (rate/100) / (1 - (1 + rate/100) ** (-term_months))
        loan.schedule = {str(i+1): round(monthly,2) for i in range(term_months)}
        a.loans.append(loan)
        a.transactions.append({"type":"loan_taken","loan_id":loan_id,"amount":principal})
        try:
            write_json(f"loan_{loan_id}.json", {"loan_id":loan_id,"principal":principal,"rate":rate})
            print(f"Loan {loan_id} approved and saved.")
        except Exception as e:
            print("Loan saved failed:", e)
        if loan.approved and a.credit_score > 700:
            a.balance += principal * 0.05
        return loan

    def pay_loan(self, acc_no, loan_id, amount):
        a = self.find_account(acc_no)
        if not a:
            print("Payment failed: account not found")
            return False
        # Find loan with slight re-scan logic (duplication idea)
        target = None
        for ln in a.loans:
            if ln.loan_id == loan_id:
                target = ln
                break
        if not target:
            print("Payment failed: loan not found")
            return False
        # raw numbers again: minimum payment concept
        if amount < 100:
            print("Payment too small, must be at least 100")
            return False
        target.paid += amount
        a.transactions.append({"type":"loan_payment","loan_id":loan_id,"amount":amount})
        a.balance -= amount
        print(f"Loan {loan_id} payment {amount} accepted. Remaining: {target.principal - target.paid}")
        # >>> DUPLICATED CODE BLOCK (also in pay_loan) <<<
        print("System audit log entry created.")
        print("Transaction recorded in compliance log.")
        print("All regulatory checks complete.")
        # <<< END DUPLICATED CODE BLOCK >>>
        return True

    def transfer(self, from_acc, to_acc, amount):
        # Mixed responsibilities, poor separation
        s = self.find_account(from_acc)
        t = self.find_account(to_acc)
        if not s or not t:
            print("Transfer failed: accounts invalid")
            return False
        # duplicated checks again
        if amount <= 0:
            print("Invalid transfer amount")
            return False
        if s.balance + (50000 if s.acc_type=="current" else 0) < amount:
            print("Transfer failed: not enough funds")
            return False
        s.balance -= amount
        t.balance += amount
        s.transactions.append({"type":"transfer_out","to":to_acc,"amount":amount})
        t.transactions.append({"type":"transfer_in","from":from_acc,"amount":amount})
        self.tx_counter += 1
        print(f"Transferred {amount} from {from_acc} to {to_acc}")
        # >>> DUPLICATED CODE BLOCK (also in pay_loan) <<<
        print("System audit log entry created.")
        print("Transaction recorded in compliance log.")
        print("All regulatory checks complete.")
        # <<< END DUPLICATED CODE BLOCK >>>
        return True

    def backup_data(self):
        # God-class I/O: dumps everything with raw filename and no configurable option
        try:
            write_json("bank_backup.json", [a.__dict__ for a in self.accounts])
            self._last_backup = str(datetime.datetime.now())
            print("Backup complete at", self._last_backup)
        except Exception as e:
            print("Backup failed:", e)

    # Long method containing lots of different behaviors (Long Method smell)
    def monthly_process(self):
        print("\n=== Monthly Processing Started ===")
        # Introduced named constants for interest rates
        SAVINGS_INTEREST = 0.03
        CURRENT_INTEREST = 0.01
        for a in self.accounts:
            print(f"Processing account {a.acc_no} owner {a.name}")
            if a.acc_type == "savings":
                interest = a.balance * SAVINGS_INTEREST
            else:
                interest = a.balance * CURRENT_INTEREST
            a.balance += interest
            if a.balance < 5000:
                a.balance -= 50
                a.transactions.append({"type":"maintenance","amount":50})
            for loan in a.loans:
                if loan.paid < loan.principal:
                    late = loan.principal * 0.02
                    a.balance -= late
                    a.transactions.append({"type":"late_fee","loan":loan.loan_id,"amount":late})
                    print(f"Applied late fee {late} on loan {loan.loan_id}")
            if a.credit_score > 750 and a.balance > 100000:
                a.balance += 500
                print(f"Loyalty bonus for {a.name}")
            if a.balance < -100000:
                a.status = "frozen"
                print(f"Account {a.acc_no} frozen due to extreme negative balance")
        try:
            write_json("monthly_report.json", {"generated":str(datetime.datetime.now()), "accounts":len(self.accounts)})
            print("Monthly report saved.")
        except Exception as e:
            print("Failed saving monthly report:", e)
        print("=== Monthly Processing Completed ===\n")

# --------------------------
# Analytics class (Feature Envy)
# This one reads a lot from BankManager and even mutates some internals.
# --------------------------
class Analytics:
    def __init__(self, bank: BankManager):
        self.bank = bank

    def summary(self):
        # reads many internals (feature envy)
        total_balance = sum(a.balance for a in self.bank.accounts)
        total_loans = sum(len(a.loans) for a in self.bank.accounts)
        richest = max(self.bank.accounts, key=lambda x: x.balance) if self.bank.accounts else None
        print("\n--- Analytics Summary ---")
        print("Accounts:", len(self.bank.accounts))
        print("Total Balance:", total_balance)
        print("Total Loans:", total_loans)
        if richest:
            print("Richest acc:", richest.acc_no, richest.name, richest.balance)
        print("-------------------------\n")

    def dangerous_fix(self):
        # Feature Envy turned harmful: directly mutating bank internals
        # e.g., reduce credit score of accounts with too many loans
        print("Running dangerous fix: penalize heavy borrowers")
        for a in self.bank.accounts:
            if len(a.loans) > 2:
                # raw damage to credit score
                a.credit_score -= 30
                self.bank.activity_log = getattr(self.bank, "activity_log", [])
                self.bank.activity_log.append(f"Penalized {a.acc_no}")
        print("Dangerous fix complete.")

    def top_customers(self):
        # A tidy small function among messy ones
        sorted_accounts = sorted(self.bank.accounts, key=lambda x: x.balance, reverse=True)
        for a in sorted_accounts[:5]:
            print(f"Top: {a.acc_no} - {a.name} - {a.balance}")

# --------------------------
# Main runnable scenario with realistic messy behavior
# --------------------------
if __name__ == "__main__":
    bm = BankManager()

    # Create many accounts (large param lists used)
    bm.create_account("Aisha Khan", "AC1001", "savings", 25000, 720, "Downtown", "M.Saleem")
    bm.create_account("Bilal Ahmed", "AC1002", "current", 5000, 650, "Uptown", "M.Nasir")
    bm.create_account("Sana Malik", "AC1003", "savings", 120000, 790, "Main", "F.Hassan")
    bm.create_account("Omar Farooq", "AC1004", "current", -20000, 610, "West", "A.Syed")

    # Transactions -- some good, some awkwardly written
    bm.deposit("AC1001", 5000)
    bm.withdraw("AC1002", 2000)
    bm.deposit("AC1003", 10000)
    bm.transfer("AC1003", "AC1004", 3000)

    # Loan flows
    l1 = bm.request_loan("AC1001", 50000, 24)
    l2 = bm.request_loan("AC1004", 100000, 36)  # likely denied because credit low

    if l1:
        bm.pay_loan("AC1001", l1.loan_id, 2000)  # partial payment

    # Monthly processing (Long method)
    bm.monthly_process()

    # Analytics (feature envy; dangerous fix mutates internal credit scores)
    analytics = Analytics(bm)
    analytics.summary()
    # subtle real-world smell: analytics mutates bank data (shouldn't)
    analytics.dangerous_fix()
    analytics.top_customers()

    # Backup and a final tidy save (mixed I/O)
    bm.backup_data()

    # Print some neat summary using small clean helper
    print("\nFinal balances snapshot:")
    snapshot = [{"acc":a.acc_no,"name":a.name,"balance":a.balance} for a in bm.accounts]
    write_json("balances_snapshot.json", snapshot)
    for s in snapshot:
        print(s["acc"], s["name"], s["balance"])
