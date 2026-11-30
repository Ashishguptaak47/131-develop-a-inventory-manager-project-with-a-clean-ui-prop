import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from inventory.db import Database

class InventoryApp(tk.Tk):
    def __init__(self, db_name: str = "inventory.db"):
        super().__init__()
        self.db = Database(db_name)
        self.title("Enterprise Inventory Manager")
        self.geometry("1000x650")
        self.minsize(850, 500)

        self._setup_styles()
        self._create_widgets()
        self.refresh_all()

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook.Tab", padding=[12, 6], font=("Helvetica", 10, "bold"))
        style.configure("Header.TLabel", font=("Helvetica", 16, "bold"))
        style.configure("Stat.TLabel", font=("Helvetica", 11, "bold"))
        style.configure("Treeview.Heading", font=("Helvetica", 10, "bold"))
        style.configure("Treeview", rowheight=26)

    def _create_widgets(self):
        # Header Summary Panel
        header_frame = ttk.Frame(self, padding=10)
        header_frame.pack(fill=tk.X)

        ttk.Label(header_frame, text="📦 Inventory Manager", style="Header.TLabel").pack(side=tk.LEFT)
        
        self.lbl_stats = ttk.Label(header_frame, text="Total Items: 0 | Low Stock: 0", style="Stat.TLabel", foreground="#333333")
        self.lbl_stats.pack(side=tk.RIGHT)

        # Notebook Tabs
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Tab 1: Main Inventory
        self.tab_inventory = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_inventory, text="Inventory Stock")
        self._build_inventory_tab()

        # Tab 2: Low Stock Alerts
        self.tab_alerts = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_alerts, text="Low Stock Alerts")
        self._build_alerts_tab()

        # Tab 3: Transactions Log
        self.tab_logs = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_logs, text="Audit Log")
        self._build_logs_tab()

    def _build_inventory_tab(self):
        # Toolbar
        toolbar = ttk.Frame(self.tab_inventory, padding=5)
        toolbar.pack(fill=tk.X)

        ttk.Button(toolbar, text="+ Add Item", command=self.on_add_item).pack(side=tk.LEFT, padx=3)
        ttk.Button(toolbar, text="Edit Item", command=self.on_edit_item).pack(side=tk.LEFT, padx=3)
        ttk.Button(toolbar, text="Delete Item", command=self.on_delete_item).pack(side=tk.LEFT, padx=3)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=8)
        ttk.Button(toolbar, text="📥 Stock In", command=lambda: self.on_adjust_stock("IN")).pack(side=tk.LEFT, padx=3)
        ttk.Button(toolbar, text="📤 Stock Out", command=lambda: self.on_adjust_stock("OUT")).pack(side=tk.LEFT, padx=3)

        # Search bar
        ttk.Label(toolbar, text="Search:").pack(side=tk.LEFT, padx=(15, 2))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.filter_inventory())
        ttk.Entry(toolbar, textvariable=self.search_var, width=20).pack(side=tk.LEFT, padx=2)

        # Treeview
        cols = ("ID", "SKU", "Name", "Category", "Quantity", "Min Threshold", "Price ($)", "Location")
        self.tree = ttk.Treeview(self.tab_inventory, columns=cols, show="headings", selectmode="browse")
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor=tk.CENTER if col in ("ID", "Quantity", "Min Threshold") else tk.W, width=110)
        self.tree.column("Name", width=180)

        vsb = ttk.Scrollbar(self.tab_inventory, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def _build_alerts_tab(self):
        cols = ("SKU", "Name", "Category", "Current Stock", "Min Threshold", "Status")
        self.tree_alerts = ttk.Treeview(self.tab_alerts, columns=cols, show="headings")
        for col in cols:
            self.tree_alerts.heading(col, text=col)
            self.tree_alerts.column(col, anchor=tk.CENTER if "Stock" in col or "Threshold" in col else tk.W, width=140)
        
        self.tree_alerts.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def _build_logs_tab(self):
        cols = ("ID", "Timestamp", "SKU", "Item Name", "Type", "Change", "Note")
        self.tree_logs = ttk.Treeview(self.tab_logs, columns=cols, show="headings")
        for col in cols:
            self.tree_logs.heading(col, text=col)
            self.tree_logs.column(col, anchor=tk.CENTER if col in ("ID", "Type", "Change") else tk.W, width=120)
        self.tree_logs.column("Item Name", width=160)
        self.tree_logs.column("Note", width=200)

        self.tree_logs.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def refresh_all(self):
        self.refresh_inventory()
        self.refresh_alerts()
        self.refresh_logs()

    def refresh_inventory(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        items = self.db.get_all_items()
        low_count = 0
        for item in items:
            if item["quantity"] <= item["min_threshold"]:
                low_count += 1
            self.tree.insert("", tk.END, values=(
                item["id"], item["sku"], item["name"], item["category"],
                item["quantity"], item["min_threshold"], f"{item['price']:.2f}", item["location"]
            ))
        self.lbl_stats.config(text=f"Total Items: {len(items)} | ⚠️ Low Stock Alerts: {low_count}")

    def filter_inventory(self):
        query = self.search_var.get().strip().lower()
        for row in self.tree.get_children():
            self.tree.delete(row)
        items = self.db.get_all_items()
        for item in items:
            if query in item["name"].lower() or query in item["sku"].lower() or query in item["category"].lower():
                self.tree.insert("", tk.END, values=(
                    item["id"], item["sku"], item["name"], item["category"],
                    item["quantity"], item["min_threshold"], f"{item['price']:.2f}", item["location"]
                ))

    def refresh_alerts(self):
        for row in self.tree_alerts.get_children():
            self.tree_alerts.delete(row)
        low_items = self.db.get_low_stock_items()
        for item in low_items:
            status = "CRITICAL: Out of Stock" if item["quantity"] == 0 else "WARNING: Low Stock"
            self.tree_alerts.insert("", tk.END, values=(
                item["sku"], item["name"], item["category"],
                item["quantity"], item["min_threshold"], status
            ))

    def refresh_logs(self):
        for row in self.tree_logs.get_children():
            self.tree_logs.delete(row)
        logs = self.db.get_transactions()
        for log in logs:
            self.tree_logs.insert("", tk.END, values=(
                log["id"], log["timestamp"], log["sku"], log["item_name"],
                log["type"], log["change_amount"], log["note"] or ""
            ))

    def _get_selected_item_id(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Error", "Please select an item from the list.")
            return None
        values = self.tree.item(selected[0], "values")
        return int(values[0])

    def on_add_item(self):
        ItemDialog(self, title="Add Item", callback=self.refresh_all)

    def on_edit_item(self):
        item_id = self._get_selected_item_id()
        if item_id:
            item = self.db.get_item_by_id(item_id)
            if item:
                ItemDialog(self, title="Edit Item", item=item, callback=self.refresh_all)

    def on_delete_item(self):
        item_id = self._get_selected_item_id()
        if item_id:
            if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this item?"):
                self.db.delete_item(item_id)
                self.refresh_all()

    def on_adjust_stock(self, trans_type: str):
        item_id = self._get_selected_item_id()
        if not item_id:
            return
        item = self.db.get_item_by_id(item_id)
        if not item:
            return

        prompt = f"Enter quantity to {'add to' if trans_type == 'IN' else 'remove from'} {item['name']}:"
        qty_str = simpledialog.askstring("Stock Adjustment", prompt, parent=self)
        if not qty_str:
            return

        try:
            qty = int(qty_str)
            if qty <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror("Input Error", "Quantity must be a positive integer.")
            return

        note = simpledialog.askstring("Note", "Optional note / reason:", parent=self) or ""
        amount = qty if trans_type == "IN" else -qty

        try:
            self.db.adjust_stock(item_id, amount, trans_type, note)
            self.refresh_all()
            messagebox.showinfo("Success", f"Stock adjusted successfully!")
        except ValueError as ex:
            messagebox.showerror("Error", str(ex))


class ItemDialog(tk.Toplevel):
    def __init__(self, parent: InventoryApp, title: str, item: dict = None, callback=None):
        super().__init__(parent)
        self.parent = parent
        self.item = item
        self.callback = callback
        self.title(title)
        self.geometry("360x380")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self._create_form()
        if self.item:
            self._populate_form()

    def _create_form(self):
        fields = ["SKU", "Name", "Category", "Quantity", "Min Threshold", "Price", "Location"]
        self.entries = {}

        frame = ttk.Frame(self, padding=15)
        frame.pack(fill=tk.BOTH, expand=True)

        for idx, field in enumerate(fields):
            ttk.Label(frame, text=f"{field}:").grid(row=idx, column=0, sticky=tk.W, pady=4)
            entry = ttk.Entry(frame, width=25)
            entry.grid(row=idx, column=1, sticky=tk.E, pady=4)
            self.entries[field] = entry

        # Default Values
        self.entries["Min Threshold"].insert(0, "5")
        self.entries["Quantity"].insert(0, "0")
        self.entries["Price"].insert(0, "0.0")
        self.entries["Location"].insert(0, "Main Store")

        btn_frame = ttk.Frame(frame, padding=(0, 10))
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=10)

        ttk.Button(btn_frame, text="Save", command=self.save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.LEFT, padx=5)

    def _populate_form(self):
        self.entries["SKU"].insert(0, self.item["sku"])
        self.entries["Name"].insert(0, self.item["name"])
        self.entries["Category"].insert(0, self.item["category"])
        self.entries["Quantity"].delete(0, tk.END)
        self.entries["Quantity"].insert(0, str(self.item["quantity"]))
        self.entries["Quantity"].config(state="disabled")  # Quantity modified via Stock In/Out
        self.entries["Min Threshold"].delete(0, tk.END)
        self.entries["Min Threshold"].insert(0, str(self.item["min_threshold"]))
        self.entries["Price"].delete(0, tk.END)
        self.entries["Price"].insert(0, str(self.item["price"]))
        self.entries["Location"].delete(0, tk.END)
        self.entries["Location"].insert(0, self.item["location"])

    def save(self):
        try:
            sku = self.entries["SKU"].get().strip()
            name = self.entries["Name"].get().strip()
            category = self.entries["Category"].get().strip()
            quantity = int(self.entries["Quantity"].get().strip())
            min_threshold = int(self.entries["Min Threshold"].get().strip())
            price = float(self.entries["Price"].get().strip())
            location = self.entries["Location"].get().strip()

            if not sku or not name or not category:
                raise ValueError("SKU, Name, and Category cannot be empty.")

            if self.item:
                self.parent.db.update_item(self.item["id"], sku, name, category, min_threshold, price, location)
            else:
                self.parent.db.add_item(sku, name, category, quantity, min_threshold, price, location)

            if self.callback:
                self.callback()
            self.destroy()
        except ValueError as ex:
            messagebox.showerror("Validation Error", str(ex) or "Please check numeric inputs.", parent=self)
