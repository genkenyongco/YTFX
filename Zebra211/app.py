# YTFX Trading Journal z
#
# All application logic lives in this module. Run with: python YTFX.py
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from pathlib import Path


DATABASE_FILE = Path(__file__).with_name('trading_journal.db')

# FIND: create_database() — creates the local trades table.
def create_database():
    # Create the trades table in the local database.
    #
    # This runs automatically when the app starts. It does not erase old trades.
    # Open the database file. SQLite creates it if it does not exist yet.
    connection = sqlite3.connect(DATABASE_FILE)
    try:
        connection.execute('\n            CREATE TABLE IF NOT EXISTS trades (\n                trade_id INTEGER PRIMARY KEY AUTOINCREMENT,\n                trade_date TEXT NOT NULL,\n                instrument TEXT NOT NULL,\n                trading_session TEXT NOT NULL,\n                direction TEXT NOT NULL,\n                entry_price REAL NOT NULL,\n                exit_price REAL NOT NULL,\n                stop_loss REAL NOT NULL,\n                take_profit REAL NOT NULL,\n                lot_size REAL NOT NULL,\n                profit_loss REAL NOT NULL,\n                risk_reward REAL NOT NULL,\n                strategy TEXT,\n                notes TEXT,\n                result TEXT NOT NULL\n            )\n        ')
        connection.commit()
    finally:
        connection.close()

# FIND: add_trade(trade) — saves one new trade.
def add_trade(trade):
    # Save a new trade in the database.
    #
    # `trade` is a tuple of the values collected from the Add Trade form. The new trade ID is returned.
    connection = sqlite3.connect(DATABASE_FILE)
    try:
        cursor = connection.execute('\n            INSERT INTO trades (\n                trade_date, instrument, trading_session, direction,\n                entry_price, exit_price, stop_loss, take_profit, lot_size,\n                profit_loss, risk_reward, strategy, notes, result\n            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)\n        ', trade)
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()

# FIND: get_all_trades() — loads every saved trade.
def get_all_trades():
    # Load all saved trades, with the newest trade shown first.
    connection = sqlite3.connect(DATABASE_FILE)
    try:
        return connection.execute('\n            SELECT * FROM trades ORDER BY trade_date DESC, trade_id DESC\n        ').fetchall()
    finally:
        connection.close()

# FIND: search_trades(search_text) — searches saved trades.
def search_trades(search_text):
    # Find trades that match the text typed by the user.
    #
    # The search checks the ID, date, instrument, session, direction, result, and strategy.
    connection = sqlite3.connect(DATABASE_FILE)
    try:
        pattern = '%' + search_text + '%'
        return connection.execute('\n            SELECT * FROM trades\n            WHERE CAST(trade_id AS TEXT) LIKE ?\n               OR trade_date LIKE ?\n               OR instrument LIKE ?\n               OR trading_session LIKE ?\n               OR direction LIKE ?\n               OR result LIKE ?\n               OR strategy LIKE ?\n            ORDER BY trade_date DESC, trade_id DESC\n        ', (pattern, pattern, pattern, pattern, pattern, pattern, pattern)).fetchall()
    finally:
        connection.close()

# FIND: update_trade(trade_id, trade) — edits a saved trade.
def update_trade(trade_id, trade):
    # Replace the saved details for one trade.
    #
    # The trade ID tells the database which record should be changed.
    connection = sqlite3.connect(DATABASE_FILE)
    try:
        connection.execute('\n            UPDATE trades SET\n                trade_date=?, instrument=?, trading_session=?, direction=?,\n                entry_price=?, exit_price=?, stop_loss=?, take_profit=?,\n                lot_size=?, profit_loss=?, risk_reward=?, strategy=?, notes=?, result=?\n            WHERE trade_id=?\n        ', trade + (trade_id,))
        connection.commit()
    finally:
        connection.close()

# FIND: delete_trade(trade_id) — removes a saved trade.
def delete_trade(trade_id):
    # Delete one trade from the database using its ID.
    #
    # This action cannot be undone from inside the app.
    connection = sqlite3.connect(DATABASE_FILE)
    try:
        connection.execute('DELETE FROM trades WHERE trade_id = ?', (trade_id,))
        connection.commit()
    finally:
        connection.close()

# FIND: get_trade(trade_id) — loads one trade by its ID.
def get_trade(trade_id):
    # Load one saved trade using its unique ID.
    connection = sqlite3.connect(DATABASE_FILE)
    try:
        return connection.execute('SELECT * FROM trades WHERE trade_id = ?', (trade_id,)).fetchone()
    finally:
        connection.close()
'Shared colors and small helpers for the YTFX trading journal.'
BG = '#0b1120'
SIDEBAR = '#0e192b'
PANEL = '#121f33'
PANEL_ALT = '#172740'
BORDER = '#263852'
BLUE = '#2798e8'
CYAN = '#55c9f2'
WHITE = '#edf4fc'
MUTED = '#91a4bb'
GREEN = '#36c98f'
RED = '#f16d7a'
FONT = ('Segoe UI', 9)

# FIND: money(value) — formats a number as money.
def money(value):
    # Turn a number into a readable amount with commas and two decimal places.
    return f'{value:,.2f}'

