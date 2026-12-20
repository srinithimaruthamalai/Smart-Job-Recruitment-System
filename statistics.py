
import tkinter as tk
from tkinter import messagebox
from database.db_connection import create_connection


def open_statistics(parent):

    window = tk.Toplevel(parent)
    window.title("Recruitment Statistics")
    window.geometry("950x750")
    window.configure(bg="#eef2f7")

    # Heading
    tk.Label(
        window,
        text="RECRUITMENT STATISTICS DASHBOARD",
        font=("Arial", 22, "bold"),
        fg="#17365d",
        bg="#eef2f7"
    ).pack(pady=20)

    # Main statistics cards
    cards_frame = tk.Frame(window, bg="#eef2f7")
    cards_frame.pack(fill="x", padx=20)

    stat_labels = {}

    stat_names = [
        "Total Users",
        "Candidates",
        "Recruiters",
        "Admins",
        "Posted Jobs",
        "Applications"
    ]

    for index, name in enumerate(stat_names):

        card = tk.Frame(
            cards_frame,
            bg="white",
            bd=1,
            relief="solid",
            padx=15,
            pady=12
        )

        card.grid(
            row=index // 3,
            column=index % 3,
            padx=8,
            pady=8,
            sticky="nsew"
        )

        tk.Label(
            card,
            text=name,
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#555555"
        ).pack()

        value_label = tk.Label(
            card,
            text="0",
            font=("Arial", 22, "bold"),
            bg="white",
            fg="#1769aa"
        )
        value_label.pack(pady=5)

        stat_labels[name] = value_label

    for column in range(3):
        cards_frame.grid_columnconfigure(column, weight=1)

    # Application status chart
    tk.Label(
        window,
        text="APPLICATION STATUS ANALYSIS",
        font=("Arial", 15, "bold"),
        bg="#eef2f7",
        fg="#17365d"
    ).pack(pady=(20, 8))

    chart = tk.Canvas(
        window,
        width=850,
        height=200,
        bg="white",
        highlightthickness=1,
        highlightbackground="#cccccc"
    )
    chart.pack(padx=20, fill="x")

    # Additional statistics
    details_frame = tk.Frame(window, bg="#eef2f7")
    details_frame.pack(fill="both", expand=True, padx=25, pady=15)

    left_frame = tk.LabelFrame(
        details_frame,
        text="TOP 5 POPULAR JOB POSITIONS",
        font=("Arial", 11, "bold"),
        bg="white",
        padx=10,
        pady=10
    )
    left_frame.pack(side="left", fill="both", expand=True, padx=8)

    right_frame = tk.LabelFrame(
        details_frame,
        text="RECRUITER-WISE JOB POSTS",
        font=("Arial", 11, "bold"),
        bg="white",
        padx=10,
        pady=10
    )
    right_frame.pack(side="right", fill="both", expand=True, padx=8)

    popular_jobs_label = tk.Label(
        left_frame,
        text="Loading...",
        font=("Arial", 10),
        bg="white",
        justify="left",
        anchor="nw"
    )
    popular_jobs_label.pack(fill="both", expand=True)

    recruiter_jobs_label = tk.Label(
        right_frame,
        text="Loading...",
        font=("Arial", 10),
        bg="white",
        justify="left",
        anchor="nw"
    )
    recruiter_jobs_label.pack(fill="both", expand=True)

    def load_statistics():

        connection = None
        cursor = None

        try:
            connection = create_connection()

            if connection is None:
                messagebox.showerror(
                    "Database Error",
                    "Unable to connect to database."
                )
                return

            cursor = connection.cursor()

            # 1. Main statistics
            queries = {
                "Total Users": "SELECT COUNT(*) FROM users",
                "Candidates": "SELECT COUNT(*) FROM users WHERE role='candidate'",
                "Recruiters": "SELECT COUNT(*) FROM users WHERE role='recruiter'",
                "Admins": "SELECT COUNT(*) FROM users WHERE role='admin'",
                "Posted Jobs": "SELECT COUNT(*) FROM jobs",
                "Applications": "SELECT COUNT(*) FROM applicants"
            }

            for name, query in queries.items():
                cursor.execute(query)
                result = cursor.fetchone()[0]
                stat_labels[name].config(text=str(result))

            # 2. Application status analysis
            cursor.execute("""
                SELECT application_status, COUNT(*)
                FROM applicants
                GROUP BY application_status
                ORDER BY application_status ASC
            """)

            status_data = cursor.fetchall()

            chart.delete("all")

            if status_data:
                max_count = max(row[1] for row in status_data)
                bar_width = 45
                gap = 35
                start_x = 55

                chart.create_text(
                    15, 15,
                    text="Applications",
                    anchor="nw",
                    font=("Arial", 9)
                )

                for index, (status, count) in enumerate(status_data):

                    x1 = start_x + index * (bar_width + gap)
                    x2 = x1 + bar_width

                    bar_height = (count / max_count) * 115
                    y1 = 155 - bar_height
                    y2 = 155

                    chart.create_rectangle(
                        x1, y1, x2, y2,
                        fill="#3498db",
                        outline=""
                    )

                    chart.create_text(
                        (x1 + x2) / 2,
                        y1 - 12,
                        text=str(count),
                        font=("Arial", 10, "bold")
                    )

                    chart.create_text(
                        (x1 + x2) / 2,
                        175,
                        text=str(status or "Unknown"),
                        font=("Arial", 8)
                    )
            else:
                chart.create_text(
                    425, 100,
                    text="No application data available",
                    font=("Arial", 12)
                )

            # 3. Top 5 popular job positions
            cursor.execute("""
                SELECT j.job_title, COUNT(a.applicant_id) AS total
                FROM jobs j
                LEFT JOIN applicants a ON j.job_id = a.job_id
                GROUP BY j.job_id, j.job_title
                ORDER BY total DESC, j.job_title ASC
                LIMIT 5
            """)

            popular_jobs = cursor.fetchall()

            if popular_jobs:
                text = ""
                for index, (job_title, total) in enumerate(popular_jobs, 1):
                    text += f"{index}. {job_title} - {total} applications\n\n"
                popular_jobs_label.config(text=text)
            else:
                popular_jobs_label.config(text="No jobs available.")

            # 4. Recruiter-wise job posts
            cursor.execute("""
                SELECT u.full_name, COUNT(j.job_id) AS total
                FROM users u
                LEFT JOIN jobs j ON u.user_id = j.recruiter_id
                WHERE u.role = 'recruiter'
                GROUP BY u.user_id, u.full_name
                ORDER BY total DESC, u.full_name ASC
            """)

            recruiter_data = cursor.fetchall()

            if recruiter_data:
                text = ""
                for index, (name, total) in enumerate(recruiter_data, 1):
                    text += f"{index}. {name} - {total} jobs\n\n"
                recruiter_jobs_label.config(text=text)
            else:
                recruiter_jobs_label.config(text="No recruiters available.")

        except Exception as e:
            messagebox.showerror("Statistics Error", str(e))

        finally:
            if cursor:
                cursor.close()

            if connection:
                connection.close()

    # Refresh button
    tk.Button(
        window,
        text="REFRESH STATISTICS",
        font=("Arial", 11, "bold"),
        bg="#1769aa",
        fg="white",
        activebackground="#0d4778",
        activeforeground="white",
        width=22,
        command=load_statistics
    ).pack(pady=15)

    load_statistics()
