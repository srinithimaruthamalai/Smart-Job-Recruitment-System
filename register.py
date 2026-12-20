
import tkinter as tk
from tkinter import ttk, messagebox
import bcrypt

from database.db_connection import create_connection


def open_register(parent):

    window = tk.Toplevel(parent)
    window.title("Smart Job Recruitment - Registration")
    window.geometry("480x520")
    window.configure(bg="#F2F5FA")
    window.resizable(False, False)

    tk.Label(
        window,
        text="CREATE YOUR ACCOUNT",
        font=("Arial", 20, "bold"),
        bg="#F2F5FA",
        fg="#183153"
    ).pack(pady=25)

    form = tk.Frame(window, bg="#F2F5FA")
    form.pack(pady=10)

    tk.Label(form, text="Full Name", bg="#F2F5FA").grid(
        row=0, column=0, padx=10, pady=12
    )
    name_entry = tk.Entry(form, width=30)
    name_entry.grid(row=0, column=1, pady=12)

    tk.Label(form, text="Email", bg="#F2F5FA").grid(
        row=1, column=0, padx=10, pady=12
    )
    email_entry = tk.Entry(form, width=30)
    email_entry.grid(row=1, column=1, pady=12)

    tk.Label(form, text="Password", bg="#F2F5FA").grid(
        row=2, column=0, padx=10, pady=12
    )
    password_entry = tk.Entry(form, width=30, show="*")
    password_entry.grid(row=2, column=1, pady=12)

    tk.Label(form, text="Confirm Password", bg="#F2F5FA").grid(
        row=3, column=0, padx=10, pady=12
    )
    confirm_entry = tk.Entry(form, width=30, show="*")
    confirm_entry.grid(row=3, column=1, pady=12)

    tk.Label(form, text="Register As", bg="#F2F5FA").grid(
        row=4, column=0, padx=10, pady=12
    )

    role_combo = ttk.Combobox(
        form,
        values=["Candidate", "Recruiter"],
        state="readonly",
        width=27
    )
    role_combo.grid(row=4, column=1, pady=12)
    role_combo.set("Candidate")

    def register_user():

        name = name_entry.get().strip()
        email = email_entry.get().strip().lower()
        password = password_entry.get()
        confirm = confirm_entry.get()
        role = role_combo.get().lower()

        if not all([name, email, password, confirm]):
            messagebox.showwarning(
                "Warning", "Please fill all fields."
            )
            return

        if "@" not in email:
            messagebox.showwarning(
                "Invalid Email", "Enter a valid email."
            )
            return

        if len(password) < 8:
            messagebox.showwarning(
                "Weak Password",
                "Password must contain at least 8 characters."
            )
            return

        if password != confirm:
            messagebox.showerror(
                "Error", "Passwords do not match."
            )
            return

        connection = create_connection()

        if connection is None:
            messagebox.showerror(
                "Database Error", "Database connection failed."
            )
            return

        cursor = None

        try:
            cursor = connection.cursor()

            cursor.execute(
                "SELECT user_id FROM users WHERE email = %s",
                (email,)
            )

            if cursor.fetchone():
                messagebox.showwarning(
                    "Account Exists", "Email already registered."
                )
                return

            hashed_password = bcrypt.hashpw(
                password.encode("utf-8"),
                bcrypt.gensalt()
            ).decode("utf-8")

            cursor.execute(
                """
                INSERT INTO users
                (full_name, email, password_hash, role)
                VALUES (%s, %s, %s, %s)
                """,
                (name, email, hashed_password, role)
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Registration completed successfully!"
            )

            window.destroy()

        except Exception as error:
            connection.rollback()
            messagebox.showerror(
                "Registration Error", str(error)
            )

        finally:
            if cursor:
                cursor.close()
            connection.close()


    tk.Button(
        window,
        text="REGISTER",
        command=register_user,
        bg="#2463A6",
        fg="white",
        font=("Arial", 12, "bold"),
        width=20,
        height=2
    ).pack(pady=20)


if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    open_register(root)

    root.mainloop()
