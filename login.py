import traceback
import tkinter as tk
from tkinter import messagebox
import bcrypt

from database.db_connection import create_connection


def open_login(parent):

    login_window = tk.Toplevel(parent)
    login_window.title("User Login")
    login_window.geometry("400x350")
    login_window.resizable(False, False)

    tk.Label(
        login_window,
        text="SMART JOB RECRUITMENT SYSTEM",
        font=("Arial", 14, "bold")
    ).pack(pady=20)

    tk.Label(login_window, text="Email").pack()

    email_entry = tk.Entry(login_window, width=35)
    email_entry.pack(pady=5)

    tk.Label(login_window, text="Password").pack()

    password_entry = tk.Entry(
        login_window,
        width=35,
        show="*"
    )
    password_entry.pack(pady=5)

    def login_user():

        email = email_entry.get().strip()
        password = password_entry.get()

        if not email or not password:
            messagebox.showwarning(
                "Warning",
                "Please enter email and password."
            )
            return

        connection = None
        cursor = None

        try:
            connection = create_connection()

            if connection is None:
                messagebox.showerror(
                    "Error",
                    "Database connection failed."
                )
                return

            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT user_id, full_name, password_hash, role
                FROM users
                WHERE email = %s
                """,
                (email,)
            )

            user = cursor.fetchone()

            if user is None:
                messagebox.showerror(
                    "Login Failed",
                    "Email not found."
                )
                return

            user_id, full_name, password_hash, role = user

            if not bcrypt.checkpw(
                password.encode("utf-8"),
                password_hash.encode("utf-8")
            ):
                messagebox.showerror(
                    "Login Failed",
                    "Incorrect password."
                )
                return

            role = str(role).strip().lower()

            print("Login Successful")
            print("User:", full_name)
            print("Email:", email)
            print("Role:", role)

            if role == "recruiter":

                from recruiter.dashboard import open_recruiter_dashboard

                open_recruiter_dashboard(
                    parent,
                    user_id,
                    full_name
                )

                login_window.destroy()

            elif role == "candidate":
                
                from candidate.dashboard import open_candidate_dashboard
                open_candidate_dashboard(
                    parent,
                    user_id,
                    full_name
                )

                login_window.destroy()

                messagebox.showinfo(
                    "Login Successful",
                    f"Welcome Candidate {full_name}!"
                )

            elif role == "admin":

                from admin.dashboard import open_admin_dashboard

                open_admin_dashboard(parent, user_id, full_name)

                login_window.destroy()

            else:

                messagebox.showerror(
                    "Login Failed",
                    f"Unknown role: {role}"
                )

        except Exception as error:

            print("\n========== LOGIN ERROR DETAILS ==========")
            traceback.print_exc()
            print("=========================================")

            messagebox.showerror(
                "Login Error",
                str(error)
            )

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()

    tk.Button(
        login_window,
        text="LOGIN",
        command=login_user,
        width=20,
        bg="blue",
        fg="white"
    ).pack(pady=20)


if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    open_login(root)

    root.mainloop()
