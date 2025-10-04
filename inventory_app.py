import sqlite3
import pandas as pd
import tkinter as tk
from tkinter import messagebox, filedialog
from ttkbootstrap import Style, ttk
from ttkbootstrap.constants import *

DB_NAME = "inventory.db"

# ---------------- Database Setup ----------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    # Suppliers table
    cur.execute('''CREATE TABLE IF NOT EXISTS suppliers (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        contact TEXT
                    )''')

    # Stock table
    cur.execute('''CREATE TABLE IF NOT EXISTS stock (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        quantity INTEGER NOT NULL,
                        supplier_id INTEGER,
                        threshold INTEGER NOT NULL,
                        FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
                    )''')

    # Purchase Orders table
    cur.execute('''CREATE TABLE IF NOT EXISTS purchase_orders (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        stock_id INTEGER,
                        quantity INTEGER NOT NULL,
                        order_date TEXT,
                        FOREIGN KEY (stock_id) REFERENCES stock(id)
                    )''')

    conn.commit()
    conn.close()

# ---------------- Core Functions ----------------
def add_supplier(name, contact):
    if not name.strip():
        messagebox.showerror("Error", "Supplier name is required")
        return
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("INSERT INTO suppliers (name, contact) VALUES (?, ?)", (name, contact))
    conn.commit()
    conn.close()
    messagebox.showinfo("Success", f"Supplier '{name}' added!")

def add_stock(name, qty, supplier_id, threshold=5):
    try:
        qty = int(qty)
        threshold = int(threshold)
        supplier_id = int(supplier_id)
    except ValueError:
        messagebox.showerror("Error", "Quantity, Supplier ID, and Threshold must be numbers")
        return

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("INSERT INTO stock (name, quantity, supplier_id, threshold) VALUES (?, ?, ?, ?)",
                (name, qty, supplier_id, threshold))
    conn.commit()
    conn.close()
    check_low_stock()
    messagebox.showinfo("Success", f"Stock item '{name}' added!")

def add_order(stock_id, qty, date):
    try:
        stock_id = int(stock_id)
        qty = int(qty)
    except ValueError:
        messagebox.showerror("Error", "Stock ID and Quantity must be numbers")
        return

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("INSERT INTO purchase_orders (stock_id, quantity, order_date) VALUES (?, ?, ?)",
                (stock_id, qty, date))
    cur.execute("UPDATE stock SET quantity = quantity + ? WHERE id = ?", (qty, stock_id))
    conn.commit()
    conn.close()
    check_low_stock()
    messagebox.showinfo("Success", "Purchase order added!")

def fetch_data(query):
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def export_to_excel(df, filename):
    if df.empty:
        messagebox.showwarning("Export Failed", "No data to export!")
        return
    filepath = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                            initialfile=filename,
                                            filetypes=[("Excel files", "*.xlsx")])
    if filepath:
        df.to_excel(filepath, index=False)
        messagebox.showinfo("Export Success", f"Report saved as {filepath}")

def check_low_stock():
    df = fetch_data("SELECT name, quantity, threshold FROM stock")
    low_items = df[df['quantity'] <= df['threshold']]
    if not low_items.empty:
        items = "\n".join([f"{row['name']} (Qty: {row['quantity']})" for _, row in low_items.iterrows()])
        messagebox.showwarning("Low Stock Alert!", f"The following items are low in stock:\n\n{items}")

