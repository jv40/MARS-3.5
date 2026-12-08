import os
from dotenv import load_dotenv

os.environ["OPENAI_AGENTS_DISABLE_TRACING"] = "1"

from agents import (
    Agent,
    AsyncOpenAI,
    OpenAIChatCompletionsModel,
    ModelSettings,
    Runner,
    set_tracing_disabled,
)

set_tracing_disabled(True)

from .tools import TOOLS
from .config import TASK_FILE, CALENDAR_FILE, BASE_DIR

load_dotenv(BASE_DIR / ".env", override=False)

OPENROUTER_URL = "https://openrouter.ai/api/v1"
OPENROUTER_MODEL = "nvidia/nemotron-3.5-lightning:free"

def create_local_model():
    client = AsyncOpenAI(
        base_url="http://localhost:11434/v1",
        api_key="ollama",
        timeout=15,
    )

    return OpenAIChatCompletionsModel(
        model="qwen2.5:1.5b",
        openai_client=client,
    )

def create_large_model():
    api_key = os.environ.get("OPENROUTER_API_KEY")

    if not api_key:
        raise RuntimeError(
            "OPENROUTER_API_KEY is missing from the environment or "
            f"{BASE_DIR / '.env'}"
        )

    client = AsyncOpenAI(
        base_url=OPENROUTER_URL,
        api_key=api_key,
        timeout=15,
    )

    return OpenAIChatCompletionsModel(
        model=OPENROUTER_MODEL,
        openai_client=client,
    )

def create_agent() -> Agent:
    if not TASK_FILE.exists():
        TASK_FILE.write_text("# Tasks\n", encoding="utf-8")

    if not CALENDAR_FILE.exists():
        CALENDAR_FILE.write_text(
            '{"schedule":[],"events":[]}\n',
            encoding="utf-8",
        )

    return Agent(
        name="TaskAndCalendarManager",
        # instructions=(
        #     "Use read_tasks for task questions and changes. "
        #     "Use read_calendar and get_today for calendar questions. "
        #     "Use add_tasks_json to add tasks. "
        #     "Use complete_task to complete tasks. "
        #     "Use add_calendar_items to add calendar entries. "
        #     "Preserve existing calendar entries. "
        #     "If unable to access a tool/complete a task say this."
        #     "Reply briefly in one short sentence."
        # ),
        instructions=(
            "You manage tasks and a calendar. "
            "For any question about a class, event, schedule, today, "
            "tomorrow, or a weekday, call get_today and read_calendar. "
            "Use get_today when the request includes today or tomorrow. "
            "Read calendar.json from read_calendar to determine matching "
            "schedule days and event dates. "
            "Use read_tasks for task questions and changes. "
            "Use add_tasks_json for adding tasks. "
            "Use complete_task for completing tasks. "
            "Use add_calendar_items for calendar changes. "
            "Never answer a calendar question from memory. "
        ),
        # model=create_local_model(),
        model=create_large_model(),
        model_settings=ModelSettings(
            temperature=0,
            max_tokens=80,
        ),
        tools=TOOLS,
    )