import unittest
from bank_portal_smelly import BankManager, Analytics

class TestBankPortalSmelly(unittest.TestCase):

    def setUp(self):
        """Set up a fresh bank instance before every test."""
        self.bank = BankManager()
        # Create a few accounts for testing
        self.bank.create_account("Ali", "AC1", "savings", 10000, 700, "Main", "Mr. A")
        self.bank.create_account("Bilal", "AC2", "current", 20000, 750, "Main", "Mr. B")

    def test_create_account_adds_to_list(self):
        """Account creation should add one entry to bank accounts list."""
        count = len(self.bank.accounts)
        self.bank.create_account("Sara", "AC3", "savings", 15000, 710, "North", "Mr. C")
        self.assertEqual(len(self.bank.accounts), count + 1)

    def test_deposit_increases_balance(self):
        """Deposit should increase the account balance."""
        acc = self.bank.find_account("AC1")
        start_balance = acc.balance
        self.bank.deposit("AC1", 5000)
        self.assertGreater(acc.balance, start_balance)

    def test_withdraw_decreases_balance(self):
        """Withdraw should reduce the account balance."""
        acc = self.bank.find_account("AC2")
        start_balance = acc.balance
        self.bank.withdraw("AC2", 3000)
        self.assertLess(acc.balance, start_balance)

    def test_transfer_between_accounts(self):
        """Transfer should move funds from one account to another."""
        sender = self.bank.find_account("AC1")
        receiver = self.bank.find_account("AC2")
        start_sender = sender.balance
        start_receiver = receiver.balance
        self.bank.transfer("AC1", "AC2", 2000)
        self.assertLess(sender.balance, start_sender)
        self.assertGreater(receiver.balance, start_receiver)

    def test_loan_request_approved_for_good_credit(self):
        """Loan should be approved when credit score is above threshold."""
        loan = self.bank.request_loan("AC1", 10000, 12)
        self.assertIsNotNone(loan)
        self.assertTrue(loan.approved)

    def test_loan_payment_reduces_balance(self):
        """Loan payment should decrease account balance."""
        loan = self.bank.request_loan("AC1", 10000, 12)
        acc = self.bank.find_account("AC1")
        start_balance = acc.balance
        self.bank.pay_loan("AC1", loan.loan_id, 500)
        self.assertLess(acc.balance, start_balance)

    def test_monthly_process_updates_balance(self):
        """Monthly process should modify balances (interest, fees, etc.)."""
        acc = self.bank.find_account("AC1")
        start_balance = acc.balance
        self.bank.monthly_process()
        # Depending on balance and type, it may go up or down, but should change
        self.assertNotEqual(acc.balance, start_balance)

    def test_analytics_summary_runs(self):
        """Analytics summary should execute without error."""
        analytics = Analytics(self.bank)
        try:
            analytics.summary()
        except Exception as e:
            self.fail(f"Analytics summary raised an exception: {e}")

if __name__ == '__main__':
    unittest.main()
