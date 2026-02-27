import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
from PIL import Image, ImageTk
import sqlite3
import os

# ----------------------------
# DATABASE CONNECTION
# ----------------------------
conn = sqlite3.connect("ice_parlour.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT,
    flavor TEXT,
    quantity INTEGER,
    total INTEGER
)
""")
conn.commit()

# ----------------------------
# PRICE LIST (30 FLAVORS)
# ----------------------------
prices = {
    "Vanilla": 50, "Chocolate": 60, "Strawberry": 55, "Butterscotch": 65,
    "Mango": 70, "Black Currant": 75, "Pista": 65, "Kesar Pista": 80,
    "Tender Coconut": 75, "Coffee": 60, "Caramel": 70,
    "Mint Chocolate": 85, "Blueberry": 80, "Raspberry": 85,
    "Choco Chips": 75, "Chocolate Fudge": 90, "Belgian Chocolate": 100,
    "Red Velvet": 95, "Cotton Candy": 90, "Oreo": 85,
    "KitKat": 95, "Ferrero Rocher": 120, "Dark Chocolate": 95,
    "Salted Caramel": 90, "Kulfi": 60, "Anjeer": 85,
    "Sitaphal": 80, "Litchi": 75, "Guava": 70, "Watermelon": 65
}

# ----------------------------
# MAIN WINDOW
# ----------------------------
root = tk.Tk()
root.title("Ice Parlour Management System")
root.geometry("750x800")
root.config(bg="#fdf2e9")

# ----------------------------
# TITLE
# ----------------------------
tk.Label(root, text="🍦 Ice Parlour Billing System",
         font=("Arial", 22, "bold"),
         bg="#fdf2e9", fg="#d35400").pack(pady=10)

# ----------------------------
# MENU IMAGE DISPLAY
# ----------------------------
menu_image_path = "images/menu.png"

if os.path.exists(menu_image_path):
    img = Image.open(menu_image_path)

    # Maintain aspect ratio while resizing
    max_width = 700
    max_height = 250
    img_ratio = img.width / img.height
    target_width = max_width
    target_height = int(max_width / img_ratio)
    if target_height > max_height:
        target_height = max_height
        target_width = int(max_height * img_ratio)

    img = img.resize((target_width, target_height), Image.Resampling.LANCZOS)
    menu_photo = ImageTk.PhotoImage(img)

    menu_label = tk.Label(root, image=menu_photo, bg="#fdf2e9")
    menu_label.image = menu_photo
    menu_label.pack(pady=10)
else:
    tk.Label(root, text="Menu image not found!", bg="#fdf2e9", fg="red", font=("Arial", 14)).pack(pady=20)

# ----------------------------
# CUSTOMER NAME
# ----------------------------
tk.Label(root, text="Customer Name:", bg="#fdf2e9").pack()
name_entry = tk.Entry(root, font=("Arial", 12))
name_entry.pack(pady=5)

# ----------------------------
# FLAVOR DROPDOWN
# ----------------------------
tk.Label(root, text="Select Flavor:", bg="#fdf2e9").pack()

flavor_var = tk.StringVar()
flavor_var.set("Vanilla")

flavor_menu = tk.OptionMenu(root, flavor_var, *prices.keys())
flavor_menu.pack(pady=5)

# ----------------------------
# FLAVOR IMAGE DISPLAY (Optional)
# ----------------------------
image_label = tk.Label(root, bg="#fdf2e9")
image_label.pack(pady=10)

def show_image(*args):
    flavor = flavor_var.get()
    image_path = f"images/{flavor}.png"
    if os.path.exists(image_path):
        img = Image.open(image_path)
        img = img.resize((150, 150), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(img)
        image_label.config(image=photo)
        image_label.image = photo
    else:
        image_label.config(image="")

flavor_var.trace("w", show_image)
show_image()  # show default image initially

# ----------------------------
# QUANTITY
# ----------------------------
tk.Label(root, text="Quantity:", bg="#fdf2e9").pack()
qty_entry = tk.Entry(root, font=("Arial", 12))
qty_entry.pack(pady=5)

# ----------------------------
# GENERATE BILL FUNCTION
# ----------------------------
def generate_bill():
    name = name_entry.get()
    flavor = flavor_var.get()
    qty = qty_entry.get()

    if name == "" or qty == "":
        messagebox.showerror("Error", "Please fill all fields")
        return

    if not qty.isdigit():
        messagebox.showerror("Error", "Quantity must be number")
        return

    qty = int(qty)
    total = prices[flavor] * qty

    cursor.execute("INSERT INTO orders (customer_name, flavor, quantity, total) VALUES (?, ?, ?, ?)",
                   (name, flavor, qty, total))
    conn.commit()

    messagebox.showinfo("Success", f"Total Bill: ₹{total}")

    name_entry.delete(0, tk.END)
    qty_entry.delete(0, tk.END)

# ----------------------------
# VIEW ORDERS FUNCTION
# ----------------------------
def view_orders():
    window = tk.Toplevel(root)
    window.title("All Orders")
    window.geometry("700x400")

    tree = ttk.Treeview(window, columns=("ID", "Name", "Flavor", "Qty", "Total"), show="headings")
    tree.pack(fill="both", expand=True)

    for col in ("ID", "Name", "Flavor", "Qty", "Total"):
        tree.heading(col, text=col)

    cursor.execute("SELECT * FROM orders")
    for row in cursor.fetchall():
        tree.insert("", tk.END, values=row)

# ----------------------------
# DELETE ORDER FUNCTION
# ----------------------------
def delete_order():
    order_id = simpledialog.askinteger("Delete", "Enter Order ID to delete:")
    if order_id:
        cursor.execute("DELETE FROM orders WHERE id=?", (order_id,))
        conn.commit()
        messagebox.showinfo("Deleted", "Order Deleted Successfully")

# ----------------------------
# BUTTONS
# ----------------------------
tk.Button(root, text="Generate Bill", command=generate_bill,
          bg="#27ae60", fg="white", font=("Arial", 12)).pack(pady=5)

tk.Button(root, text="View Orders", command=view_orders,
          bg="#2980b9", fg="white", font=("Arial", 12)).pack(pady=5)

tk.Button(root, text="Delete Order", command=delete_order,
          bg="#e67e22", fg="white", font=("Arial", 12)).pack(pady=5)

tk.Button(root, text="Exit", command=root.quit,
          bg="#c0392b", fg="white", font=("Arial", 12)).pack(pady=5)

# ----------------------------
# RUN
# ----------------------------
root.mainloop()
conn.close()