import json
from datetime import date
from pathlib import Path

DATA_FILE = Path("expenses.json")
CATEGORIES = ["Food", "Transport", "Bills", "Shopping", "Other"]


def load_expenses() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    try:
        content = DATA_FILE.read_text(encoding="utf-8")
        data = json.loads(content)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        print("Warning: Could not read saved data. Starting fresh.")
        return []


def save_expenses(expenses: list[dict]) -> None:
    DATA_FILE.write_text(json.dumps(expenses, indent=2), encoding="utf-8")


def get_amount(prompt: str) -> float:
    while True:
        raw = input(prompt).strip()
        try:
            amount = float(raw)
            if amount <= 0:
                print("Amount must be greater than 0.")
                continue
            return round(amount, 2)
        except ValueError:
            print("Please enter a valid number (e.g., 12.50).")


def choose_category() -> str:
    print("Categories:")
    for index, category in enumerate(CATEGORIES, start=1):
        print(f"  {index}. {category}")
    while True:
        raw = input("Choose a category number: ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(CATEGORIES):
            return CATEGORIES[int(raw) - 1]
        print(f"Enter a number between 1 and {len(CATEGORIES)}.")


def add_expense(expenses: list[dict]) -> None:
    description = input("Description: ").strip()
    if not description:
        print("Description cannot be empty.")
        return
    amount = get_amount("Amount ($): ")
    category = choose_category()
    expense = {
        "date": date.today().isoformat(),
        "description": description,
        "category": category,
        "amount": amount,
    }
    expenses.append(expense)
    save_expenses(expenses)
    print(f"Added: {description} - ${amount:.2f} [{category}]")


def list_expenses(expenses: list[dict]) -> None:
    if not expenses:
        print("No expenses recorded yet.")
        return
    print(f"\n{'#':<4} {'Date':<12} {'Category':<12} {'Amount':>10}  Description")
    print("-" * 60)
    for index, item in enumerate(expenses, start=1):
        print(
            f"{index:<4} {item['date']:<12} {item['category']:<12} "
            f"${item['amount']:>9.2f}  {item['description']}"
        )


def delete_expense(expenses: list[dict]) -> None:
    list_expenses(expenses)
    if not expenses:
        return
    raw = input("\nEnter expense # to delete (or Enter to cancel): ").strip()
    if not raw:
        return
    if raw.isdigit() and 1 <= int(raw) <= len(expenses):
        removed = expenses.pop(int(raw) - 1)
        save_expenses(expenses)
        print(f"Deleted: {removed['description']} (${removed['amount']:.2f})")
    else:
        print("Invalid expense number.")


def show_summary(expenses: list[dict]) -> None:
    if not expenses:
        print("No expenses to summarize.")
        return
    totals: dict[str, float] = {}
    for item in expenses:
        cat = item["category"]
        totals[cat] = totals.get(cat, 0.0) + item["amount"]
    grand_total = sum(totals.values())
    print("\nSpending by Category:")
    print("-" * 32)
    for cat, amount in sorted(totals.items(), key=lambda pair: pair[1], reverse=True):
        percent = (amount / grand_total) * 100
        print(f"{cat:<12} ${amount:>8.2f} ({percent:5.1f}%)")
    print("-" * 32)
    print(f"{'Total':<12} ${grand_total:>8.2f}")


def main() -> None:
    expenses = load_expenses()
    actions = {
        "1": add_expense,
        "2": list_expenses,
        "3": delete_expense,
        "4": show_summary,
    }
    while True:
        print("\n=== Expense Tracker ===")
        print("1. Add expense")
        print("2. List expenses")
        print("3. Delete expense")
        print("4. Show summary")
        print("5. Quit")
        choice = input("Select an option: ").strip()
        if choice == "5":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action:
            action(expenses)
        else:
            print("Invalid choice. Please enter 1-5.")


if __name__ == "__main__":
    main()
