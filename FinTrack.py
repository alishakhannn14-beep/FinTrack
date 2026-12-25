"""
FinTrack — Personal Budget & Expense Tracker
CMPSC 131 Final Project — Starter Code
Fill in the TODOs. Do not import the csv module — parse lines yourself
with string methods, per the spec.
"""

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
"Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

class Transaction:
    """Represents a single financial transaction."""
    def __init__(self, date: str, description: str, category: str, amount: float):
        self.date = date # "MM/DD/YYYY"
        self.description = description
        self.category = category
        self.amount = amount
    def to_line(self) -> str:
        """Return this transaction formatted back into a data-file line."""
        return f"{self.date},{self.description},{self.category},{self.amount:.2f}"
    def __str__(self) -> str:
        transaction_type = categorize_amount(self.amount)
        return f"{self.date:<12} {self.description:<20} {self.category:<12} {self.amount:>8.2f} {transaction_type}"

class BudgetTracker:
    """Holds all transactions and budget limits, and performs analysis."""
    def __init__(self):
        self.transactions = [] # list of Transaction objects
        self.budget_limits = {} # category (str) -> monthly limit (float)
    # ---------- Loading data ----------
    def load_from_file(self, filename: str) -> None:
        """Parse a comma-separated transaction file into Transaction objects."""
        with open(filename, "r") as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue

                date, description, category, amount = line.split(",")
                transaction = Transaction(date, description, category, float(amount))
                self.transactions.append(transaction)
    def add_transaction(self, date: str, description: str, category: str, amount:
    float) -> None:
        """Create and store a new Transaction."""
        transaction = Transaction(date, description, category, amount)
        self.transactions.append(transaction)
    # ---------- Category summary (dictionaries) ----------
    def category_totals(self) -> dict:
        """Return a dict of category -> total amount spent (negative = expense)."""
        total = {}
        for transaction in self.transactions:
            if transaction.category in total:
                total[transaction.category] = total[transaction.category] + transaction.amount
            else:
                total[transaction.category] = transaction.amount
        return total
    def monthly_category_totals(self) -> dict:
        totals = {}
        for transaction in self.transactions:
            parts = transaction.date.split("/")
            month = int(parts[0])
            year = int(parts[2])
            # a key that makes sure each different dates from different categories aren't combined
            key = (transaction.category, month, year)
            if key in totals:
                totals[key] = totals[key] + transaction.amount
            else:
                totals[key] = transaction.amount
        return totals
    def set_budget_limit(self, category: str, limit: float) -> None:
        """Set/update the monthly budget limit for a category."""
        self.budget_limits[category] = limit
    def print_category_summary(self, file=None) -> None:
        """Print each category's total and flag categories over budget."""
        totals = self.category_totals()
        monthly_totals = self.monthly_category_totals()

        print("Category Totals:", file=file)

        for category, total in totals.items():
            print(f"{category:<12} {total:>8.2f}", file=file)
        print("\nMonthly Budget Summary:", file=file)

        for key, total in monthly_totals.items():
            category, month, year = key

            if category in self.budget_limits:
                limit = self.budget_limits[category]
                # the spending is the negative of the total because expenses are negative amounts being taken
                # out of the budget/account
                spending = -total

                if spending <= 0:
                    spending = 0
                # this prevents an error by dividing by zero when the limit is 0, it displays N/A
                if limit > 0:
                    percentage = (spending / limit) * 100
                    percentage_text = f"{percentage:.2f}%"
                else:
                    percentage_text = "N/A"
                if is_over_budget(spending, limit):
                    warning = "OVER BUDGET"
                else:
                    warning = ""
                print(f"{category:<12} {month:02d}/{year} {spending:.2f} / {limit:.2f} ({percentage_text}) {warning}", file=file)
    # ---------- Monthly matrix (2D lists) ----------
    def build_monthly_matrix(self) -> tuple:
        """
        Build a 2D list: rows = sorted unique categories, columns = months 1-12.
        Returns (categories_list, matrix) where matrix[i][j] is the total
        for categories_list[i] in month j+1.
        """
        categories = []
        for transaction in self.transactions:
            if transaction.category not in categories:
                categories.append(transaction.category)
        categories.sort()
        matrix = []
        for category in categories:
            # each category has a row of 12 months, with a value of 0 for each month initially
            row = [0.0] * 12
            matrix.append(row)
        for transaction in self.transactions:
            # 1 is subtracted because of python's indexing at 0
            month = int(transaction.date.split("/")[0]) - 1
            category_index = categories.index(transaction.category)
            matrix[category_index][month] = matrix[category_index][month] +  transaction.amount
        return (categories, matrix)
    def print_monthly_matrix(self, file=None) -> None:
        """Print the monthly matrix as an aligned table with month headers."""
        categories, matrix = self.build_monthly_matrix()
        header = "Category".ljust(12)
        for month in MONTHS:
            header = header + month.rjust(8) + " "
        print(header, file=file)
        for i in range(len(categories)):
            row = categories[i].ljust(12)
            for j in range(12):
                row = row + f"{matrix[i][j]:>8.2f}" + " "
            print(row, file=file)
        
    # ---------- Two-pointer refund matching ----------
    def find_refund_matches(self) -> list:
        """
        Sort a COPY of self.transactions by amount, then use the two-pointer
        technique (one pointer at each end of the sorted list) to find pairs
        whose amounts sum to approximately 0 (a purchase and its refund).
        Do NOT use a nested loop / brute-force all-pairs search here.
        Return a list of (Transaction, Transaction) tuples.
        """
        def get_amount(transaction):
            return transaction.amount
        sorted_transactions = sorted(self.transactions, key=get_amount)
        matches = []
        left = 0
        right = len(sorted_transactions) - 1
        while left < right:
            if sorted_transactions[left].amount >= 0 or sorted_transactions[right].amount <= 0:
                break
            total = sorted_transactions[left].amount + sorted_transactions[right].amount
            if abs(total) < 0.01:  # Allow for small floating-point errors
                matches.append((sorted_transactions[left], sorted_transactions[right]))
                left = left + 1
                right = right - 1
            # the left pointer increases the sum whilst the right pointer decreases the sum
            # so if the sum is either negative or positive, the pointer adjusts it
            elif total < 0:
                left = left + 1
            else:
                right = right - 1
        return matches
    # ---------- Recursive binary search by date ----------
    def find_transactions_by_date(self, target_date: str) -> list:
        """
        Sort a COPY of self.transactions by date, then use a recursive
        binary search to locate transactions on target_date.
        Return a list of matching Transaction objects (there may be more
        than one on the same date).
        """
        def date_key(date):
            parts = date.split("/")
            month = int(parts[0])
            day = int(parts[1])
            year = int(parts[2])
            # putting the year first sorts by year first, then month, then day
            return (year, month, day)

        sorted_transactions = sorted(self.transactions, key=lambda t: date_key(t.date))
        target_key = date_key(target_date)

        def binary_search(low, high):
            # when low is greater than high, there are no more transactions to check, so it returns an empty list
            # condition that stops the recursion
            if low > high:
                return []

            mid = (low + high) // 2
            mid_date = date_key(sorted_transactions[mid].date)
            # if the mid_date is equal to the target_key, it will search both sides of the mid index for any other transaction with the same date
            if mid_date == target_key:
                left_matches = binary_search(low, mid - 1)
                right_matches = binary_search(mid + 1, high)
                return left_matches + [sorted_transactions[mid]] + right_matches

            elif mid_date < target_key:
                return binary_search(mid + 1, high)

            else:
                return binary_search(low, mid - 1)
        return binary_search(0, len(sorted_transactions) - 1)
    # ---------- Export / save / load ----------
    def export_report(self, filename: str) -> None:
        """Write the category summary and monthly matrix to a text file."""
        with open(filename, "w") as file:
            file.write("===== FinTrack Report =====\n\n")
            
            file.write("Category Summary\n")
            self.print_category_summary(file)

            file.write("\nMonthly Spending Matrix\n")
            self.print_monthly_matrix(file)
    def save_session(self, filename: str) -> None:
        """Write all transactions and budget limits to a save file."""
        with open(filename, "w") as file:
            file.write("[TRANSACTIONS]\n")
            for transaction in self.transactions:
                file.write(transaction.to_line() + "\n")
            file.write("[BUDGET_LIMITS]\n")
            for category, limit in self.budget_limits.items():
                file.write(f"{category},{limit}\n")

    def load_session(self, filename: str) -> None:
        """Load transactions and budget limits from a save file."""
        transactions = []
        budget_limits = {}
        section = None
        with open(filename, "r") as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue
                if line == "[TRANSACTIONS]":
                    section = "transactions"
                    continue
                elif line == "[BUDGET_LIMITS]":
                    section = "budget_limits"
                    continue

                if section == "transactions":
                    date, description, category, amount = line.split(",")
                    transaction = Transaction(date, description, category, float(amount))
                    transactions.append(transaction)
                elif section == "budget_limits":
                    category, limit = line.split(",")
                    budget_limits[category] = float(limit)
        # when loading a saved session, the current transactions and budget limits are replaced with the saved ones
        self.transactions = transactions
        self.budget_limits = budget_limits