# FIND: read_trade_form(fields) — checks form entries and prepares a trade.
def read_trade_form(fields):
    # Read the values entered in the trade form and check them.
    #
    # It checks the date and numbers, calculates risk-to-reward, decides whether the trade was a win or loss, then returns the values in database order.
    # Read the date first, then check that it uses the expected year-month-day format.
    trade_date = fields['Date'].get().strip()
    try:
        datetime.strptime(trade_date, '%Y-%m-%d')
    except ValueError:
        raise ValueError('Date must use YYYY-MM-DD format.')
    # Read the instrument name and make it uppercase for consistent records.
    instrument = fields['Instrument'].get().strip().upper()
    if not instrument:
        raise ValueError('Enter an instrument, for example XAUUSD.')
    session = fields['Session'].get()
    direction = fields['Direction'].get()
    try:
        entry = float(fields['Entry Price'].get())
        exit_price = float(fields['Exit Price'].get())
        stop = float(fields['Stop Loss'].get())
        target = float(fields['Take Profit'].get())
        lot = float(fields['Lot Size'].get())
        profit_loss = float(fields['Profit / Loss'].get())
    except ValueError:
        raise ValueError('Prices, lot size and Profit / Loss must be numbers.')
    if min(entry, exit_price, stop, target, lot) <= 0:
        raise ValueError('Prices and lot size must be greater than zero.')
    # Risk is the distance from entry to stop loss; reward is the distance to target.
    # Risk is the distance from entry to stop loss; reward is the distance to target.
    risk = abs(entry - stop)
    reward = abs(target - entry)
    # Avoid dividing by zero if entry and stop loss are the same.
    risk_reward = reward / risk if risk else 0
    # The entered profit/loss decides the trade result label.
    if profit_loss > 0:
        result = 'Win'
    elif profit_loss < 0:
        result = 'Loss'
    else:
        result = 'Breakeven'
    return (trade_date, instrument, session, direction, entry, exit_price, stop, target, lot, profit_loss, risk_reward, fields['Strategy'].get().strip(), fields['Notes'].get('1.0', 'end').strip(), result)

# FIND: make_card(...) — creates one statistic card on the screen.
# FIND: make_card(...) — creates one statistic card on the screen.
def make_card(parent, title, value, color=WHITE, hint=''):
    # Build a small dashboard box with a heading and a large value.
    #
    # `parent` is the screen area where the box will appear.
    card = tk.Frame(parent, bg=PANEL, padx=17, pady=15, highlightthickness=1, highlightbackground=BORDER)
    tk.Label(card, text=title.upper(), bg=PANEL, fg=MUTED, font=('Segoe UI', 8, 'bold')).pack(anchor='w')
    tk.Label(card, text=value, bg=PANEL, fg=color, font=('Segoe UI', 19, 'bold')).pack(anchor='w', pady=(8, 2))
    if hint:
        tk.Label(card, text=hint, bg=PANEL, fg=MUTED, font=('Segoe UI', 8)).pack(anchor='w')
    return card

# FIND: get_statistics() — calculates totals, win rate, and averages.
def get_statistics():
    # Work out the main trading statistics from saved trades.
    #
    # It counts wins and losses, adds profit/loss, calculates averages and win rate, and totals results for each instrument.
    # Start with the saved trade list, then calculate statistics from it.
    trades = get_all_trades()
    total = len(trades)
    # Database row positions: 10 = profit/loss, 11 = risk/reward, 14 = result.
    wins = [trade for trade in trades if trade[14] == 'Win']
    losses = [trade for trade in trades if trade[14] == 'Loss']
    breakeven = [trade for trade in trades if trade[14] == 'Breakeven']
    total_pl = sum((trade[10] for trade in trades))
    average_profit = sum((trade[10] for trade in wins)) / len(wins) if wins else 0
    average_loss = sum((trade[10] for trade in losses)) / len(losses) if losses else 0
    win_rate = len(wins) / total * 100 if total else 0
    instrument_totals = {}
    for trade in trades:
        instrument = trade[2]
        instrument_totals[instrument] = instrument_totals.get(instrument, 0) + trade[10]
    best_instrument = 'N/A'
    worst_instrument = 'N/A'
    if instrument_totals:
        best_instrument = max(instrument_totals, key=instrument_totals.get)
        worst_instrument = min(instrument_totals, key=instrument_totals.get)
    return {'total_trades': total, 'winning_trades': len(wins), 'losing_trades': len(losses), 'breakeven_trades': len(breakeven), 'win_rate': win_rate, 'total_profit_loss': total_pl, 'average_profit': average_profit, 'average_loss': average_loss, 'average_pl': total_pl / total if total else 0, 'average_risk_reward': sum((trade[11] for trade in trades)) / total if total else 0, 'best_instrument': best_instrument, 'worst_instrument': worst_instrument, 'instrument_totals': instrument_totals}
'YTFX screen functions for one part of the application.'

