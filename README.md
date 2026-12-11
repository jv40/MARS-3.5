# MARS 7

MARS 7 is an AI assistant that helps keep track of your tasks and calendar. It reads and edits MarkDown and JSON files to organize all of your responsibilities.

___

## Usage Setup
**IMPORTANT NOTE**
You can either choose to run the agent with a local model or using a model hosted on a cloud platform. This implementation is done using one of OpenRouter's free models. Make sure the model is tool-capable.

After cloning the repo, create a .env file with *your specific* API key.

1. Clone the repo
2. Install *pixi*
    - **Mac/Linux:** `curl -fsSL https://pixi.sh/install.sh | sh`
    - **Windows:** `powershell -ExecutionPolicy Bypass -c "irm -useb https://pixi.sh/install.ps1 | iex"`
3. `pixi install`
4. `pixi install -e extras`
5. `pixi run python run_mars.py`

___

## Future Improvements
- Ensure type-hinting and proper docstrings for codebase.
- Optimize for quicker response generation.
- Create a `clear_tasks` and `clear_calendar` function.
- Add 'open_wake_word' functionality to allow for continuous running.
- Tweak AGENTS.md to provide desired response sentiment.
- Modify `stt` module to wait for end of sentence instead of listening for a specific number of seconds.
- Modify AGENTS.md to allow user to add user data as necessary context for response generation.
- Google Calendar integration.
- Obsidian integration.
- Implement RAG.
- Add study buddy capabilities.
- Allow for in different languages.