def categorize_amount(amount: float) -> str:
    """Return 'expense' for negative amounts, 'income' for positive amounts."""
    if amount < 0:
        return "expense"
    elif amount > 0:
        return "income/refund"
    else:
        return "neutral"
def is_over_budget(spending: float, limit: float) -> bool:
    return spending > limit
def get_valid_date(prompt: str) -> str:
    """Repeatedly prompt until the user enters a valid date."""
    while True:
        date = input(prompt).strip()
        parts = date.split("/")
        if len(parts) != 3:
            print("Invalid date. Use MM/DD/YYYY.")
            continue
        if len(parts[0]) != 2 or len(parts[1]) != 2 or len(parts[2]) != 4:
            print("Invalid date. Use MM/DD/YYYY.")
            continue
        if not parts[0].isdigit():
            print("Invalid month. Use MM/DD/YYYY.")
            continue
        if not parts[1].isdigit():
            print("Invalid day. Use MM/DD/YYYY.")
            continue
        if not parts[2].isdigit():
            print("Invalid year. Use MM/DD/YYYY.")
            continue
        month = int(parts[0])
        day = int(parts[1])
        year = int(parts[2])
        if month < 1 or month > 12:
            print("Invalid month. Use MM/DD/YYYY.")
            continue
        if year < 1:
            print("Invalid year. Use MM/DD/YYYY.")
            continue
        days_in_month = [31, 28, 31, 30, 31, 30,
                         31, 31, 30, 31, 30, 31]
        if year % 400 == 0 or (year % 4 == 0 and year % 100 != 0):
            days_in_month[1] = 29
        if day < 1 or day > days_in_month[month - 1]:
            print("Invalid day. Use MM/DD/YYYY.")
            continue
        return date
