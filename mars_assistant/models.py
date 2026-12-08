from pydantic import BaseModel, Field


class Task(BaseModel):
    text: str = Field(description="The task description")
    completed: bool = Field(default=False)


class TaskInput(BaseModel):
    heading: str = "Tasks"
    tasks: list[Task]


class ScheduleItem(BaseModel):
    item: str
    days: list[str]
    start_time: str
    end_time: str


class EventItem(BaseModel):
    title: str
    date: str
    time: str


class CalendarInput(BaseModel):
    schedule: list[ScheduleItem] = Field(default_factory=list)
    events: list[EventItem] = Field(default_factory=list)