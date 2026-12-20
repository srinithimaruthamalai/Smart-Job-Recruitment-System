
import tkinter as tk
from tkinter import ttk, messagebox

from database.db_connection import create_connection


def open_view_jobs(parent, user_id):

    jobs_window = tk.Toplevel(parent)
    jobs_window.title("View Posted Jobs")
    jobs_window.geometry("1050x550")
    jobs_window.configure(bg="#eef2f7")

    tk.Label(
        jobs_window,
        text="MY POSTED JOBS",
        font=("Arial", 22, "bold"),
        bg="#eef2f7",
        fg="#183153"
    ).pack(pady=20)

    search_frame = tk.Frame(jobs_window, bg="#eef2f7")
    search_frame.pack(pady=10)

    tk.Label(
        search_frame,
        text="Search Job:",
        bg="#eef2f7"
    ).pack(side="left", padx=5)

    search_entry = tk.Entry(search_frame, width=35)
    search_entry.pack(side="left", padx=5)

    columns = (
        "job_id",
        "job_title",
        "company_name",
        "location",
        "salary",
        "job_type",
        "created_at"
    )

    table = ttk.Treeview(
        jobs_window,
        columns=columns,
        show="headings",
        height=15
    )

    headings = {
        "job_id": "Job ID",
        "job_title": "Job Title",
        "company_name": "Company",
        "location": "Location",
        "salary": "Salary",
        "job_type": "Job Type",
        "created_at": "Posted Date"
    }

    widths = {
        "job_id": 60,
        "job_title": 180,
        "company_name": 160,
        "location": 120,
        "salary": 100,
        "job_type": 110,
        "created_at": 160
    }

    for column in columns:
        table.heading(column, text=headings[column])
        table.column(
            column,
            width=widths[column],
            anchor="center"
        )

    table.pack(fill="both", expand=True, padx=15, pady=10)

    # LOAD JOBS IN ASCENDING JOB ID ORDER
    def load_jobs(keyword=""):

        for item in table.get_children():
            table.delete(item)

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

            query = """
                SELECT job_id, job_title, company_name,
                       location, salary, job_type, created_at
                FROM jobs
                WHERE recruiter_id = %s
                AND (
                    job_title LIKE %s
                    OR company_name LIKE %s
                    OR location LIKE %s
                )
                ORDER BY job_id ASC
            """

            search_value = f"%{keyword}%"

            cursor.execute(
                query,
                (
                    user_id,
                    search_value,
                    search_value,
                    search_value
                )
            )

            records = cursor.fetchall()

            for record in records:
                table.insert("", "end", values=record)

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # SEARCH JOBS
    def search_jobs():

        keyword = search_entry.get().strip()
        load_jobs(keyword)

    # DELETE JOB
    def delete_job():

        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "Select Job",
                "Please select a job to delete."
            )
            return

        job_id = table.item(selected[0], "values")[0]

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this job?"
        )

        if not confirm:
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
                DELETE FROM jobs
                WHERE job_id = %s AND recruiter_id = %s
                """,
                (job_id, user_id)
            )

            connection.commit()

            if cursor.rowcount == 0:
                messagebox.showwarning(
                    "Not Found",
                    "Job was not found."
                )
            else:
                messagebox.showinfo(
                    "Success",
                    "Job deleted successfully."
                )

            load_jobs(search_entry.get().strip())

        except Exception as error:

            if connection:
                connection.rollback()

            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # BUTTONS
    button_frame = tk.Frame(jobs_window, bg="#eef2f7")
    button_frame.pack(pady=10)

    tk.Button(
        button_frame,
        text="SEARCH",
        width=15,
        bg="#2563eb",
        fg="white",
        command=search_jobs
    ).pack(side="left", padx=10)

    tk.Button(
        button_frame,
        text="SHOW ALL",
        width=15,
        command=lambda: (
            search_entry.delete(0, tk.END),
            load_jobs()
        )
    ).pack(side="left", padx=10)

    tk.Button(
        button_frame,
        text="DELETE JOB",
        width=15,
        bg="#dc2626",
        fg="white",
        command=delete_job
    ).pack(side="left", padx=10)

    load_jobs()
