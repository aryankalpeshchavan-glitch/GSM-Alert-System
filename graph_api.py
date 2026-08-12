"""
Thin wrapper around Microsoft Graph REST calls.

Pulls tasks from Microsoft To Do (which is what Teams/Outlook assignments
and personal tasks surface through) and buckets them into 'due today' and
'due tomorrow'.
"""

import datetime
import requests

GRAPH_ROOT = "https://graph.microsoft.com/v1.0"


def _get(url: str, access_token: str) -> dict:
    resp = requests.get(
        url,
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


def get_pending_assignments(access_token: str):
    """
    Returns (due_today: list[str], due_tomorrow: list[str])
    Each entry is a task title, optionally prefixed with its list/course name.
    """
    today = datetime.date.today()
    tomorrow = today + datetime.timedelta(days=1)

    due_today, due_tomorrow = [], []

    lists_resp = _get(f"{GRAPH_ROOT}/me/todo/lists", access_token)
    for todo_list in lists_resp.get("value", []):
        list_id = todo_list["id"]
        list_name = todo_list.get("displayName", "Tasks")

        tasks_resp = _get(
            f"{GRAPH_ROOT}/me/todo/lists/{list_id}/tasks"
            f"?$filter=status ne 'completed'",
            access_token,
        )

        for task in tasks_resp.get("value", []):
            due = task.get("dueDateTime")
            if not due:
                continue
            due_date = datetime.date.fromisoformat(due["dateTime"][:10])
            title = f"{task['title']} ({list_name})"

            if due_date == today:
                due_today.append(title)
            elif due_date == tomorrow:
                due_tomorrow.append(title)

    return due_today, due_tomorrow
