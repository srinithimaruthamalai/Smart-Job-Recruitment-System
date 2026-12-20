
import tkinter as tk
from tkinter import ttk, messagebox
import os

from database.db_connection import create_connection


def open_manage_applications(parent, user_id):

    app_window = tk.Toplevel(parent)
    app_window.title("Manage Applications")
    app_window.geometry("1100x600")
    app_window.configure(bg="#eef2f7")

    tk.Label(
        app_window,
        text="MANAGE APPLICATIONS",
        font=("Arial", 22, "bold"),
        bg="#eef2f7",
        fg="#183153"
    ).pack(pady=20)

    columns = (
        "applicant_id",
        "full_name",
        "email",
        "phone",
        "job_title",
        "status",
        "applied_at"
    )

    tree = ttk.Treeview(
        app_window,
        columns=columns,
        show="headings",
        height=15
    )

    headings = {
        "applicant_id": "ID",
        "full_name": "Candidate Name",
        "email": "Email",
        "phone": "Phone",
        "job_title": "Job Title",
        "status": "Application Status",
        "applied_at": "Applied Date"
    }

    widths = {
        "applicant_id": 50,
        "full_name": 140,
        "email": 190,
        "phone": 110,
        "job_title": 160,
        "status": 140,
        "applied_at": 160
    }

    for col in columns:
        tree.heading(col, text=headings[col])
        tree.column(col, width=widths[col], anchor="center")

    tree.pack(fill="both", expand=True, padx=15, pady=15)

    def load_applications():

        for item in tree.get_children():
            tree.delete(item)

        connection = None
        cursor = None

        try:
            connection = create_connection()

            if connection is None:
                messagebox.showerror("Error", "Database connection failed.")
                return

            cursor = connection.cursor()

            query = """
                SELECT
                    a.applicant_id,
                    a.full_name,
                    a.email,
                    a.phone,
                    j.job_title,
                    a.application_status,
                    a.applied_at
                FROM applicants a
                INNER JOIN jobs j ON a.job_id = j.job_id
                WHERE j.recruiter_id = %s
                ORDER BY a.applicant_id ASC
            """

            cursor.execute(query, (user_id,))
            records = cursor.fetchall()

            for record in records:
                tree.insert("", "end", values=record)

            if not records:
                messagebox.showinfo(
                    "Applications",
                    "No applications found for your posted jobs."
                )

        except Exception as error:
            messagebox.showerror("Database Error", str(error))

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    def view_resume():

        selected = tree.selection()

        if not selected:
            messagebox.showwarning(
                "Selection Required",
                "Please select a candidate application."
            )
            return

        values = tree.item(selected[0], "values")
        applicant_id = values[0]

        connection = None
        cursor = None

        try:
            connection = create_connection()

            if connection is None:
                messagebox.showerror("Error", "Database connection failed.")
                return

            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT a.resume_path
                FROM applicants a
                INNER JOIN jobs j ON a.job_id = j.job_id
                WHERE a.applicant_id = %s
                AND j.recruiter_id = %s
                """,
                (applicant_id, user_id)
            )

            result = cursor.fetchone()

            if not result or not result[0]:
                messagebox.showwarning(
                    "Resume Not Available",
                    "This candidate has not uploaded a resume."
                )
                return

            resume_path = result[0]

            if not os.path.isfile(resume_path):
                messagebox.showerror(
                    "File Not Found",
                    "The resume file could not be found:\n" + resume_path
                )
                return

            if not resume_path.lower().endswith(".pdf"):
                messagebox.showerror(
                    "Invalid File",
                    "The selected resume is not a PDF file."
                )
                return

            os.startfile(resume_path)

        except Exception as error:
            messagebox.showerror("Resume Error", str(error))

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    bottom_frame = tk.Frame(app_window, bg="#eef2f7")
    bottom_frame.pack(pady=15)

    tk.Label(
        bottom_frame,
        text="Update Application Status:",
        font=("Arial", 11, "bold"),
        bg="#eef2f7"
    ).pack(side="left", padx=10)

    status_combo = ttk.Combobox(
        bottom_frame,
        values=[
            "Applied",
            "Shortlisted",
            "Rejected",
            "Interview Scheduled"
        ],
        state="readonly",
        width=22
    )

    status_combo.pack(side="left", padx=10)

    def update_status():

        selected = tree.selection()

        if not selected:
            messagebox.showwarning(
                "Selection Required",
                "Please select an application."
            )
            return

        new_status = status_combo.get()

        if not new_status:
            messagebox.showwarning(
                "Status Required",
                "Please select a status."
            )
            return

        values = tree.item(selected[0], "values")
        applicant_id = values[0]

        connection = None
        cursor = None

        try:
            connection = create_connection()

            if connection is None:
                messagebox.showerror("Error", "Database connection failed.")
                return

            cursor = connection.cursor()

            cursor.execute(
                """
                UPDATE applicants a
                INNER JOIN jobs j ON a.job_id = j.job_id
                SET a.application_status = %s
                WHERE a.applicant_id = %s
                AND j.recruiter_id = %s
                """,
                (new_status, applicant_id, user_id)
            )

            connection.commit()

            if cursor.rowcount > 0:
                messagebox.showinfo(
                    "Success",
                    "Application status updated successfully!"
                )
            else:
                messagebox.showinfo(
                    "Information",
                    "No status change was made."
                )

            load_applications()

        except Exception as error:
            if connection:
                connection.rollback()

            messagebox.showerror("Update Error", str(error))

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    tk.Button(
        bottom_frame,
        text="UPDATE STATUS",
        command=update_status,
        bg="#2563eb",
        fg="white",
        width=16
    ).pack(side="left", padx=8)

    tk.Button(
        bottom_frame,
        text="VIEW RESUME",
        command=view_resume,
        bg="#16a34a",
        fg="white",
        width=16
    ).pack(side="left", padx=8)

    tk.Button(
        bottom_frame,
        text="REFRESH",
        command=load_applications,
        width=12
    ).pack(side="left", padx=8)

    load_applications()
