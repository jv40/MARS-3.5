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
# OPENROUTER_MODEL = "nvidia/nemotron-3.5-lightning:free"
OPENROUTER_MODEL = "nvidia/nemotron-3-ultra-550b-a55b:free"

AGENTS_FILE = BASE_DIR / "AGENTS.md"


def load_agent_instructions() -> str:
    if not AGENTS_FILE.exists():
        return ""

    return AGENTS_FILE.read_text(encoding="utf-8")

def create_local_model():
    client = AsyncOpenAI(
        base_url="http://localhost:11434/v1",
        api_key="ollama",
        timeout=20,
    )

    return OpenAIChatCompletionsModel(
        model="qwen3:4b",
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
        name="Mars",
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
            "You are Mars, a personal task and calendar assistant.\n"
            "\n"
            "Tool rules:\n"
            "- Use read_tasks before answering or changing task information.\n"
            "- Use add_tasks_json to add tasks.\n"
            "- Use complete_task to complete tasks.\n"
            "- Use get_today and read_calendar for calendar questions.\n"
            "- Use add_calendar_items to change the calendar.\n"
            "- Never invent calendar or task data.\n"
            "- Never answer from memory when tools can supply the answer.\n"
            "\n"
            "Response rules:\n"
            "- When asked how many tasks exist, report the count clearly.\n"
            "- Do not list every task unless the user asks for the task list.\n"
            "- For a calendar question, report only matching events or schedule "
            "items for the requested date.\n"
            "- If no item matches, say that nothing is scheduled.\n"
            "- Use plain conversational text only.\n"
            "- Do not use Markdown, headings, lists, JSON, or code blocks.\n"
            "- Keep the final answer to one or two sentences.\n"
            "- Use the repository style guidance below:\n"
            f"{load_agent_instructions()}"
        ),
        # model=create_local_model(),
        model=create_large_model(),
        model_settings=ModelSettings(
            temperature=0,
            max_tokens=140,
        ),
        tools=TOOLS,
    )