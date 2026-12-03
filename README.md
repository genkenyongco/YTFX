# YTFX Trading Journal — Easy Guide for Beginners

This is a desktop app for recording trades and reviewing trading performance. The project has **3 source files**:

- `YTFX.py` — the starter file. Run this to open the program.
- `app.py` — the main code: database, forms, dashboard, trade history, charts, and settings.
- `README.md` — this guide.

The app also creates `trading_journal.db` when it runs. **That is your data file, not a source-code file.** It contains your saved trades. Keep a backup and do not delete it unless you want to remove your records.

## How to find anything in the code

1. Open `app.py` in a code editor (for example, VS Code, IDLE, or Notepad++).
2. Press **Ctrl+F** (Find). On a Mac, use **Command+F**.
3. Search for the exact function name from the list below, such as `save()` or `get_statistics()`.
4. You will find a `# FIND:` comment directly above the function. Read the short explanation, then the indented notes inside the function.

You do not need to understand every Python symbol before you can find a feature. Search by the name in this map.

## Function and feature map

### 1. Saving and managing trade records (database)

Search these names in `app.py`:

| Search for | What it does |
|---|---|
| `create_database()` | Creates the trades table the first time the app runs. It does not erase existing trades. |
| `add_trade(trade)` | Saves a new trade. |
| `get_all_trades()` | Loads all saved trades, newest first. |
| `search_trades(search_text)` | Finds trades that match the search text. |
| `update_trade(trade_id, trade)` | Saves changes to an existing trade. |
| `delete_trade(trade_id)` | Deletes a trade using its ID. |
| `get_trade(trade_id)` | Loads one trade using its ID. |

### 2. Form checks and calculations

| Search for | What it does |
|---|---|
| `money(value)` | Displays a number with commas and two decimal places. |
| `read_trade_form(fields)` | Reads the Add/Edit form, checks the entries, calculates risk-to-reward, and prepares the trade for saving. |
| `make_card(...)` | Creates a small statistic card on the Dashboard or Analytics page. |
| `get_statistics()` | Calculates trade count, wins, losses, win rate, total P/L, averages, and instrument totals. |

### 3. Main window, menu, and shared layout

Search for `class UiCore` to find this group. Its functions are:

- `__init__()` — starts the main window and prepares the pages.
- `setup_style()` — sets colors, fonts, tables, and dropdown appearance.
- `build_sidebar()` — creates the left-side navigation menu.
- `set_active_page()` — highlights the selected menu item.
- `clear_content()` — clears the old page before showing another one.
- `page_header()` — creates the heading at the top of a page.
- `update_page_scroll()`, `resize_page_content()`, `enable_page_wheel()`, `disable_page_wheel()`, `scroll_page()`, and `scroll_page_linux()` — control page scrolling and resizing.

### 4. Dashboard

Search for `class UiDashboard`:

- `show_dashboard()` — displays the summary cards and recent trades.
- `create_trade_table()` — builds the table used to display trade records.
- `resize_columns()` — adjusts the table columns when the window is resized. This helper is inside `create_trade_table()`.

### 5. Add Trade, Edit Trade, and Trade History

Search for `class UiTrades`:

- `show_add_trade()` — opens the form for a new trade or an existing trade.
- `save()` — checks the form and saves a new or edited trade. This helper is inside `show_add_trade()`.
- `show_history()` — displays the full trade list and its action buttons.
- `load_rows()` — puts search results into the history table. This helper is inside `show_history()`.
- `do_search()` — runs the history search box. This helper is inside `show_history()`.
- `selected_id()` — reads the ID of the selected table row. This helper is inside `show_history()`.
- `edit_selected()` — opens the selected trade for editing. This helper is inside `show_history()`.
- `delete_selected()` — asks for confirmation and deletes the selected trade. This helper is inside `show_history()`.

### 6. Analytics and charts

Search for `class UiAnalytics`:

- `show_analytics()` — displays the analytics summary and creates the chart areas.
- `draw_timeline()` — draws the running profit/loss over time.
- `draw_chart()` — compares profit/loss by instrument.
- `draw_distribution()` — compares wins, losses, and breakeven trades.

### 7. Settings and starting the program

- Search for `class UiSettings` and `show_settings()` to find the Settings page.
- Search for `class YTFXApp` to find where the screen groups are combined into one app.
- Search for `main()` to find the startup steps. It prepares the database and opens the window.
- `YTFX.py` imports and runs `main()` from `app.py`.

## What the comment labels mean

- `# FIND:` — a searchable signpost. Use Ctrl+F to jump straight to that feature.
- `# ...` — an explanation for the code below it.
- Text between triple quotes (`""" ... """`) — a function's longer explanation, also called a docstring.

Comments explain the code; Python ignores them when running the app. The code's instructions are kept separate from the explanations.

## A few beginner words

- **Function** — a named group of instructions that does one job.
- **Class** — a group that keeps related functions together, such as all Dashboard functions.
- **Database** — a file that stores information, including your trade records.
- **Trade ID** — a unique number for each trade. It helps the app find, edit, or delete the correct record.
- **P/L** — profit or loss: how much money the trade made or lost.
- **Risk-to-reward (R:R)** — the possible reward compared with the amount risked.
- **`if`** — tells Python to do something only when a condition is true.
- **`return`** — sends a result back to the code that called the function.
- **`self`** — means the current app or screen object.

## How to run the app

1. Extract the ZIP file.
2. Keep `YTFX.py`, `app.py`, and `README.md` together in the same folder.
3. Install Python 3 if it is not already installed.
4. Open a terminal or command prompt in that folder.
5. Run `python YTFX.py`.

The app uses Python's Tkinter and SQLite libraries. On some Linux computers, Tkinter may need to be installed separately.

**Important:** Keep a backup of `trading_journal.db`. It contains your actual trade records.


# ============================================================================
# BEGINNER NAVIGATION GUIDE
# Use Ctrl+F (Find) in your editor and search for the exact names below.
# The "FIND:" labels before functions make every section easy to locate.
# 1. DATABASE: create_database, add_trade, get_all_trades, search_trades,
#    update_trade, delete_trade, get_trade
# 2. FORM AND CALCULATIONS: money, read_trade_form, make_card, get_statistics
# 3. MAIN WINDOW AND MENU: class UiCore
# 4. DASHBOARD: class UiDashboard
# 5. ADD / EDIT / HISTORY: class UiTrades
# 6. CHARTS AND PERFORMANCE: class UiAnalytics
# 7. SETTINGS: class UiSettings
# 8. APP STARTUP: class YTFXApp, main
# ============================================================================