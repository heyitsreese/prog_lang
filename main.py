import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import os

FILE = "orders.csv"
PRODUCTS_FILE = "products.csv"

DEFAULT_SERVICES = {
    "Business Cards": 30,
    "Flyers": 50,
    "Posters": 20,
    "Brochures": 70,
    "Banners": 150,
    "Booklets": 130
}

# ---------- FILE ----------
def init_file():
    if not os.path.exists(FILE):
        df = pd.DataFrame(columns=[
            "ID","Name","Email","Phone",
            "Item","Quantity","Price","Status"
        ])
        df.to_csv(FILE, index=False)

def load_services():
    """Load products from products.csv, or create it with defaults if missing."""
    if not os.path.exists(PRODUCTS_FILE):
        df = pd.DataFrame(list(DEFAULT_SERVICES.items()), columns=["Product", "Price"])
        df.to_csv(PRODUCTS_FILE, index=False)
        return dict(DEFAULT_SERVICES)
    df = pd.read_csv(PRODUCTS_FILE)
    return dict(zip(df["Product"], df["Price"].astype(int)))

def save_services():
    """Save current services dict to products.csv."""
    df = pd.DataFrame(list(services.items()), columns=["Product", "Price"])
    df.to_csv(PRODUCTS_FILE, index=False)

def get_next_id():
    df = pd.read_csv(FILE)
    return 1 if df.empty else df["ID"].max() + 1

# ---------- UI ----------
WIDTH, HEIGHT = 1500, 850
root = tk.Tk()
root.title("Print Shop System")

