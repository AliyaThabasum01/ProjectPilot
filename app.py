
import streamlit as st
import pandas as pd
import plotly.express as px
import uuid
from datetime import date, timedelta

st.set_page_config(
    page_title="ProjectPilot",
    page_icon="🚀",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #0b1020;
    color: #f1f5f9;
}
[data-testid="stSidebar"] {
    background: #111827;
}
div[data-testid="stMetric"] {
    background: #151e32;
    border: 1px solid #26334d;
    padding: 16px;
    border-radius: 14px;
}
h1, h2, h3 {
    color: #f8fafc;
}
</style>
""", unsafe_allow_html=True)

if "projects" not in st.session_state:
    st.session_state.projects = []

if "tasks" not in st.session_state:
    st.session_state.tasks = []

projects = st.session_state.projects
tasks = st.session_state.tasks

st.sidebar.title("🚀 ProjectPilot")
st.sidebar.caption("Your productivity command center")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "My Projects",
        "Create Project",
        "Task Manager",
        "Analytics"
    ]
)

def project_name(project_id):
    for project in projects:
        if project["id"] == project_id:
            return project["name"]
    return "Unknown Project"

if page == "Dashboard":
    st.title("Welcome to ProjectPilot 👋")
    st.caption("Plan. Execute. Achieve.")

    completed = sum(1 for t in tasks if t["status"] == "Completed")
    pending = sum(1 for t in tasks if t["status"] != "Completed")

    a, b, c, d = st.columns(4)
    a.metric("Projects", len(projects))
    b.metric("Total Tasks", len(tasks))
    c.metric("Completed", completed)
    d.metric("Pending", pending)

    st.divider()
    st.subheader("Project Overview")

    if projects:
        for project in projects:
            project_tasks = [
                t for t in tasks if t["project_id"] == project["id"]
            ]
            done = sum(
                1 for t in project_tasks if t["status"] == "Completed"
            )
            progress = done / len(project_tasks) if project_tasks else 0

            st.write(f"**{project['name']}**")
            st.progress(progress)
            st.caption(
                f"{done}/{len(project_tasks)} tasks completed · "
                f"Deadline: {project['deadline']}"
            )
    else:
        st.info("Create your first project to get started!")

    st.divider()
    st.subheader("Recent Tasks")

    if tasks:
        for task in tasks[-5:][::-1]:
            st.write(
                f"• **{task['title']}** — {task['status']} "
                f"({task['priority']})"
            )
    else:
        st.info("No tasks added yet.")

elif page == "Create Project":
    st.title("➕ Create New Project")

    with st.form("project_form"):
        name = st.text_input("Project Name")
        description = st.text_area("Project Description")
        deadline = st.date_input(
            "Project Deadline",
            value=date.today() + timedelta(days=7)
        )
        category = st.selectbox(
            "Category",
            ["Personal", "Academic", "Work", "Development", "Other"]
        )

        submitted = st.form_submit_button(
            "Create Project",
            type="primary"
        )

        if submitted:
            if name.strip():
                projects.append({
                    "id": str(uuid.uuid4()),
                    "name": name.strip(),
                    "description": description,
                    "deadline": str(deadline),
                    "category": category
                })
                st.success("Project created successfully!")
                st.rerun()
            else:
                st.error("Please enter a project name.")

elif page == "My Projects":
    st.title("📁 My Projects")

    if not projects:
        st.info("No projects available. Create one first.")
    else:
        for project in projects:
            with st.container(border=True):
                st.subheader(project["name"])
                st.write(project["description"] or "No description")
                st.caption(
                    f"{project['category']} · "
                    f"Deadline: {project['deadline']}"
                )

                project_tasks = [
                    t for t in tasks if t["project_id"] == project["id"]
                ]
                done = sum(
                    1 for t in project_tasks if t["status"] == "Completed"
                )
                progress = done / len(project_tasks) if project_tasks else 0

                st.progress(progress)
                st.caption(
                    f"{done} of {len(project_tasks)} tasks completed"
                )

                if st.button(
                    "Delete Project",
                    key=f"delete_project_{project['id']}"
                ):
                    st.session_state.projects = [
                        p for p in projects if p["id"] != project["id"]
                    ]
                    st.session_state.tasks = [
                        t for t in tasks if t["project_id"] != project["id"]
                    ]
                    st.rerun()

elif page == "Task Manager":
    st.title("✅ Task Manager")

    if not projects:
        st.warning("Create a project before adding tasks.")
    else:
        project_options = {
            p["name"]: p["id"] for p in projects
        }

        with st.form("task_form"):
            task_title = st.text_input("Task Title")
            selected_project = st.selectbox(
                "Select Project",
                list(project_options.keys())
            )
            priority = st.selectbox(
                "Priority",
                ["Low", "Medium", "High", "Urgent"]
            )
            due_date = st.date_input("Due Date", date.today())
            submitted = st.form_submit_button("Add Task")

            if submitted:
                if task_title.strip():
                    tasks.append({
                        "id": str(uuid.uuid4()),
                        "title": task_title.strip(),
                        "project_id": project_options[selected_project],
                        "priority": priority,
                        "due_date": str(due_date),
                        "status": "To Do"
                    })
                    st.success("Task added!")
                    st.rerun()
                else:
                    st.error("Enter a task title.")

        st.divider()
        st.subheader("Manage Tasks")

        status_filter = st.selectbox(
            "Filter by status",
            ["All", "To Do", "In Progress", "Completed"]
        )

        for task in tasks:
            if status_filter != "All" and task["status"] != status_filter:
                continue

            with st.container(border=True):
                st.write(f"**{task['title']}**")
                st.caption(
                    f"Project: {project_name(task['project_id'])} · "
                    f"Priority: {task['priority']} · "
                    f"Due: {task['due_date']}"
                )

                col1, col2 = st.columns([3, 1])

                new_status = col1.selectbox(
                    "Task status",
                    ["To Do", "In Progress", "Completed"],
                    index=["To Do", "In Progress", "Completed"].index(
                        task["status"]
                    ),
                    key=f"status_{task['id']}"
                )

                if new_status != task["status"]:
                    task["status"] = new_status
                    st.rerun()

                if col2.button("Delete", key=f"delete_{task['id']}"):
                    st.session_state.tasks = [
                        t for t in tasks if t["id"] != task["id"]
                    ]
                    st.rerun()

elif page == "Analytics":
    st.title("📊 Project Analytics")

    if not tasks:
        st.info("Add tasks to see your analytics.")
    else:
        df = pd.DataFrame([
            {
                "Task": t["title"],
                "Status": t["status"],
                "Priority": t["priority"],
                "Project": project_name(t["project_id"])
            }
            for t in tasks
        ])

        completed = sum(df["Status"] == "Completed")
        completion_rate = completed / len(df) * 100

        a, b, c = st.columns(3)
        a.metric("Total Tasks", len(df))
        b.metric("Completed Tasks", completed)
        c.metric("Completion Rate", f"{completion_rate:.1f}%")

        st.subheader("Tasks by Status")
        status_counts = df["Status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]

        fig = px.pie(
            status_counts,
            names="Status",
            values="Count",
            hole=0.55,
            title="Task Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Tasks by Priority")
        priority_counts = df["Priority"].value_counts().reset_index()
        priority_counts.columns = ["Priority", "Count"]

        fig2 = px.bar(
            priority_counts,
            x="Priority",
            y="Count",
            title="Priority Breakdown"
        )
        st.plotly_chart(fig2, use_container_width=True)

        st.subheader("Task Report")
        st.dataframe(df, use_container_width=True)

        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "📥 Download Task Report",
            csv,
            file_name="projectpilot_report.csv",
            mime="text/csv"
        )

st.sidebar.divider()
st.sidebar.caption("ProjectPilot · Make progress visible.")
