
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import filedialog
import os
from database.db_connection import create_connection


def open_apply_job(parent, user_id):

    window = tk.Toplevel(parent)
    window.title("Apply for Jobs")
    window.geometry("600x550")
    window.configure(bg="#eef2f7")

    tk.Label(
        window,
        text="APPLY FOR JOBS",
        font=("Arial", 20, "bold"),
        bg="#eef2f7",
        fg="#183153"
    ).pack(pady=20)

    # Get candidate details
    connection = create_connection()

    if connection is None:
        messagebox.showerror("Error", "Database connection failed.")
        window.destroy()
        return

    cursor = None

    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT full_name, email FROM users WHERE user_id = %s",
            (user_id,)
        )
        candidate = cursor.fetchone()

    except Exception as error:
        messagebox.showerror("Database Error", str(error))
        window.destroy()
        return

    finally:
        if cursor:
            cursor.close()
        connection.close()

    if not candidate:
        messagebox.showerror("Error", "Candidate account not found.")
        window.destroy()
        return

    full_name, email = candidate

    tk.Label(
        window,
        text=f"Candidate: {full_name}",
        font=("Arial", 11),
        bg="#eef2f7"
    ).pack(pady=5)

    tk.Label(
        window,
        text=f"Email: {email}",
        font=("Arial", 11),
        bg="#eef2f7"
    ).pack(pady=5)

    # Job selection
    tk.Label(
        window,
        text="Select Job:",
        font=("Arial", 11, "bold"),
        bg="#eef2f7"
    ).pack(pady=8)

    job_box = ttk.Combobox(
        window,
        width=45,
        state="readonly"
    )
    job_box.pack(pady=5)

    job_data = []

    def load_jobs():

        connection = create_connection()

        if connection is None:
            messagebox.showerror("Error", "Database connection failed.")
            return

        cursor = None

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT job_id, job_title, company_name
                FROM jobs
                ORDER BY created_at DESC
                """
            )

            jobs = cursor.fetchall()

            job_data.clear()

            for job in jobs:
                job_id, title, company = job

                job_data.append(job_id)

                job_box["values"] = [
                    f"{title} - {company or 'Company not specified'}"
                    for job_id, title, company in [
                        (j[0], j[1], j[2]) for j in jobs
                    ]
                ]

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    # Phone number
    tk.Label(
        window,
        text="Phone Number:",
        font=("Arial", 11, "bold"),
        bg="#eef2f7"
    ).pack(pady=8)

    phone_entry = tk.Entry(window, width=35, font=("Arial", 11))
    phone_entry.pack(pady=5)

    # Resume path
    tk.Label(
        window,
        text="Resume File Path (Optional):",
        font=("Arial", 11, "bold"),
        bg="#eef2f7"
    ).pack(pady=8)

    resume_entry = tk.Entry(window, width=45, font=("Arial", 10))
    resume_entry.pack(pady=5)

    def browse_resume():

        file_path = filedialog.askopenfilename(
            title="Select Your Resume",
            filetypes=[
            ("PDF Files", "*.pdf")
            ]
        )

        if file_path:
            resume_entry.delete(0, tk.END)
            resume_entry.insert(0, file_path)

    tk.Button(
        window,
        text="Browse Resume",
        width=18,
        command=browse_resume
    ).pack(pady=8)

    def submit_application():

        selected_index = job_box.current()

        if selected_index == -1:
            messagebox.showwarning("Select Job", "Please select a job.")
            return

        phone = phone_entry.get().strip()
        resume_path = resume_entry.get().strip()
            
        if resume_path:
            if not os.path.isfile(resume_path):
                messagebox.showerror(
                    "Invalid Resume",
                    "Selected resume file does not exist."
                )
                return

        if not resume_path.lower().endswith(".pdf"):
            messagebox.showerror(
                "Invalid File",
                "Please select a PDF resume."
            )
            return  

        if not phone:
            messagebox.showwarning(
                "Missing Phone",
                "Please enter your phone number."
            )
            return

        if not phone.isdigit() or not 7 <= len(phone) <= 15:
            messagebox.showwarning(
                "Invalid Phone",
                "Enter a valid phone number using digits only."
            )
            return

        selected_job_id = job_data[selected_index]

        connection = create_connection()

        if connection is None:
            messagebox.showerror("Error", "Database connection failed.")
            return

        cursor = None

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT applicant_id
                FROM applicants
                WHERE job_id = %s AND email = %s
                """,
                (selected_job_id, email)
            )

            existing = cursor.fetchone()

            if existing:
                messagebox.showwarning(
                    "Already Applied",
                    "You have already applied for this job."
                )
                return

            cursor.execute(
                """
                INSERT INTO applicants
                (full_name, email, phone, resume_path, job_id,
                 application_status)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    full_name,
                    email,
                    phone,
                    resume_path or None,
                    selected_job_id,
                    "Applied"
                )
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Your job application was submitted successfully!"
            )

            window.destroy()

        except Exception as error:
            messagebox.showerror("Application Error", str(error))

        finally:
            if cursor:
                cursor.close()
            connection.close()

    load_jobs()

    tk.Button(
        window,
        text="SUBMIT APPLICATION",
        width=25,
        height=2,
        bg="#2563eb",
        fg="white",
        command=submit_application
    ).pack(pady=25)
