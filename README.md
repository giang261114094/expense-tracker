# Expense Tracker CLI

A beginner-friendly, zero-dependency Python command-line app for tracking personal expenses with persistent JSON storage.

## Features

- **Add expenses** with description, validated positive amount, category, and today's date
- **List expenses** in a formatted terminal table
- **Delete expenses** by row number
- **View summary** grouped by category with percentages, sorted highest first
- **Automatic persistence** using a local `expenses.json` file (Python standard library only)

## Requirements

- Python 3.9+ (uses built-in `list[dict]` / `dict[str, float]` type hints)

## Usage

```bash
python expense_tracker.py
```

Follow the interactive menu prompts:

```text
=== Expense Tracker ===
1. Add expense
2. List expenses
3. Delete expense
4. Show summary
5. Quit
```

## Ideas to Extend

- Filter expenses by month or category
- Add a monthly budget limit with a warning when exceeded
- Export records to CSV using Python's built-in `csv` module
