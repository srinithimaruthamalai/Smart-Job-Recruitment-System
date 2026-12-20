
import tkinter as tk
from tkinter import messagebox, ttk

from database.db_connection import create_connection


def open_post_job(parent, user_id):

    job_window = tk.Toplevel(parent)
    job_window.title("Post New Job")
    job_window.geometry("600x650")
    job_window.resizable(False, False)
    job_window.configure(bg="#eef2f7")

    tk.Label(
        job_window,
        text="POST NEW JOB",
        font=("Arial", 22, "bold"),
        bg="#eef2f7",
        fg="#183153"
    ).pack(pady=20)

    form = tk.Frame(job_window, bg="#eef2f7")
    form.pack(padx=40, fill="both")

    tk.Label(form, text="Job Title", bg="#eef2f7").pack(anchor="w")
    title_entry = tk.Entry(form, width=55)
    title_entry.pack(pady=5)

    tk.Label(form, text="Company Name", bg="#eef2f7").pack(anchor="w")
    company_entry = tk.Entry(form, width=55)
    company_entry.pack(pady=5)

    tk.Label(form, text="Job Description", bg="#eef2f7").pack(anchor="w")
    description_entry = tk.Text(form, width=55, height=5)
    description_entry.pack(pady=5)

    tk.Label(form, text="Location", bg="#eef2f7").pack(anchor="w")
    location_entry = tk.Entry(form, width=55)
    location_entry.pack(pady=5)

    tk.Label(form, text="Salary", bg="#eef2f7").pack(anchor="w")
    salary_entry = tk.Entry(form, width=55)
    salary_entry.pack(pady=5)

    tk.Label(form, text="Job Type", bg="#eef2f7").pack(anchor="w")

    job_type_combo = ttk.Combobox(
        form,
        values=[
            "Full Time",
            "Part Time",
            "Internship",
            "Remote",
            "Contract"
        ],
        width=52,
        state="readonly"
    )
    job_type_combo.pack(pady=5)

    def save_job():

        job_title = title_entry.get().strip()
        company_name = company_entry.get().strip()
        job_description = description_entry.get("1.0", "end").strip()
        location = location_entry.get().strip()
        salary = salary_entry.get().strip()
        job_type = job_type_combo.get()

        if not job_title:
            messagebox.showwarning(
                "Validation",
                "Please enter Job Title."
            )
            return

        if not job_type:
            messagebox.showwarning(
                "Validation",
                "Please select Job Type."
            )
            return

        connection = None
        cursor = None

        try:
            connection = create_connection()

            if connection is None:
                messagebox.showerror(
                    "Database Error",
                    "Database connection failed."
                )
                return

            cursor = connection.cursor()

            query = """
                INSERT INTO jobs
                (
                    job_title,
                    company_name,
                    job_description,
                    location,
                    salary,
                    job_type,
                    recruiter_id
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """

            values = (
                job_title,
                company_name,
                job_description,
                location,
                salary,
                job_type,
                user_id
            )

            cursor.execute(query, values)
            connection.commit()

            messagebox.showinfo(
                "Success",
                "Job Posted Successfully!"
            )

            title_entry.delete(0, tk.END)
            company_entry.delete(0, tk.END)
            description_entry.delete("1.0", tk.END)
            location_entry.delete(0, tk.END)
            salary_entry.delete(0, tk.END)
            job_type_combo.set("")

        except Exception as error:

            if connection:
                connection.rollback()

            messagebox.showerror(
                "Error",
                f"Unable to post job:\n{error}"
            )

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()

    tk.Button(
        job_window,
        text="POST JOB",
        command=save_job,
        font=("Arial", 12, "bold"),
        bg="#16a34a",
        fg="white",
        width=20
    ).pack(pady=20)
