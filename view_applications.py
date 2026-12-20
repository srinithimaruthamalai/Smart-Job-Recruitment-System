
import tkinter as tk
from tkinter import ttk, messagebox

from database.db_connection import create_connection


def open_view_applications(parent):

    window = tk.Toplevel(parent)
    window.title("All Applications")
    window.geometry("1050x550")

    tk.Label(
        window,
        text="ALL JOB APPLICATIONS",
        font=("Arial", 20, "bold"),
        fg="darkblue"
    ).pack(pady=15)

    columns = (
        "applicant_id",
        "full_name",
        "email",
        "phone",
        "job_title",
        "company_name",
        "application_status",
        "applied_at"
    )

    tree = ttk.Treeview(
        window,
        columns=columns,
        show="headings"
    )

    headings = {
        "applicant_id": "Application ID",
        "full_name": "Candidate",
        "email": "Email",
        "phone": "Phone",
        "job_title": "Job Title",
        "company_name": "Company",
        "application_status": "Status",
        "applied_at": "Applied Date"
    }

    widths = {
        "applicant_id": 90,
        "full_name": 130,
        "email": 190,
        "phone": 100,
        "job_title": 130,
        "company_name": 120,
        "application_status": 130,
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
        padx=10,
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
                    "Error",
                    "Database connection failed.",
                    parent=window
                )
                return

            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    a.applicant_id,
                    a.full_name,
                    a.email,
                    a.phone,
                    j.job_title,
                    j.company_name,
                    a.application_status,
                    a.applied_at
                FROM applicants a
                LEFT JOIN jobs j
                    ON a.job_id = j.job_id
                ORDER BY a.applicant_id ASC
            """)

            records = cursor.fetchall()

            for record in records:
                tree.insert("", tk.END, values=record)

            if not records:
                messagebox.showinfo(
                    "Applications",
                    "No applications found.",
                    parent=window
                )

        except Exception as e:
            messagebox.showerror(
                "Database Error",
                str(e),
                parent=window
            )

        finally:
            if cursor:
                cursor.close()

            if connection:
                connection.close()

    tk.Button(
        window,
        text="REFRESH",
        width=18,
        command=load_applications
    ).pack(pady=10)

    load_applications()
