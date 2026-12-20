
import tkinter as tk
from tkinter import messagebox

from database.db_connection import create_connection

from recruiter.post_job import open_post_job
from recruiter.view_jobs import open_view_jobs
from recruiter.manage_applications import open_manage_applications


def open_recruiter_dashboard(parent, user_id, full_name):

    dashboard = tk.Toplevel(parent)
    dashboard.title("Smart Job ATS - Recruiter Dashboard")
    dashboard.geometry("1100x700")
    dashboard.minsize(950, 600)
    dashboard.configure(bg="#F1F5F9")

    # SIDEBAR
    sidebar = tk.Frame(
        dashboard,
        bg="#172554",
        width=240
    )
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(
        sidebar,
        text="SMART JOB ATS",
        font=("Arial", 19, "bold"),
        bg="#172554",
        fg="white"
    ).pack(pady=(35, 5))

    tk.Label(
        sidebar,
        text="RECRUITER PANEL",
        font=("Arial", 10),
        bg="#172554",
        fg="#93C5FD"
    ).pack(pady=(0, 35))

    # MAIN CONTENT
    content = tk.Frame(
        dashboard,
        bg="#F1F5F9"
    )
    content.pack(side="left", fill="both", expand=True)

    tk.Label(
        content,
        text="Recruiter Dashboard",
        font=("Arial", 25, "bold"),
        bg="#F1F5F9",
        fg="#172554"
    ).pack(anchor="w", padx=35, pady=(30, 5))

    tk.Label(
        content,
        text=f"Welcome back, {full_name}!",
        font=("Arial", 12),
        bg="#F1F5F9",
        fg="#64748B"
    ).pack(anchor="w", padx=35, pady=(0, 25))

    # DATABASE COUNT FUNCTION
    def get_count(query, values=None):

        connection = None
        cursor = None

        try:
            connection = create_connection()
            cursor = connection.cursor()

            cursor.execute(query, values or ())
            result = cursor.fetchone()

            return result[0] if result else 0

        except Exception as e:
            print("Recruiter Statistics Error:", e)
            return "N/A"

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    # TOTAL JOBS POSTED BY RECRUITER
    total_jobs = get_count(
        "SELECT COUNT(*) FROM jobs WHERE recruiter_id = %s",
        (user_id,)
    )

    # TOTAL APPLICATIONS RECEIVED
    total_applications = get_count(
        """
        SELECT COUNT(*)
        FROM applications a
        INNER JOIN jobs j ON a.job_id = j.job_id
        WHERE j.recruiter_id = %s
        """,
        (user_id,)
    )

    # SUMMARY CARDS
    cards_frame = tk.Frame(
        content,
        bg="#F1F5F9"
    )
    cards_frame.pack(fill="x", padx=25)

    def create_card(title, value, color):

        card = tk.Frame(
            cards_frame,
            bg="white",
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=7,
            pady=10
        )

        tk.Label(
            card,
            text=title,
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#64748B"
        ).pack(pady=(20, 8))

        tk.Label(
            card,
            text=str(value),
            font=("Arial", 25, "bold"),
            bg="white",
            fg=color
        ).pack(pady=(0, 20))

    create_card(
        "MY POSTED JOBS",
        total_jobs,
        "#2563EB"
    )

    create_card(
        "APPLICATIONS RECEIVED",
        total_applications,
        "#059669"
    )

    # SIDEBAR BUTTON FUNCTION
    def sidebar_button(text, command):

        tk.Button(
            sidebar,
            text=text,
            font=("Arial", 11, "bold"),
            bg="#172554",
            fg="white",
            activebackground="#1E40AF",
            activeforeground="white",
            relief="flat",
            anchor="w",
            padx=25,
            height=2,
            command=command
        ).pack(fill="x", pady=5)

    # SIDEBAR NAVIGATION
    sidebar_button(
        "Post New Job",
        lambda: open_post_job(dashboard, user_id)
    )

    sidebar_button(
        "View Posted Jobs",
        lambda: open_view_jobs(dashboard, user_id)
    )

    sidebar_button(
        "Manage Applications",
        lambda: open_manage_applications(dashboard, user_id)
    )

    # QUICK ACTIONS
    tk.Label(
        content,
        text="Quick Actions",
        font=("Arial", 18, "bold"),
        bg="#F1F5F9",
        fg="#172554"
    ).pack(anchor="w", padx=35, pady=(35, 15))

    actions_frame = tk.Frame(
        content,
        bg="#F1F5F9"
    )
    actions_frame.pack(fill="x", padx=30)

    def action_button(text, command):

        tk.Button(
            actions_frame,
            text=text,
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#1E40AF",
            activebackground="#DBEAFE",
            relief="flat",
            width=23,
            height=3,
            command=command
        ).pack(side="left", padx=7, pady=10)

    action_button(
        "Post New Job",
        lambda: open_post_job(dashboard, user_id)
    )

    action_button(
        "View Posted Jobs",
        lambda: open_view_jobs(dashboard, user_id)
    )

    action_button(
        "Manage Applications",
        lambda: open_manage_applications(dashboard, user_id)
    )

    # FOOTER
    tk.Label(
        content,
        text="Smart Job Recruitment & Applicant Tracking System",
        font=("Arial", 10),
        bg="#F1F5F9",
        fg="#94A3B8"
    ).pack(side="bottom", pady=20)

    # LOGOUT
    sidebar_button(
        "Logout",
        dashboard.destroy
    )

    dashboard.lift()
    dashboard.focus_force()

    return dashboard
