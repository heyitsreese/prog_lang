import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import os

FILE = "orders.csv"

services = {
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

def get_next_id():
    df = pd.read_csv(FILE)
    return 1 if df.empty else df["ID"].max() + 1

# ---------- UI ----------
WIDTH = 1500
HEIGHT = 950
root = tk.Tk()
root.title("Print Shop System")

# Center window
x = (root.winfo_screenwidth() // 2) - (WIDTH // 2)
y = (root.winfo_screenheight() // 2) - (HEIGHT // 2)

root.geometry(f"{WIDTH}x{HEIGHT}+{x}+{y}")

root.configure(bg="#eef2f7")

selected_service = tk.StringVar(value="Business Cards")
quantity_var = tk.StringVar()
name_var = tk.StringVar()
email_var = tk.StringVar()
phone_var = tk.StringVar()
status_var = tk.StringVar(value="Pending")
search_var = tk.StringVar()

init_file()

# ---------- FUNCTIONS ----------
def calculate_total():
    try:
        qty = int(quantity_var.get())
        price = services[selected_service.get()]
        total_label.config(text=f"₱{qty * price:.2f}")
    except:
        total_label.config(text="₱0.00")

def load_table():
    for row in tree.get_children():
        tree.delete(row)

    df = pd.read_csv(FILE)

    # search filter
    if search_var.get():
        df = df[df["Name"].str.contains(search_var.get(), case=False)]

    for _, row in df.iterrows():
        tree.insert("", "end", values=list(row))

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
        load_table()
        clear_fields()

    except:
        messagebox.showerror("Error", "Invalid input")

def delete_order():
    selected = tree.selection()
    if not selected:
        return

    order_id = tree.item(selected[0])["values"][0]

    df = pd.read_csv(FILE)
    df = df[df["ID"] != order_id]
    df.to_csv(FILE, index=False)

    load_table()

def edit_order():
    selected = tree.selection()
    if not selected:
        return

    values = tree.item(selected[0])["values"]

    name_var.set(values[1])
    email_var.set(values[2])
    phone_var.set(values[3])
    selected_service.set(values[4])
    quantity_var.set(values[5])

def update_status():
    selected = tree.selection()
    if not selected:
        return

    order_id = tree.item(selected[0])["values"][0]

    df = pd.read_csv(FILE)
    df.loc[df["ID"] == order_id, "Status"] = status_var.get()
    df.to_csv(FILE, index=False)

    load_table()

def clear_fields():
    name_var.set("")
    email_var.set("")
    phone_var.set("")
    quantity_var.set("")
    calculate_total()

def select_service(name):
    selected_service.set(name)
    calculate_total()

    for btn_name, btn in service_buttons.items():
        if btn_name == name:
            btn.config(bg="#6c5ce7", fg="white")
        else:
            btn.config(bg="#eef1f7", fg="#2d3436")

# ---------- LAYOUT ----------
main = tk.Frame(root, bg="#eef2f7")
main.pack(fill="both", expand=True, padx=20, pady=20)

left = tk.Frame(main, bg="white", width=350)
left.pack(side="left", fill="y")
left.pack_propagate(False)

right = tk.Frame(main, bg="white")
right.pack(side="right", fill="both", expand=True, padx=(15, 0))

header = tk.Frame(right, bg="white")
header.pack(fill="x", pady=(0, 10))

tk.Label(
    header,
    text="Order Management Dashboard",
    font=("Segoe UI", 16, "bold"),
    bg="white"
).pack(anchor="w")

# ---------- CUSTOMER ----------
tk.Label(left,
         text="Customer Info",
         font=("Segoe UI", 14, "bold"),
         bg="white").pack(anchor="w", pady=(10, 10))

def styled_entry(parent, variable):
    entry = tk.Entry(parent,
                     textvariable=variable,
                     bg="#f5f6fa",
                     relief="flat",
                     font=("Segoe UI", 10))
    entry.pack(fill="x", pady=5, ipady=6)
    return entry

tk.Label(left, text="Name", bg="white").pack(anchor="w")
styled_entry(left, name_var)

tk.Label(left, text="Email", bg="white").pack(anchor="w")
styled_entry(left, email_var)

tk.Label(left, text="Contact Number", bg="white").pack(anchor="w")
styled_entry(left, phone_var)

# ---------- SERVICES ----------
tk.Label(left, text="Service", bg="white").pack(anchor="w", pady=10)

service_frame = tk.Frame(left, bg="white")
service_frame.pack()

service_buttons = {}
row = col = 0

for name, price in services.items():
    btn = tk.Button(service_frame,
        text=f"{name}\n₱{price}",
        width=14,
        height=2,
        bg="#eef1f7",
        relief="flat",
        cursor="hand2",
        command=lambda n=name: select_service(n)
    )

    btn.grid(row=row, column=col, padx=5, pady=5)
    service_buttons[name] = btn

    col += 1
    if col == 2:
        col = 0
        row += 1

# ---------- QUANTITY ----------
tk.Label(left, text="Quantity", bg="white").pack(anchor="w", pady=10)
tk.Entry(left, textvariable=quantity_var).pack(fill="x")
quantity_var.trace("w", lambda *args: calculate_total())

# ---------- TOTAL ----------
total_label = tk.Label(
    left,
    text="₱0.00",
    bg="#6c5ce7",
    fg="white",
    font=("Segoe UI", 16, "bold"),
    pady=12
)
total_label.pack(fill="x", pady=15)

select_service("Business Cards")

# ---------- BUTTONS ----------
def modern_button(parent, text, color, command):
    return tk.Button(
        parent,
        text=text,
        bg=color,
        fg="white",
        relief="flat",
        font=("Segoe UI", 10, "bold"),
        cursor="hand2",
        padx=10,
        pady=8,
        command=command
    )
modern_button(left, "Add Order", "#6c5ce7", add_order).pack(fill="x", pady=5)
modern_button(left, "Edit Selected", "#0984e3", edit_order).pack(fill="x", pady=5)
modern_button(left, "Delete Selected", "#d63031", delete_order).pack(fill="x", pady=5)

# ---------- SEARCH ----------
tk.Label(left, text="Search Order", bg="white").pack(anchor="w", pady=(10,0))
search_entry = tk.Entry(left, textvariable=search_var)
search_entry.pack(fill="x", pady=5)
search_entry.bind("<KeyRelease>", lambda e: load_table())

tk.Button(left, text="Search",
          bg="#00b894", fg="white",
          relief="flat",
          command=load_table).pack(fill="x", pady=5)

# ---------- STATUS ----------
def change_status_popup(event):
    selected = tree.selection()
    if not selected:
        return

    item = tree.item(selected[0])
    order_id = item["values"][0]
    current_status = item["values"][-1]

    # 🚫 BLOCK if already completed
    if current_status == "Completed":
        messagebox.showwarning(
            "Locked",
            "This order is already completed and cannot be modified."
        )
        return

    popup = tk.Toplevel(root)
    popup.title("Change Status")
    popup.geometry("300x200")
    popup.configure(bg="white")

    # 🔥 CENTER THE POPUP
    popup.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (300 // 2)
    y = (root.winfo_screenheight() // 2) - (200 // 2)
    popup.geometry(f"300x200+{x}+{y}")

    popup.grab_set()

    # ---------- CONTENT ----------
    container = tk.Frame(popup, bg="white", padx=20, pady=20)
    container.pack(fill="both", expand=True)

    tk.Label(
        container,
        text="Change Order Status",
        font=("Arial", 12, "bold"),
        bg="white"
    ).pack(pady=(0, 10))

    new_status = tk.StringVar(value=current_status)

    dropdown = ttk.Combobox(
        container,
        textvariable=new_status,
        values=["Pending", "Printing", "Completed"],
        state="readonly",
        font=("Arial", 10)
    )
    dropdown.pack(fill="x", pady=5)

    def confirm_change():
        selected_status = new_status.get()

        # ⚠️ confirmation if completed
        if selected_status == "Completed":
            confirm = messagebox.askyesno(
                "Confirm Completion",
                "Mark this order as COMPLETED?\nThis cannot be undone."
            )
            if not confirm:
                return

        df = pd.read_csv(FILE)
        df.loc[df["ID"] == order_id, "Status"] = selected_status
        df.to_csv(FILE, index=False)

        popup.destroy()
        load_table()

    # ---------- BUTTON ----------
    tk.Button(
        container,
        text="Apply Changes",
        bg="#6c5ce7",
        fg="white",
        font=("Arial", 10, "bold"),
        relief="flat",
        cursor="hand2",
        padx=10,
        pady=5,
        command=confirm_change
    ).pack(pady=15)

    # ---------- CANCEL BUTTON ----------
    tk.Button(
        container,
        text="Cancel",
        bg="#dfe6e9",
        fg="black",
        relief="flat",
        cursor="hand2",
        command=popup.destroy
    ).pack()

# ---------- TABLE ----------
style = ttk.Style()
style.theme_use("default")

style.configure("Treeview",
                background="white",
                foreground="black",
                rowheight=28,
                fieldbackground="white",
                font=("Segoe UI", 10))

style.configure("Treeview.Heading",
                font=("Segoe UI", 10, "bold"),
                background="#dfe6e9")

columns = ["ID","Name","Email","Phone","Item","Quantity","Price","Status"]

tree = ttk.Treeview(right, columns=columns, show="headings")
tree.bind("<Double-1>", change_status_popup)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=100)

tree.pack(fill="both", expand=True)

# ---------- COLOR TAGS ----------
tree.tag_configure("Pending", background="#ffeaa7")
tree.tag_configure("Printing", background="#81ecec")
tree.tag_configure("Completed", background="#55efc4")

def load_table():
    for row in tree.get_children():
        tree.delete(row)

    df = pd.read_csv(FILE)

    if search_var.get():
        df = df[df["Name"].str.contains(search_var.get(), case=False)]

    for _, row in df.iterrows():
        tree.insert("", "end", values=list(row), tags=(row["Status"],))

load_table()

root.mainloop()