# ---------------- GUI ----------------
def main():
    # Delete old DB (optional, remove if you want persistent data)
    # import os
    # if os.path.exists(DB_NAME):
    #     os.remove(DB_NAME)

    init_db()
    root = tk.Tk()
    style = Style(theme="cosmo")
    style.master = root

    root.title("📦 Inventory Management System")
    root.geometry("900x600")

    nb = ttk.Notebook(root)
    nb.pack(fill="both", expand=True, padx=10, pady=10)

    # --- Suppliers Tab ---
    supplier_tab = ttk.Frame(nb)
    nb.add(supplier_tab, text="👤 Suppliers")

    ttk.Label(supplier_tab, text="Supplier Name:").grid(row=0, column=0, padx=5, pady=5)
    supplier_name = ttk.Entry(supplier_tab)
    supplier_name.grid(row=0, column=1)

    ttk.Label(supplier_tab, text="Contact:").grid(row=1, column=0, padx=5, pady=5)
    supplier_contact = ttk.Entry(supplier_tab)
    supplier_contact.grid(row=1, column=1)

    btn_supplier = ttk.Button(supplier_tab, text="Add Supplier", bootstyle=SUCCESS,
                              command=lambda: add_supplier(supplier_name.get(), supplier_contact.get()))
    btn_supplier.grid(row=2, column=0, columnspan=2, pady=10)

    # --- Stock Tab ---
    stock_tab = ttk.Frame(nb)
    nb.add(stock_tab, text="📦 Stock")

    ttk.Label(stock_tab, text="Item Name:").grid(row=0, column=0, padx=5, pady=5)
    stock_name = ttk.Entry(stock_tab)
    stock_name.grid(row=0, column=1)

    ttk.Label(stock_tab, text="Quantity:").grid(row=1, column=0, padx=5, pady=5)
    stock_qty = ttk.Entry(stock_tab)
    stock_qty.grid(row=1, column=1)

    ttk.Label(stock_tab, text="Supplier ID:").grid(row=2, column=0, padx=5, pady=5)
    stock_supplier = ttk.Entry(stock_tab)
    stock_supplier.grid(row=2, column=1)

    ttk.Label(stock_tab, text="Threshold:").grid(row=3, column=0, padx=5, pady=5)
    stock_threshold = ttk.Entry(stock_tab)
    stock_threshold.insert(0, "5")
    stock_threshold.grid(row=3, column=1)

    btn_stock = ttk.Button(stock_tab, text="Add Stock", bootstyle=PRIMARY,
                           command=lambda: add_stock(stock_name.get(),
                                                     stock_qty.get(),
                                                     stock_supplier.get(),
                                                     stock_threshold.get()))
    btn_stock.grid(row=4, column=0, columnspan=2, pady=10)

    # --- Purchase Orders Tab ---
    order_tab = ttk.Frame(nb)
    nb.add(order_tab, text="📑 Orders")

    ttk.Label(order_tab, text="Stock ID:").grid(row=0, column=0, padx=5, pady=5)
    order_stock = ttk.Entry(order_tab)
    order_stock.grid(row=0, column=1)

    ttk.Label(order_tab, text="Quantity:").grid(row=1, column=0, padx=5, pady=5)
    order_qty = ttk.Entry(order_tab)
    order_qty.grid(row=1, column=1)

    ttk.Label(order_tab, text="Date:").grid(row=2, column=0, padx=5, pady=5)
    order_date = ttk.Entry(order_tab)
    order_date.insert(0, "2025-10-04")
    order_date.grid(row=2, column=1)

    btn_order = ttk.Button(order_tab, text="Add Order", bootstyle=WARNING,
                           command=lambda: add_order(order_stock.get(), order_qty.get(), order_date.get()))
    btn_order.grid(row=3, column=0, columnspan=2, pady=10)

    # --- Reports Tab ---
    report_tab = ttk.Frame(nb)
    nb.add(report_tab, text="📊 Reports")

    btn_report_sup = ttk.Button(report_tab, text="Export Suppliers Report", bootstyle=INFO,
                                command=lambda: export_to_excel(fetch_data("SELECT * FROM suppliers"), "suppliers_report.xlsx"))
    btn_report_sup.pack(pady=10)

    btn_report_stock = ttk.Button(report_tab, text="Export Stock Report", bootstyle=INFO,
                                  command=lambda: export_to_excel(fetch_data("SELECT * FROM stock"), "stock_report.xlsx"))
    btn_report_stock.pack(pady=10)

    btn_report_orders = ttk.Button(report_tab, text="Export Orders Report", bootstyle=INFO,
                                   command=lambda: export_to_excel(fetch_data("SELECT * FROM purchase_orders"), "orders_report.xlsx"))
    btn_report_orders.pack(pady=10)

    root.mainloop()

if __name__ == "__main__":
    main()