x = (root.winfo_screenwidth() // 2) - (WIDTH // 2)
y = (root.winfo_screenheight() // 2) - (HEIGHT // 2)
root.geometry(f"{WIDTH}x{HEIGHT}+{x}+{y}")
root.configure(bg="#eef2f7")

# Variables
selected_service = tk.StringVar(value="Business Cards")
quantity_var = tk.StringVar()
name_var = tk.StringVar()
email_var = tk.StringVar()
phone_var = tk.StringVar()
search_var = tk.StringVar()

init_file()
services = load_services()


def calculate_total():
    try:
        qty = int(quantity_var.get())
        total_label.config(text=f"₱{qty * services[selected_service.get()]:.2f}")
    except:
        total_label.config(text="₱0.00")

def clear_fields():
    name_var.set("")
    email_var.set("")
    phone_var.set("")
    quantity_var.set("")
    calculate_total()

def load_tables():
    for t in [tree_active, tree_completed]:
        for row in t.get_children():
            t.delete(row)

    df = pd.read_csv(FILE)

    if search_var.get():
        df = df[df["Name"].str.contains(search_var.get(), case=False)]

    for _, row in df.iterrows():
        if row["Status"] == "Completed":
            tree_completed.insert("", "end", values=list(row))
        else:
            tree_active.insert("", "end", values=list(row))

def add_order():
    try:
        qty = int(quantity_var.get())

        new = pd.DataFrame([{
            "ID": get_next_id(),
            "Name": name_var.get(),
            "Email": email_var.get(),
            "Phone": phone_var.get(),
            "Item": selected_service.get(),
            "Quantity": qty,
            "Price": qty * services[selected_service.get()],
            "Status": "Pending"
        }])

        new.to_csv(FILE, mode='a', header=False, index=False)
        load_tables()
        clear_fields()

    except:
        messagebox.showerror("Error", "Invalid input")

def delete_order():
    selected = tree_active.selection()
    if not selected:
        return

    order_id = tree_active.item(selected[0])["values"][0]

    df = pd.read_csv(FILE)
    df = df[df["ID"] != order_id]
    df.to_csv(FILE, index=False)

    load_tables()

def edit_order():
    selected = tree_active.selection()
    if not selected:
        return

    values = tree_active.item(selected[0])["values"]

    name_var.set(values[1])
    email_var.set(values[2])
    phone_var.set(values[3])
    selected_service.set(values[4])
    quantity_var.set(values[5])

def select_service(name):
    selected_service.set(name)
    calculate_total()

    for btn_name, btn in service_buttons.items():
        btn.config(bg="#6c5ce7" if btn_name == name else "#eef1f7",
                   fg="white" if btn_name == name else "#2d3436")

def open_add_product_dialog():
    dialog = tk.Toplevel(root)
    dialog.title("Add New Product")
    dialog.geometry("320x220")
    dialog.resizable(False, False)
    dialog.configure(bg="white")
    dialog.grab_set()

    # Center dialog
    dialog.update_idletasks()
    dx = (root.winfo_screenwidth() // 2) - 160
    dy = (root.winfo_screenheight() // 2) - 110
    dialog.geometry(f"320x220+{dx}+{dy}")

    tk.Label(dialog, text="➕ New Product", font=("Segoe UI", 12, "bold"),
             bg="white", fg="#6c5ce7").pack(pady=(15, 10))

    form = tk.Frame(dialog, bg="white", padx=20)
    form.pack(fill="x")

    tk.Label(form, text="Product Name", bg="white", font=("Segoe UI", 9)).pack(anchor="w")
    prod_name_var = tk.StringVar()
    name_outer = tk.Frame(form, bg="#c0c8d8", padx=1, pady=1)
    name_outer.pack(fill="x", pady=(2, 8))
    name_inner = tk.Frame(name_outer, bg="white", padx=2, pady=2)
    name_inner.pack(fill="x")
    prod_name_entry = tk.Entry(name_inner, textvariable=prod_name_var, bg="white",
                               relief="flat", font=("Segoe UI", 10), fg="#2d3436")
    prod_name_entry.pack(fill="x", ipady=5)
    prod_name_entry.bind("<FocusIn>", lambda e: name_outer.config(bg="#6c5ce7"))
    prod_name_entry.bind("<FocusOut>", lambda e: name_outer.config(bg="#c0c8d8"))

    tk.Label(form, text="Price (₱)", bg="white", font=("Segoe UI", 9)).pack(anchor="w")
    prod_price_var = tk.StringVar()
    price_outer = tk.Frame(form, bg="#c0c8d8", padx=1, pady=1)
    price_outer.pack(fill="x", pady=(2, 12))
    price_inner = tk.Frame(price_outer, bg="white", padx=2, pady=2)
    price_inner.pack(fill="x")
    prod_price_entry = tk.Entry(price_inner, textvariable=prod_price_var, bg="white",
                                relief="flat", font=("Segoe UI", 10), fg="#2d3436")
    prod_price_entry.pack(fill="x", ipady=5)
    prod_price_entry.bind("<FocusIn>", lambda e: price_outer.config(bg="#6c5ce7"))
    prod_price_entry.bind("<FocusOut>", lambda e: price_outer.config(bg="#c0c8d8"))

    def save_product():
        pname = prod_name_var.get().strip()
        try:
            pprice = int(prod_price_var.get().strip())
        except:
            messagebox.showerror("Error", "Price must be a number", parent=dialog)
            return

        if not pname:
            messagebox.showerror("Error", "Product name cannot be empty", parent=dialog)
            return

        if pname in services:
            messagebox.showerror("Error", "Product already exists", parent=dialog)
            return

        services[pname] = pprice
        save_services()
        rebuild_service_buttons()
        select_service(pname)
        dialog.destroy()

    btn = tk.Button(form, text="Save Product", bg="#6c5ce7", fg="white",
                    relief="flat", cursor="hand2", font=("Segoe UI", 10),
                    command=save_product)
    btn.pack(fill="x", ipady=6)
    btn.bind("<Enter>", lambda e: btn.config(bg="#a29bfe"))
    btn.bind("<Leave>", lambda e: btn.config(bg="#6c5ce7"))

def rebuild_service_buttons():
    """Rebuild all service buttons with uniform size."""
    for widget in service_frame.winfo_children():
        widget.destroy()
    service_buttons.clear()

    BTN_W = 12
    BTN_H = 3

    for i, (name, price) in enumerate(services.items()):
        btn = tk.Button(
            service_frame,
            text=f"{name}\n₱{price}",
            bg="#eef1f7",
            relief="flat",
            width=BTN_W,
            height=BTN_H,
            wraplength=90,
            font=("Segoe UI", 9),
            command=lambda n=name: select_service(n)
        )
        btn.grid(row=i // 2, column=i % 2, padx=5, pady=5)
        service_buttons[name] = btn

    # Re-highlight currently selected
    current = selected_service.get()
    if current in service_buttons:
        service_buttons[current].config(bg="#6c5ce7", fg="white")

def export_excel():
    df = pd.read_csv(FILE)
    file_path = filedialog.asksaveasfilename(
        defaultextension=".xlsx",
        filetypes=[("Excel File", "*.xlsx")]
    )
    if file_path:
        df.to_excel(file_path, index=False)
        messagebox.showinfo("Exported", "Data exported successfully!")

def change_status(event):
    selected = tree_active.selection()
    if not selected:
        return

    order_id = tree_active.item(selected[0])["values"][0]

    if messagebox.askyesno("Complete", "Mark as completed?"):
        df = pd.read_csv(FILE)
        df.loc[df["ID"] == order_id, "Status"] = "Completed"
        df.to_csv(FILE, index=False)
        load_tables()

# ---------- HELPERS ----------
def section(parent, title, color):
    frame = tk.Frame(parent, bg="white")
    frame.pack(fill="x", pady=10)

    tk.Label(frame, text=title,
             font=("Segoe UI", 11, "bold"),
             bg="white", fg=color).pack(anchor="w")

    content = tk.Frame(frame, bg="#f5f6fa", padx=10, pady=10)
    content.pack(fill="x")

    return content

def styled_entry(parent, var):
    """Create a styled entry with border and shadow effect using a wrapper frame."""
    # Outer frame simulates shadow/border
    outer = tk.Frame(parent, bg="#c0c8d8", padx=1, pady=1)
    outer.pack(fill="x", pady=5)

    # Inner frame gives slight inset look
    inner = tk.Frame(outer, bg="white", padx=2, pady=2)
    inner.pack(fill="x")

    entry = tk.Entry(
        inner,
        textvariable=var,
        bg="white",
        relief="flat",
        font=("Segoe UI", 10),
        fg="#2d3436",
        insertbackground="#6c5ce7"
    )
    entry.pack(fill="x", ipady=6)

    # Focus highlight effect
    def on_focus_in(e):
        outer.config(bg="#6c5ce7")

    def on_focus_out(e):
        outer.config(bg="#c0c8d8")

    entry.bind("<FocusIn>", on_focus_in)
    entry.bind("<FocusOut>", on_focus_out)

    return entry

def modern_button(parent, text, color, hover, cmd):
    btn = tk.Button(parent, text=text, bg=color, fg="white",
                    relief="flat", cursor="hand2",
                    command=cmd)

    def on_enter(e): btn.config(bg=hover)
    def on_leave(e): btn.config(bg=color)

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)

    btn.pack(fill="x", pady=4)

# ---------- LAYOUT ----------
main = tk.Frame(root, bg="#eef2f7")
main.pack(fill="both", expand=True, padx=15, pady=15)

# ===== LEFT SIDEBAR =====
canvas = tk.Canvas(main, bg="#eef2f7", highlightthickness=0, width=340)
canvas.pack(side="left", fill="y")

scroll = tk.Scrollbar(main, command=canvas.yview)
scroll.pack(side="left", fill="y")

frame = tk.Frame(canvas, bg="white")
canvas.create_window((0, 0), window=frame, anchor="nw")

canvas.configure(yscrollcommand=scroll.set)

frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.bind_all("<MouseWheel>",
    lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

left = frame

# ===== RIGHT PANEL =====
right_container = tk.Frame(main, bg="#eef2f7")
right_container.pack(side="left", fill="both", expand=True, padx=(10, 0))

right = tk.Frame(right_container, bg="white")
right.pack(fill="both", expand=True)

# ---------- SIDEBAR ----------
cust = section(left, "👤 Customer Info", "#0984e3")
tk.Label(cust, text="Name", bg="#f5f6fa", font=("Segoe UI", 9)).pack(anchor="w")
styled_entry(cust, name_var)

tk.Label(cust, text="Email", bg="#f5f6fa", font=("Segoe UI", 9)).pack(anchor="w")
styled_entry(cust, email_var)

tk.Label(cust, text="Phone", bg="#f5f6fa", font=("Segoe UI", 9)).pack(anchor="w")
styled_entry(cust, phone_var)

order = section(left, "🖨️ Order Details", "#6c5ce7")

service_frame = tk.Frame(order, bg="#f5f6fa")
service_frame.pack()

service_buttons = {}
rebuild_service_buttons()

add_prod_btn = tk.Button(order, text="＋ Add New Product", bg="#eef1f7", fg="#6c5ce7",
                         relief="flat", cursor="hand2", font=("Segoe UI", 9, "bold"),
                         command=open_add_product_dialog)
add_prod_btn.pack(fill="x", pady=(4, 6))
add_prod_btn.bind("<Enter>", lambda e: add_prod_btn.config(bg="#6c5ce7", fg="white"))
add_prod_btn.bind("<Leave>", lambda e: add_prod_btn.config(bg="#eef1f7", fg="#6c5ce7"))

tk.Label(order, text="Quantity", bg="#f5f6fa", font=("Segoe UI", 9)).pack(anchor="w")

# Styled quantity entry
qty_outer = tk.Frame(order, bg="#c0c8d8", padx=1, pady=1)
qty_outer.pack(fill="x", pady=5)
qty_inner = tk.Frame(qty_outer, bg="white", padx=2, pady=2)
qty_inner.pack(fill="x")
qty_entry = tk.Entry(
    qty_inner,
    textvariable=quantity_var,
    bg="white",
    relief="flat",
    font=("Segoe UI", 10),
    fg="#2d3436",
    insertbackground="#6c5ce7"
)
qty_entry.pack(fill="x", ipady=6)

def qty_focus_in(e): qty_outer.config(bg="#6c5ce7")
def qty_focus_out(e): qty_outer.config(bg="#c0c8d8")
qty_entry.bind("<FocusIn>", qty_focus_in)
qty_entry.bind("<FocusOut>", qty_focus_out)

quantity_var.trace("w", lambda *a: calculate_total())

total_label = tk.Label(order, text="₱0.00",
                       bg="#6c5ce7", fg="white",
                       font=("Segoe UI", 14, "bold"))
total_label.pack(fill="x", pady=10)

select_service("Business Cards")

actions = section(left, "⚙️ Actions", "#00b894")
modern_button(actions, "➕ Add Order", "#6c5ce7", "#a29bfe", add_order)
modern_button(actions, "✏️ Edit", "#0984e3", "#74b9ff", edit_order)
modern_button(actions, "🗑 Delete", "#d63031", "#ff7675", delete_order)
modern_button(actions, "📤 Export Excel", "#00b894", "#55efc4", export_excel)

search = section(left, "🔍 Search", "#fdcb6e")

# Styled search entry
srch_outer = tk.Frame(search, bg="#c0c8d8", padx=1, pady=1)
srch_outer.pack(fill="x", pady=3)
srch_inner = tk.Frame(srch_outer, bg="white", padx=2, pady=2)
srch_inner.pack(fill="x")
srch_entry = tk.Entry(
    srch_inner,
    textvariable=search_var,
    bg="white",
    relief="flat",
    font=("Segoe UI", 10),
    fg="#2d3436",
    insertbackground="#6c5ce7"
)
srch_entry.pack(fill="x", ipady=6)

def srch_focus_in(e): srch_outer.config(bg="#6c5ce7")
def srch_focus_out(e): srch_outer.config(bg="#c0c8d8")
srch_entry.bind("<FocusIn>", srch_focus_in)
srch_entry.bind("<FocusOut>", srch_focus_out)
srch_entry.bind("<KeyRelease>", lambda e: load_tables())

# ---------- TABLES ----------
columns = ["ID","Name","Email","Phone","Item","Qty","Price","Status"]

tk.Label(right, text="Active Orders",
         font=("Segoe UI", 12, "bold"), bg="white").pack(anchor="w", padx=10, pady=(10,0))

tree_active = ttk.Treeview(right, columns=columns, show="headings", height=10)
for col in columns:
    tree_active.heading(col, text=col)
    tree_active.column(col, width=110)
tree_active.pack(fill="x", anchor="w", pady=5, padx=10)
tree_active.bind("<Double-1>", change_status)

tk.Label(right, text="Completed Orders",
         font=("Segoe UI", 12, "bold"), bg="white").pack(anchor="w", pady=(10,0), padx=10)

tree_completed = ttk.Treeview(right, columns=columns, show="headings", height=8)
for col in columns:
    tree_completed.heading(col, text=col)
    tree_completed.column(col, width=110)
tree_completed.pack(fill="x", anchor="w", padx=10)

load_tables()

root.mainloop()