# FIND: UiCore — controls the main window, menu, page layout, and shared styles.
class UiCore:
    # Shared window, navigation, styling, and page helper functions.

    # FIND: __init__() — Starts the main window, prepares the page area, and opens the Dashboard.
    def __init__(self, root):
        # Prepare the main app window and its scrollable page area.
        #
        # This also creates the left navigation menu and opens the Dashboard first.
        # Keep a reference to the main window so the other pages can use it.
        self.root = root
        self.root.title('YTFX | Trading Journal')
        self.root.tk.call('tk', 'scaling', 1.0)
        self.root.geometry('1280x820')
        self.root.minsize(900, 600)
        self.root.configure(bg=BG)
        self.selected_page = 'Dashboard'
        self.setup_style()
        self.sidebar = tk.Frame(root, bg=SIDEBAR, width=245)
        self.sidebar.pack(side='left', fill='y')
        self.sidebar.pack_propagate(False)
        self.page_canvas = tk.Canvas(root, bg=BG, highlightthickness=0)
        self.page_scrollbar = ttk.Scrollbar(root, orient='vertical', command=self.page_canvas.yview)
        self.page_canvas.configure(yscrollcommand=self.page_scrollbar.set)
        self.page_scrollbar.pack(side='right', fill='y')
        self.page_canvas.pack(side='left', fill='both', expand=True)
        self.content = tk.Frame(self.page_canvas, bg=BG)
        self.content_window = self.page_canvas.create_window((0, 0), window=self.content, anchor='nw')
        self.content.bind('<Configure>', self.update_page_scroll)
        self.page_canvas.bind('<Configure>', self.resize_page_content)
        self.page_canvas.bind('<Enter>', self.enable_page_wheel)
        self.page_canvas.bind('<Leave>', self.disable_page_wheel)
        self.build_sidebar()
        self.show_dashboard()

    # FIND: update_page_scroll() — Updates the scroll area after the page content changes size.
    def update_page_scroll(self, event=None):
        # Refresh the scrollable area when the page content changes size.
        self.page_canvas.configure(scrollregion=self.page_canvas.bbox('all'))

    # FIND: resize_page_content() — Makes the page content match the window width.
    def resize_page_content(self, event):
        # Stretch the page content to fit the current window width.
        self.page_canvas.itemconfigure(self.content_window, width=event.width)

    # FIND: enable_page_wheel() — Turns on mouse-wheel scrolling while the pointer is over the page.
    def enable_page_wheel(self, event=None):
        # Allow mouse-wheel scrolling while the pointer is over the page.
        self.page_canvas.bind_all('<MouseWheel>', self.scroll_page)
        self.page_canvas.bind_all('<Button-4>', self.scroll_page_linux)
        self.page_canvas.bind_all('<Button-5>', self.scroll_page_linux)

    # FIND: disable_page_wheel() — Turns off page scrolling when the pointer leaves the page.
    def disable_page_wheel(self, event=None):
        # Stop mouse-wheel scrolling when the pointer leaves the page.
        self.page_canvas.unbind_all('<MouseWheel>')
        self.page_canvas.unbind_all('<Button-4>')
        self.page_canvas.unbind_all('<Button-5>')

    # FIND: scroll_page() — Moves the page up or down using the mouse wheel on Windows.
    def scroll_page(self, event):
        # Move the page up or down when the mouse wheel is used.
        self.page_canvas.yview_scroll(int(-event.delta / 120), 'units')

    # FIND: scroll_page_linux() — Moves the page up or down using the mouse wheel on Linux.
    def scroll_page_linux(self, event):
        # Handle mouse-wheel scrolling on Linux computers.
        direction = -1 if event.num == 4 else 1
        self.page_canvas.yview_scroll(direction, 'units')

    # FIND: setup_style() — Sets the colors, fonts, and appearance used by tables and dropdowns.
    def setup_style(self):
        # Set the shared colors, fonts, and appearance of tables and dropdowns.
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Treeview', background=PANEL, foreground=WHITE, fieldbackground=PANEL, rowheight=34, borderwidth=0, font=('Segoe UI', 9))
        style.configure('Treeview.Heading', background=PANEL_ALT, foreground=CYAN, relief='flat', padding=(10, 11), font=('Segoe UI', 9, 'bold'))
        style.map('Treeview', background=[('selected', '#174b70')], foreground=[('selected', WHITE)])
        style.configure('TCombobox', fieldbackground=PANEL_ALT, background=PANEL_ALT, foreground=WHITE, arrowcolor=CYAN, padding=7)
        style.map('TCombobox', fieldbackground=[('readonly', PANEL_ALT)], foreground=[('readonly', WHITE)])
        style.configure('Vertical.TScrollbar', background=PANEL_ALT, troughcolor=BG, bordercolor=BG, arrowcolor=MUTED)

    # FIND: build_sidebar() — Creates the left menu and connects each button to its page.
    def build_sidebar(self):
        # Create the left-side menu with buttons for each app page.
        brand = tk.Frame(self.sidebar, bg=SIDEBAR)
        brand.pack(fill='x', padx=20, pady=(22, 25))
        tk.Label(brand, text='N', bg=BLUE, fg=WHITE, font=('Segoe UI', 14, 'bold'), width=2, height=1).pack(anchor='w')
        tk.Label(brand, text='YTFX', bg=SIDEBAR, fg=WHITE, font=('Segoe UI', 16, 'bold')).pack(anchor='w', pady=(8, 0))
        tk.Label(brand, text='TRADING JOURNAL', bg=SIDEBAR, fg=MUTED, font=('Segoe UI', 7, 'bold')).pack(anchor='w', pady=(2, 0))
        tk.Label(self.sidebar, text='WORKSPACE', bg=SIDEBAR, fg='#60758f', font=('Segoe UI', 8, 'bold')).pack(anchor='w', padx=20, pady=(0, 9))
        self.nav_buttons = {}
        nav_items = [('▦', 'Dashboard', self.show_dashboard), ('＋', 'Add Trade', self.show_add_trade), ('▤', 'Trade History', self.show_history), ('◈', 'Analytics', self.show_analytics), ('⚙', 'Settings', self.show_settings)]
        for symbol, label, command in nav_items:
            button = tk.Button(self.sidebar, text=f'  {symbol}     {label}', command=command, bg=SIDEBAR, fg=MUTED, activebackground=PANEL_ALT, activeforeground=WHITE, relief='flat', anchor='w', font=('Segoe UI', 10), padx=14, pady=10, cursor='hand2', bd=0, wraplength=195, justify='left')
            button.pack(fill='x', padx=10, pady=2)
            self.nav_buttons[label] = button
        footer = tk.Frame(self.sidebar, bg=SIDEBAR)
        footer.pack(side='bottom', fill='x', padx=18, pady=18)
        tk.Frame(footer, bg=BORDER, height=1).pack(fill='x', pady=(0, 13))
        tk.Label(footer, text='●  LOCAL DATABASE', bg=SIDEBAR, fg=GREEN, font=('Segoe UI', 8, 'bold')).pack(anchor='w')
        tk.Label(footer, text='Your records stay on this device', bg=SIDEBAR, fg=MUTED, font=('Segoe UI', 7), wraplength=205, justify='left').pack(anchor='w', pady=(5, 0))

    # FIND: set_active_page() — Highlights the menu button for the page currently open.
    def set_active_page(self, page):
        # Highlight the menu button for the page the user is viewing.
        self.selected_page = page
        for name, button in self.nav_buttons.items():
            if name == page:
                button.configure(bg='#173452', fg=CYAN, activebackground='#173452')
            else:
                button.configure(bg=SIDEBAR, fg=MUTED, activebackground=PANEL_ALT)

    # FIND: clear_content() — Removes the old page widgets before another page is shown.
    def clear_content(self):
        # Remove the current page widgets so another page can be displayed.
        for widget in self.content.winfo_children():
            widget.destroy()

    # FIND: page_header() — Creates the heading and status label at the top of a page.
    def page_header(self, title, subtitle):
        # Add a page title, a short explanation, and the status label at the top.
        header = tk.Frame(self.content, bg=BG)
        header.pack(fill='x', padx=26, pady=(23, 17))
        title_area = tk.Frame(header, bg=BG)
        title_area.pack(side='left', fill='x', expand=True)
        tk.Label(title_area, text=title, bg=BG, fg=WHITE, font=('Segoe UI', 23, 'bold')).pack(anchor='w')
        tk.Label(title_area, text=subtitle, bg=BG, fg=MUTED, font=('Segoe UI', 9)).pack(anchor='w', pady=(5, 0))
        status = tk.Frame(header, bg=PANEL, padx=12, pady=8, highlightthickness=1, highlightbackground=BORDER)
        status.pack(side='right', anchor='n')
        tk.Label(status, text='●', bg=PANEL, fg=GREEN, font=('Segoe UI', 9)).pack(side='left')
        tk.Label(status, text='  SYSTEM READY', bg=PANEL, fg=MUTED, font=('Segoe UI', 8, 'bold')).pack(side='left')