def get_valid_amount(prompt: str) -> float:
    """Repeatedly prompt until the user enters a valid float (indefinite loop)."""
    while True:
        user_input = input(prompt).strip()
        try:
            amount = float(user_input)
            return amount
        except ValueError:
            print("Invalid input. Please enter a valid number.")
def main() -> None:
    tracker = BudgetTracker()
    while True:
        print("\n===== FinTrack Menu =====")
        print("1. Load transactions from file")
        print("2. View all transactions")
        print("3. Add a new transaction")
        print("4. Category summary")
        print("5. Monthly spending matrix")
        print("6. Set a budget limit")
        print("7. Find refund/purchase matches")
        print("8. Search for a transaction by date")
        print("9. Export report to file")
        print("10. Save session")
        print("11. Load session")
        print("12. Quit")
        choice = input("Choose an option: ").strip()
            
            
        if choice == "12":
            print("Goodbye!")
            break
        elif choice == "1":
            tracker.load_from_file("transactions.txt")
            print(f"{len(tracker.transactions)} transactions in the tracker.")
        elif choice == "2":
            for transaction in tracker.transactions:
                print(transaction)
        elif choice == "3":
            date = get_valid_date("Enter date (MM/DD/YYYY): ")
            description = input("Enter description: ").strip()
            category = input("Enter category: ").strip()
            amount = get_valid_amount("Enter amount (negative for expense): ")
            tracker.add_transaction(date, description, category, amount)
            print("Transaction added.")
        elif choice == "6":
            category = input("Enter category: ").strip()
            limit = get_valid_amount("Enter monthly budget limit: ")
            while limit < 0:
                print("Budget limit cannot be negative.")
                limit = get_valid_amount("Enter monthly budget limit: ")
            tracker.set_budget_limit(category, limit)
            print(f"Budget limit for '{category}' set to {limit:.2f}.")
        elif choice == "4":
            tracker.print_category_summary()
        elif choice == "5":
            tracker.print_monthly_matrix()
        elif choice == "7":
            matches = tracker.find_refund_matches()
            if matches:
                print("Refund/Purchase Matches:")
                for purchase, refund in matches:
                    print(f"Purchase: {purchase}")
                    print(f"Refund:   {refund}")
                    print("-" * 40)
            else:
                print("No refund/purchase matches found.")
        elif choice == "8":
            date = get_valid_date("Enter date to search (MM/DD/YYYY): ")
            matches = tracker.find_transactions_by_date(date)
            if matches:
                print(f"Transactions on {date}:")
                for transaction in matches:
                    print(transaction)
            else:
                print("No transactions found for that date.")
        elif choice == "9":
            filename = input("Enter filename to export report: ").strip()
            tracker.export_report(filename)
            print(f"Report exported to {filename}.")
        elif choice == "10":
            filename = input("Enter filename to save session: ").strip()
            tracker.save_session(filename)
            print(f"Session saved to {filename}.")
        elif choice == "11":
            filename = input("Enter filename to load session: ").strip()
            tracker.load_session(filename)
            print(f"Session loaded from {filename}.")
        else:
            print("Invalid option. Please try again.")
if __name__ == "__main__":
    main()