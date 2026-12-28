import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import expense_tracker as et


class ExpenseTrackerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "expenses.json"
        self.data_patch = patch.object(et, "DATA_FILE", self.data_file)
        self.data_patch.start()

    def tearDown(self) -> None:
        self.data_patch.stop()
        self.temp_dir.cleanup()

    def test_load_expenses_missing_file_returns_empty_list(self) -> None:
        self.assertEqual(et.load_expenses(), [])

    def test_load_expenses_invalid_json_returns_empty_list(self) -> None:
        self.data_file.write_text("{not valid json", encoding="utf-8")
        output = io.StringIO()
        with redirect_stdout(output):
            result = et.load_expenses()
        self.assertEqual(result, [])
        self.assertIn("Warning", output.getvalue())

    def test_load_expenses_non_list_json_returns_empty_list(self) -> None:
        self.data_file.write_text('{"amount": 10}', encoding="utf-8")
        self.assertEqual(et.load_expenses(), [])

    def test_save_and_load_round_trip(self) -> None:
        items = [
            {
                "date": "2026-12-28",
                "description": "Coffee",
                "category": "Food",
                "amount": 4.5,
            }
        ]
        et.save_expenses(items)
        self.assertEqual(et.load_expenses(), items)

    def test_get_amount_retries_until_valid_positive_number(self) -> None:
        output = io.StringIO()
        with patch("builtins.input", side_effect=["abc", "-5", "0", "12.345"]), redirect_stdout(output):
            amount = et.get_amount("Amount ($): ")
        self.assertEqual(amount, 12.35)

    def test_choose_category_retries_until_valid_choice(self) -> None:
        output = io.StringIO()
        with patch("builtins.input", side_effect=["x", "99", "2"]), redirect_stdout(output):
            category = et.choose_category()
        self.assertEqual(category, "Transport")

    def test_add_expense_ignores_empty_description(self) -> None:
        expenses: list[dict] = []
        output = io.StringIO()
        with patch("builtins.input", return_value="   "), redirect_stdout(output):
            et.add_expense(expenses)
        self.assertEqual(expenses, [])
        self.assertFalse(self.data_file.exists())

    def test_add_expense_appends_and_saves(self) -> None:
        expenses: list[dict] = []
        output = io.StringIO()
        with patch("builtins.input", side_effect=["Lunch", "15.25", "1"]), redirect_stdout(output):
            et.add_expense(expenses)
        self.assertEqual(len(expenses), 1)
        self.assertEqual(expenses[0]["description"], "Lunch")
        self.assertEqual(expenses[0]["amount"], 15.25)
        self.assertEqual(expenses[0]["category"], "Food")
        self.assertEqual(et.load_expenses(), expenses)

    def test_delete_expense_removes_selected_item_and_saves(self) -> None:
        expenses = [
            {"date": "2026-12-28", "description": "Coffee", "category": "Food", "amount": 4.5},
            {"date": "2026-12-28", "description": "Bus pass", "category": "Transport", "amount": 25.0},
        ]
        et.save_expenses(expenses)
        output = io.StringIO()
        with patch("builtins.input", return_value="1"), redirect_stdout(output):
            et.delete_expense(expenses)
        self.assertEqual(len(expenses), 1)
        self.assertEqual(expenses[0]["description"], "Bus pass")
        self.assertEqual(et.load_expenses(), expenses)

    def test_delete_expense_cancel_leaves_list_unchanged(self) -> None:
        expenses = [
            {"date": "2026-12-28", "description": "Coffee", "category": "Food", "amount": 4.5},
        ]
        output = io.StringIO()
        with patch("builtins.input", return_value=""), redirect_stdout(output):
            et.delete_expense(expenses)
        self.assertEqual(len(expenses), 1)

    def test_show_summary_groups_and_sorts_descending(self) -> None:
        expenses = [
            {"date": "2026-12-28", "description": "Coffee", "category": "Food", "amount": 5.0},
            {"date": "2026-12-28", "description": "Lunch", "category": "Food", "amount": 15.0},
            {"date": "2026-12-28", "description": "Rent", "category": "Bills", "amount": 80.0},
        ]
        output = io.StringIO()
        with redirect_stdout(output):
            et.show_summary(expenses)
        text = output.getvalue()
        self.assertLess(text.index("Bills"), text.index("Food"))
        self.assertIn("80.0%", text)
        self.assertIn("20.0%", text)
        self.assertIn("100.00", text)


if __name__ == "__main__":
    unittest.main()
