
import tkinter as tk
from tkinter import ttk, messagebox

from database.db_connection import create_connection


def open_my_applications(parent, user_id):

    window = tk.Toplevel(parent)
    window.title("My Applications")
    window.geometry("1000x550")
    window.configure(bg="#eef2f7")

    tk.Label(
        window,
        text="MY JOB APPLICATIONS",
        font=("Arial", 22, "bold"),
        bg="#eef2f7",
        fg="#183153"
    ).pack(pady=20)

    columns = (
        "application_id",
        "job_title",
        "company",
        "location",
        "salary",
        "status",
        "applied_at"
    )

    tree = ttk.Treeview(
        window,
        columns=columns,
        show="headings",
        height=15
    )

    headings = {
        "application_id": "Application ID",
        "job_title": "Job Title",
        "company": "Company",
        "location": "Location",
        "salary": "Salary",
        "status": "Application Status",
        "applied_at": "Applied Date"
    }

    widths = {
        "application_id": 100,
        "job_title": 160,
        "company": 140,
        "location": 120,
        "salary": 110,
        "status": 150,
        "applied_at": 160
    }

    for column in columns:
        tree.heading(column, text=headings[column])
        tree.column(
            column,
            width=widths[column],
            anchor="center"
        )

    tree.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=10
    )

    def load_applications():

        for item in tree.get_children():
            tree.delete(item)

        connection = None
        cursor = None

        try:
            connection = create_connection()

            if connection is None:
                messagebox.showerror(
                    "Database Error",
                    "Database connection failed.",
                    parent=window
                )
                return

            cursor = connection.cursor()

            # GET CANDIDATE EMAIL
            cursor.execute(
                """
                SELECT email
                FROM users
                WHERE user_id = %s
                """,
                (user_id,)
            )

            candidate = cursor.fetchone()

            if not candidate:
                messagebox.showerror(
                    "Error",
                    "Candidate account not found.",
                    parent=window
                )
                return

            email = candidate[0]

            # GET APPLICATIONS IN ASCENDING ID ORDER
            query = """
                SELECT
                    a.applicant_id,
                    j.job_title,
                    j.company_name,
                    j.location,
                    j.salary,
                    a.application_status,
                    a.applied_at
                FROM applicants a
                INNER JOIN jobs j
                    ON a.job_id = j.job_id
                WHERE a.email = %s
                ORDER BY a.applicant_id ASC
            """

            cursor.execute(query, (email,))

            records = cursor.fetchall()

            for record in records:
                tree.insert(
                    "",
                    "end",
                    values=record
                )

            if not records:
                messagebox.showinfo(
                    "My Applications",
                    "You have not applied for any jobs yet.",
                    parent=window
                )

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                str(error),
                parent=window
            )

        finally:
            if cursor:
                cursor.close()

            if connection:
                connection.close()

    # REFRESH BUTTON
    tk.Button(
        window,
        text="REFRESH",
        width=18,
        height=2,
        bg="#2563eb",
        fg="white",
        font=("Arial", 10, "bold"),
        command=load_applications
    ).pack(pady=15)

    load_applications()