'YTFX screen functions for one part of the application.'

# FIND: UiDashboard — builds the Dashboard and its trade table.
class UiDashboard:
    # Functions that build the Dashboard screen.

    # FIND: show_dashboard() — Builds the Dashboard, including summary cards and recent trades.
    def show_dashboard(self):
        # Build the Dashboard page.
        #
        # It shows account-wide trade statistics and a short list of recent trades.
        # Clear the previous page before drawing the Dashboard.
        self.clear_content()
        self.set_active_page('Dashboard')
        self.page_header('Overview', 'A clear view of your trading performance.')
        stats = get_statistics()
        cards = [('Total P/L', money(stats['total_profit_loss']), GREEN if stats['total_profit_loss'] >= 0 else RED, 'Net realized result'), ('Win Rate', f"{stats['win_rate']:.1f}%", CYAN, 'Wins ÷ total trades'), ('Total Trades', str(stats['total_trades']), WHITE, 'All recorded trades'), ('Average P/L', money(stats['average_pl']), GREEN if stats['average_pl'] >= 0 else RED, 'Per recorded trade'), ('Risk / Reward', f"{stats['average_risk_reward']:.2f}R", CYAN, 'Average planned R:R'), ('Winning Trades', str(stats['winning_trades']), GREEN, 'Profitable trades')]
        cards_frame = tk.Frame(self.content, bg=BG)
        cards_frame.pack(fill='x', padx=22)
        for index, (title, value, color, hint) in enumerate(cards):
            card = make_card(cards_frame, title, value, color, hint)
            card.grid(row=index // 3, column=index % 3, sticky='nsew', padx=6, pady=6)
            cards_frame.grid_columnconfigure(index % 3, weight=1)
        section = tk.Frame(self.content, bg=BG)
        section.pack(fill='both', expand=True, padx=26, pady=(18, 22))
        section_head = tk.Frame(section, bg=BG)
        section_head.pack(fill='x', pady=(0, 11))
        tk.Label(section_head, text='Recent activity', bg=BG, fg=WHITE, font=('Segoe UI', 13, 'bold')).pack(side='left')
        tk.Button(section_head, text='VIEW ALL  →', command=self.show_history, bg=BG, fg=CYAN, activebackground=BG, activeforeground=WHITE, relief='flat', font=('Segoe UI', 8, 'bold'), cursor='hand2').pack(side='right')
        table_panel = tk.Frame(section, bg=PANEL, padx=10, pady=10, highlightthickness=1, highlightbackground=BORDER)
        table_panel.pack(fill='both', expand=True)
        self.create_trade_table(table_panel, get_all_trades()[:8])

    # FIND: create_trade_table() — Displays trade records in a reusable table.
    def create_trade_table(self, parent, trades):
        # Show trade records in a table.
        #
        # The table is reused on the Dashboard and Trade History pages.
        columns = ('ID', 'Date', 'Instrument', 'Direction', 'Entry', 'Exit', 'Quantity', 'P/L', 'Strategy', 'Result')
        frame = tk.Frame(parent, bg=PANEL)
        frame.pack(fill='both', expand=True)
        tree = ttk.Treeview(frame, columns=columns, show='headings', selectmode='browse')
        width_shares = (0.05, 0.1, 0.11, 0.09, 0.1, 0.1, 0.08, 0.11, 0.15, 0.11)
        for column, share in zip(columns, width_shares):
            tree.heading(column, text=column)
            tree.column(column, width=max(48, int(950 * share)), minwidth=42, anchor='center', stretch=True)

        # FIND: resize_columns(event) — adjusts table columns when resized.
        def resize_columns(event):
            # Adjust table column widths when the table area changes size.
            available = max(event.width - 4, 500)
            for column, share in zip(columns, width_shares):
                tree.column(column, width=max(42, int(available * share)))
        tree.bind('<Configure>', resize_columns)
        tree.tag_configure('win', foreground=GREEN)
        tree.tag_configure('loss', foreground=RED)
        scrollbar = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        for trade in trades:
            values = (trade[0], trade[1], trade[2], trade[4], f'{trade[5]:.5f}'.rstrip('0').rstrip('.'), f'{trade[6]:.5f}'.rstrip('0').rstrip('.'), trade[9], money(trade[10]), trade[12] or '—', trade[14])
            tag = 'win' if trade[14] == 'Win' else 'loss' if trade[14] == 'Loss' else ''
            tree.insert('', 'end', values=values, tags=(tag,))
        return tree
'YTFX screen functions for one part of the application.'

# FIND: UiTrades — builds Add Trade, Edit Trade, and Trade History pages.
class UiTrades:
    # Functions for adding, editing, and viewing trades.

    # FIND: show_add_trade() — Shows the form used to add a new trade or edit an existing one.
    def show_add_trade(self, trade_id=None):
        # Display the form for adding a trade or editing an existing trade.
        #
        # If a trade ID is supplied, the form loads that trade first.
        self.clear_content()
        self.set_active_page('Add Trade')
        editing = trade_id is not None
        self.page_header('Edit Trade' if editing else 'New Trade', 'Update an existing record.' if editing else 'Add a completed trade to your journal.')
        form = tk.Frame(self.content, bg=PANEL, padx=24, pady=20, highlightthickness=1, highlightbackground=BORDER)
        form.pack(fill='both', expand=True, padx=26, pady=(0, 22))
        # This dictionary holds each form input so it can be checked and saved.
        fields = {}
        entries = [('Date', 'date'), ('Instrument', 'text'), ('Session', 'choice'), ('Direction', 'choice'), ('Entry Price', 'number'), ('Exit Price', 'number'), ('Stop Loss', 'number'), ('Take Profit', 'number'), ('Lot Size', 'number'), ('Profit / Loss', 'number'), ('Strategy', 'text')]
        choices = {'Session': ['Asian', 'London', 'New York'], 'Direction': ['Buy', 'Sell']}
        existing = get_trade(trade_id) if editing else None
        defaults = {}
        if existing:
            defaults = {'Date': existing[1], 'Instrument': existing[2], 'Session': existing[3], 'Direction': existing[4], 'Entry Price': existing[5], 'Exit Price': existing[6], 'Stop Loss': existing[7], 'Take Profit': existing[8], 'Lot Size': existing[9], 'Profit / Loss': existing[10], 'Strategy': existing[12]}
        else:
            defaults = {'Date': datetime.now().strftime('%Y-%m-%d'), 'Session': 'New York', 'Direction': 'Buy'}
        for index, (label, kind) in enumerate(entries):
            row, column = divmod(index, 2)
            cell = tk.Frame(form, bg=PANEL)
            cell.grid(row=row, column=column, sticky='ew', padx=(0, 22), pady=8)
            tk.Label(cell, text=label, bg=PANEL, fg=MUTED, font=('Segoe UI', 9, 'bold')).pack(anchor='w', pady=(0, 6))
            if kind == 'choice':
                widget = ttk.Combobox(cell, values=choices[label], state='readonly')
                widget.set(defaults.get(label, choices[label][0]))
            else:
                widget = tk.Entry(cell, bg=PANEL_ALT, fg=WHITE, insertbackground=WHITE, relief='flat', font=FONT, bd=0)
                widget.insert(0, str(defaults.get(label, '')))
            widget.pack(fill='x', ipady=8)
            fields[label] = widget
        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=1)
        notes_cell = tk.Frame(form, bg=PANEL)
        notes_cell.grid(row=6, column=0, columnspan=2, sticky='ew', pady=8)
        tk.Label(notes_cell, text='Trade Notes', bg=PANEL, fg=MUTED, font=('Segoe UI', 9, 'bold')).pack(anchor='w', pady=(0, 6))
        notes = tk.Text(notes_cell, height=4, bg=PANEL_ALT, fg=WHITE, insertbackground=WHITE, relief='flat', font=FONT, padx=9, pady=8, bd=0)
        notes.pack(fill='x')
        if existing and existing[13]:
            notes.insert('1.0', existing[13])
        fields['Notes'] = notes
        help_text = 'P/L is the realized amount from your broker statement. Positive = Win, negative = Loss, zero = Breakeven.'
        tk.Label(form, text=help_text, bg=PANEL, fg=MUTED, font=('Segoe UI', 8)).grid(row=7, column=0, columnspan=2, sticky='w', pady=(9, 0))

        # FIND: save() — validates and saves the Add/Edit Trade form.
        def save():
            # Check the form and save the trade.
            #
            # This function adds a new record or updates the record being edited.
            try:
                trade = read_trade_form(fields)
                if editing:
                    update_trade(trade_id, trade)
                    messagebox.showinfo('Saved', 'Trade updated successfully.')
                else:
                    add_trade(trade)
                    messagebox.showinfo('Saved', 'Trade added successfully.')
                self.show_dashboard()
            except (ValueError, sqlite3.Error) as error:
                messagebox.showerror('Unable to save', str(error))
        actions = tk.Frame(form, bg=PANEL)
        actions.grid(row=8, column=0, columnspan=2, sticky='w', pady=(18, 0))
        tk.Button(actions, text='SAVE TRADE', command=save, bg=BLUE, fg=WHITE, activebackground=CYAN, activeforeground=BG, relief='flat', padx=23, pady=11, font=('Segoe UI', 9, 'bold'), cursor='hand2').pack(side='left')
        tk.Button(actions, text='CANCEL', command=self.show_dashboard, bg=PANEL_ALT, fg=MUTED, activebackground=BORDER, activeforeground=WHITE, relief='flat', padx=23, pady=11, cursor='hand2').pack(side='left', padx=10)

    # FIND: show_history() — Builds the Trade History page with search, edit, and delete tools.
    def show_history(self):
        # Build the Trade History page with search, edit, delete, and add buttons.
        self.clear_content()
        self.set_active_page('Trade History')
        self.page_header('Trade History', 'Search, review and manage your saved trades.')
        toolbar = tk.Frame(self.content, bg=BG)
        toolbar.pack(fill='x', padx=26, pady=(0, 12))
        search_box = tk.Frame(toolbar, bg=PANEL, padx=10, pady=3, highlightthickness=1, highlightbackground=BORDER)
        search_box.pack(side='left', fill='x', expand=True)
        tk.Label(search_box, text='⌕', bg=PANEL, fg=CYAN, font=('Segoe UI', 15)).pack(side='left', padx=(2, 7))
        search = tk.Entry(search_box, bg=PANEL, fg=WHITE, insertbackground=WHITE, relief='flat', font=FONT)
        search.pack(side='left', fill='x', expand=True, ipady=7)
        search.insert(0, 'Search trades...')
        search.bind('<FocusIn>', lambda event: search.delete(0, 'end') if search.get() == 'Search trades...' else None)
        table_panel = tk.Frame(self.content, bg=PANEL, padx=10, pady=10, highlightthickness=1, highlightbackground=BORDER)
        table_panel.pack(fill='both', expand=True, padx=26)
        tree = self.create_trade_table(table_panel, get_all_trades())

        # FIND: load_rows(rows) — refreshes the history table with given trades.
        def load_rows(rows):
            # Clear the trade table and fill it with the rows provided.
            for item in tree.get_children():
                tree.delete(item)
            for trade in rows:
                tree.insert('', 'end', values=(trade[0], trade[1], trade[2], trade[4], trade[5], trade[6], trade[9], money(trade[10]), trade[12] or '—', trade[14]), tags=('win' if trade[14] == 'Win' else 'loss' if trade[14] == 'Loss' else '',))

        # FIND: do_search(event) — runs the trade-history search box.
        def do_search(event=None):
            # Read the search box and refresh the table with matching trades.
            term = search.get().strip()
            if term == 'Search trades...':
                term = ''
            load_rows(search_trades(term))
        search.bind('<KeyRelease>', do_search)
        buttons = tk.Frame(self.content, bg=BG)
        buttons.pack(fill='x', padx=26, pady=13)

        # FIND: selected_id() — gets the ID of the row selected by the user.
        def selected_id():
            # Find which trade is selected in the table.
            #
            # If nothing is selected, show a message and return None.
            selection = tree.selection()
            if not selection:
                messagebox.showwarning('Select Trade', 'Please select a trade first.')
                return None
            return int(tree.item(selection[0], 'values')[0])

        # FIND: edit_selected() — opens the selected trade for editing.
        def edit_selected():
            # Open the selected trade in the form so its details can be changed.
            trade_id = selected_id()
            if trade_id is not None:
                self.show_add_trade(trade_id)

        # FIND: delete_selected() — confirms and deletes the selected trade.
        def delete_selected():
            # Ask before deleting the selected trade, then refresh the table.
            trade_id = selected_id()
            if trade_id is not None and messagebox.askyesno('Confirm Delete', f'Delete trade #{trade_id}? This cannot be undone.'):
                delete_trade(trade_id)
                load_rows(search_trades('' if search.get() == 'Search trades...' else search.get().strip()))
                messagebox.showinfo('Deleted', 'Trade deleted successfully.')
        tk.Button(buttons, text='EDIT SELECTED', command=edit_selected, bg=BLUE, fg=WHITE, activebackground=CYAN, relief='flat', padx=18, pady=10, font=('Segoe UI', 8, 'bold'), cursor='hand2').pack(side='left')
        tk.Button(buttons, text='DELETE SELECTED', command=delete_selected, bg='#713344', fg=WHITE, activebackground=RED, relief='flat', padx=18, pady=10, font=('Segoe UI', 8, 'bold'), cursor='hand2').pack(side='left', padx=9)
        tk.Button(buttons, text='+  ADD NEW TRADE', command=self.show_add_trade, bg=PANEL_ALT, fg=CYAN, activebackground=BORDER, relief='flat', padx=18, pady=10, font=('Segoe UI', 8, 'bold'), cursor='hand2').pack(side='right')
