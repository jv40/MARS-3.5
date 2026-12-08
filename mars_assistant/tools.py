import json
from datetime import date, timedelta
import calendar

from agents import function_tool

from .config import TASK_FILE, CALENDAR_FILE
from .models import TaskInput, CalendarInput


def format_task_question(text: str, completed: bool = False) -> str:
    return json.dumps(
        {
            "heading": "Tasks",
            "tasks": [
                {
                    "text": text.strip(),
                    "completed": completed,
                }
            ],
        },
        ensure_ascii=False,
    )


@function_tool
def read_tasks() -> str:
    """Read mars_tasks.md."""
    if not TASK_FILE.exists():
        return "# Tasks\n"

    return TASK_FILE.read_text(encoding="utf-8")


@function_tool
def add_tasks_json(task_input: str) -> str:
    """Add a task using JSON or plain text."""
    try:
        parsed = TaskInput.model_validate_json(task_input)
    except Exception:
        parsed = TaskInput.model_validate_json(
            format_task_question(task_input)
        )

    if not TASK_FILE.exists():
        TASK_FILE.write_text("# Tasks\n", encoding="utf-8")

    lines = TASK_FILE.read_text(encoding="utf-8").splitlines()
    added = 0

    for task in parsed.tasks:
        text = task.text.strip()
        if not text:
            continue

        task_line = f"- [{'x' if task.completed else ' '}] {text}"

        if task_line.lower() not in [line.lower() for line in lines]:
            lines.append(task_line)
            added += 1

    TASK_FILE.write_text(
        "\n".join(lines).rstrip() + "\n",
        encoding="utf-8",
    )

    return f"Added {added} task(s)." if added else "Task already exists."


@function_tool
def complete_task(task_text: str) -> str:
    """Mark an incomplete task matching task_text as complete."""
    if not TASK_FILE.exists():
        return "The task file does not exist."

    lines = TASK_FILE.read_text(encoding="utf-8").splitlines()

    for index, line in enumerate(lines):
        if task_text.lower() in line.lower() and line.startswith("- [ ]"):
            lines[index] = line.replace("- [ ]", "- [x]", 1)
            TASK_FILE.write_text(
                "\n".join(lines).rstrip() + "\n",
                encoding="utf-8",
            )
            return f"Marked '{task_text}' as complete."

    return f"No incomplete task matching '{task_text}' was found."


def read_calendar_data() -> dict:
    if not CALENDAR_FILE.exists():
        return {"schedule": [], "events": []}

    data = json.loads(CALENDAR_FILE.read_text(encoding="utf-8"))

    return {
        "schedule": data.get("schedule", []),
        "events": data.get("events", []),
    }


@function_tool
def read_calendar() -> str:
    """Read the schedule and events as a concise text summary."""
    data = read_calendar_data()
    lines = []

    if data["schedule"]:
        lines.append("Schedule:")

        for item in data["schedule"]:
            days = ", ".join(item["days"])
            lines.append(
                f"- {item['item']}: {days}, "
                f"{item['start_time']} to {item['end_time']}"
            )

    if data["events"]:
        lines.append("Events:")

        for event in data["events"]:
            lines.append(
                f"- {event['title']}: "
                f"{event['date']} at {event['time']}"
            )

    if not lines:
        return "The calendar is empty."

    return "\n".join(lines)


@function_tool
def get_today() -> str:
    """Get the current date and weekday.
    Call this before resolving today or tomorrow."""
    today = date.today()
    return f"{today.isoformat()} ({today.strftime('%A')})"


@function_tool
def add_calendar_items(calendar_json: str) -> str:
    """Add schedule items and/or events supplied as JSON."""
    try:
        calendar = CalendarInput.model_validate_json(calendar_json)
    except Exception as error:
        return f"Invalid calendar JSON: {error}"

    data = read_calendar_data()
    added_schedule = 0
    added_events = 0

    for schedule_item in calendar.schedule:
        schedule_dict = schedule_item.model_dump()

        if schedule_dict not in data["schedule"]:
            data["schedule"].append(schedule_dict)
            added_schedule += 1

    for event in calendar.events:
        event_dict = event.model_dump()

        if event_dict not in data["events"]:
            data["events"].append(event_dict)
            added_events += 1

    CALENDAR_FILE.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    return (
        f"Added {added_schedule} schedule item(s) "
        f"and {added_events} event(s)."
    )


TOOLS = [
    read_tasks,
    add_tasks_json,
    complete_task,
    read_calendar,
    get_today,
    add_calendar_items,
]