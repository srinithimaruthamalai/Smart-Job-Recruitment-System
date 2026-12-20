
import tkinter as tk
from tkinter import ttk, messagebox

from database.db_connection import create_connection


def open_view_users(parent):

    print("OPEN VIEW USERS FUNCTION CALLED")

    window = tk.Toplevel(parent)
    window.title("All Registered Users")
    window.geometry("850x500")

    heading = tk.Label(
        window,
        text="ALL REGISTERED USERS",
        font=("Arial", 18, "bold"),
        fg="darkblue"
    )
    heading.pack(pady=15)

    columns = (
        "user_id",
        "full_name",
        "email",
        "role",
        "created_at"
    )

    tree = ttk.Treeview(
        window,
        columns=columns,
        show="headings"
    )

    tree.heading("user_id", text="User ID")
    tree.heading("full_name", text="Full Name")
    tree.heading("email", text="Email")
    tree.heading("role", text="Role")
    tree.heading("created_at", text="Registered Date")

    tree.column("user_id", width=70)
    tree.column("full_name", width=150)
    tree.column("email", width=250)
    tree.column("role", width=100)
    tree.column("created_at", width=180)

    tree.pack(fill="both", expand=True, padx=15, pady=10)

    def load_users():

        for item in tree.get_children():
            tree.delete(item)

        connection = None

        try:
            connection = create_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT user_id, full_name, email, role, created_at
                FROM users
                ORDER BY user_id
            """)

            records = cursor.fetchall()

            for record in records:
                tree.insert("", tk.END, values=record)

        except Exception as e:
            messagebox.showerror(
                "Database Error",
                str(e)
            )

        finally:
            if connection:
                cursor.close()
                connection.close()

    tk.Button(
        window,
        text="REFRESH",
        width=15,
        command=load_users
    ).pack(pady=10)

    load_users()