'YTFX screen functions for one part of the application.'

# FIND: UiAnalytics — builds analytics summaries and charts.
class UiAnalytics:
    # Functions that calculate and display trading charts.

    # FIND: show_analytics() — Builds the Analytics page and places its charts on screen.
    def show_analytics(self):
        # Build the Analytics page and draw charts from the saved trades.
        self.clear_content()
        self.set_active_page('Analytics')
        self.page_header('Analytics', 'Explore performance using your recorded trades.')
        stats = get_statistics()
        summary = tk.Frame(self.content, bg=BG)
        summary.pack(fill='x', padx=26, pady=(0, 12))
        values = [('TOTAL P/L', money(stats['total_profit_loss'])), ('WIN RATE', f"{stats['win_rate']:.1f}%"), ('TRADES', str(stats['total_trades'])), ('AVG. R:R', f"{stats['average_risk_reward']:.2f}R")]
        for index, (label, value) in enumerate(values):
            color = GREEN if label == 'TOTAL P/L' and stats['total_profit_loss'] >= 0 else RED if label == 'TOTAL P/L' else CYAN
            card = make_card(summary, label, value, color)
            card.grid(row=0, column=index, sticky='nsew', padx=5)
            summary.grid_columnconfigure(index, weight=1)
        charts = tk.Frame(self.content, bg=BG)
        charts.pack(fill='both', expand=True, padx=22, pady=(0, 18))
        charts.grid_columnconfigure(0, weight=1)
        charts.grid_columnconfigure(1, weight=1)
        charts.grid_rowconfigure(0, weight=1)
        charts.grid_rowconfigure(1, weight=1)
        canvases = []
        for title, row, column in [('PROFIT / LOSS OVER TIME', 0, 0), ('PERFORMANCE BY INSTRUMENT', 0, 1), ('WIN / LOSS DISTRIBUTION', 1, 0)]:
            panel = tk.Frame(charts, bg=PANEL, padx=16, pady=14, highlightthickness=1, highlightbackground=BORDER)
            if title == 'WIN / LOSS DISTRIBUTION':
                panel.grid(row=row, column=column, columnspan=2, sticky='nsew', padx=5, pady=5)
            else:
                panel.grid(row=row, column=column, sticky='nsew', padx=5, pady=5)
            tk.Label(panel, text=title, bg=PANEL, fg=CYAN, font=('Segoe UI', 9, 'bold')).pack(anchor='w', pady=(0, 8))
            canvas = tk.Canvas(panel, bg=PANEL, height=190, highlightthickness=0)
            canvas.pack(fill='both', expand=True)
            canvases.append(canvas)
        # Load trades once, then use the same data for all three charts.
        trades = get_all_trades()
        self.draw_timeline(canvases[0], trades)
        self.draw_chart(canvases[1], stats['instrument_totals'])
        self.draw_distribution(canvases[2], stats)
        canvases[0].bind('<Configure>', lambda event: self.draw_timeline(canvases[0], trades))
        canvases[1].bind('<Configure>', lambda event: self.draw_chart(canvases[1], stats['instrument_totals']))
        canvases[2].bind('<Configure>', lambda event: self.draw_distribution(canvases[2], stats))

    # FIND: draw_timeline() — Draws the running profit/loss total across trade dates.
    def draw_timeline(self, canvas, trades):
        # Draw the running profit/loss total over time.
        #
        # Each day is added to the previous total to show how results build up.
        canvas.delete('all')
        if not trades:
            canvas.create_text(12, 25, text='No recorded trades yet.', fill=MUTED, anchor='w', font=FONT)
            return
        daily = {}
        for trade in trades:
            daily[trade[1]] = daily.get(trade[1], 0) + trade[10]
        running = []
        total = 0
        for day, value in sorted(daily.items()):
            total += value
            running.append(total)
        width = max(canvas.winfo_width(), 280)
        height = max(canvas.winfo_height(), 150)
        low, high = (min([0] + running), max([0] + running))
        span = high - low or 1
        coords = []
        for index, value in enumerate(running):
            x = 15 + index * (width - 30) / max(len(running) - 1, 1)
            y = height - 18 - (value - low) / span * (height - 36)
            coords.extend((x, y))
        if len(coords) >= 4:
            canvas.create_line(*coords, fill=CYAN, width=2, smooth=True)
        else:
            x, y = coords
            canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill=CYAN, outline='')
        canvas.create_text(15, 8, text=f'Latest: {money(running[-1])}', fill=WHITE, anchor='nw', font=('Segoe UI', 8))

    # FIND: draw_distribution() — Draws the number of winning, losing, and breakeven trades.
    def draw_distribution(self, canvas, stats):
        # Draw a simple comparison of winning, losing, and breakeven trades.
        canvas.delete('all')
        groups = [('Wins', stats['winning_trades'], GREEN), ('Losses', stats['losing_trades'], RED), ('Breakeven', stats['breakeven_trades'], CYAN)]
        total = max(stats['total_trades'], 1)
        width = max(canvas.winfo_width(), 280)
        x = 12
        for label, count, color in groups:
            bar_width = (width - 24) * count / total
            canvas.create_rectangle(x, 35, x + bar_width, 58, fill=color, outline='')
            x += bar_width
        for index, (label, count, color) in enumerate(groups):
            y = 88 + index * 25
            canvas.create_oval(12, y, 21, y + 9, fill=color, outline='')
            canvas.create_text(29, y + 4, text=f'{label}: {count}', fill=WHITE, anchor='w', font=FONT)

    # FIND: draw_chart() — Draws a comparison of profit/loss for each instrument.
    def draw_chart(self, canvas, totals):
        # Draw a bar for each instrument to compare its total profit or loss.
        canvas.delete('all')
        if not totals:
            canvas.create_text(18, 35, text='No trades yet. Add a trade to see your instrument performance.', fill=MUTED, anchor='w', font=FONT)
            return
        width = max(canvas.winfo_width(), 300)
        maximum = max(max((abs(value) for value in totals.values())), 1)
        row_height = 34
        label_width = min(115, max(75, width * 0.25))
        bar_start = label_width + 12
        available_bar_width = max(35, width - bar_start - 95)
        for index, (instrument, value) in enumerate(sorted(totals.items())):
            y = 16 + index * row_height
            canvas.create_text(8, y + 10, text=instrument[:16], fill=WHITE, anchor='w', font=('Segoe UI', 9, 'bold'))
            bar_width = max(3, abs(value) / maximum * available_bar_width)
            color = GREEN if value >= 0 else RED
            canvas.create_rectangle(bar_start, y, bar_start + bar_width, y + 19, fill=color, outline='')
            value_x = min(bar_start + bar_width + 7, width - 75)
            canvas.create_text(value_x, y + 10, text=money(value), fill=WHITE, anchor='w', font=('Segoe UI', 8))
'YTFX screen functions for one part of the application.'

# FIND: UiSettings — displays app and database information.
class UiSettings:
    # Functions that display application and database information.

    # FIND: show_settings() — Shows application details and the location of the saved database.
    def show_settings(self):
        # Show app information and where the local database file is stored.
        self.clear_content()
        self.set_active_page('Settings')
        self.page_header('Settings', 'Application preferences and data information.')
        panel = tk.Frame(self.content, bg=PANEL, padx=24, pady=22, highlightthickness=1, highlightbackground=BORDER)
        panel.pack(fill='x', padx=26)
        tk.Label(panel, text='APPLICATION', bg=PANEL, fg=CYAN, font=('Segoe UI', 9, 'bold')).pack(anchor='w')
        tk.Label(panel, text='YTFX Trading Journal', bg=PANEL, fg=WHITE, font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=(12, 4))
        tk.Label(panel, text='Built with Python, Tkinter and SQLite. Trade records are stored locally.', bg=PANEL, fg=MUTED, font=FONT, wraplength=650, justify='left').pack(anchor='w')
        tk.Label(panel, text='DATABASE LOCATION', bg=PANEL, fg=CYAN, font=('Segoe UI', 9, 'bold')).pack(anchor='w', pady=(25, 8))
        tk.Label(panel, text=str(DATABASE_FILE), bg=PANEL, fg=WHITE, font=FONT).pack(anchor='w')
        tk.Label(panel, text='No sample trades are inserted automatically. All metrics use saved records.', bg=PANEL, fg=MUTED, font=FONT, wraplength=650, justify='left').pack(anchor='w', pady=(10, 0))

# FIND: YTFXApp — combines all page features into one app.
class YTFXApp(UiCore, UiDashboard, UiTrades, UiAnalytics, UiSettings):
    # Combines all screens into one application.
    pass

# FIND: main() — prepares the database and starts the app.
def main():
    # Start the application.
    #
    # First prepare the database, then open the window and keep it running.
    # Make sure the database table exists before showing the app window.
    create_database()
    # Create the main desktop window and connect the app screens to it.
    root = tk.Tk()
    YTFXApp(root)
    root.mainloop()
if __name__ == '__main__':
    main()
