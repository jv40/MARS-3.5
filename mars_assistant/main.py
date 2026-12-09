import asyncio

from agents import Runner

from .agent import create_agent, Agent
from .stt import record_and_transcribe
from .tts import speak

def conversational_output(text: str) -> str:
    text = text.strip()

    # Remove simple markdown wrappers and line formatting.
    text = text.replace("**", "")
    text = text.replace("__", "")
    text = text.replace("`", "")
    text = text.replace("\n", " ")
    text = text.replace("- [ ]", "")
    text = text.replace("- [x]", "")
    text = " ".join(text.split())

    return text

async def run_question(agent: Agent, question: str):
    result = await Runner.run(agent, question)

    if result.final_output and result.final_output.strip():
        return result.final_output.strip()

    for item in reversed(result.new_items):
        output = getattr(item, "output", None)
        if isinstance(output, str) and output.strip():
            return output.strip()

    return "I couldn't complete that request. Please try again."


async def main():
    agent = create_agent()
    print("Assistant ready. Type '/voice' or 'quit'.")

    while True:
        question = input("\nYou: ").strip()

        if question.lower() in {"quit", "exit", "stop"}:
            break

        if question.lower() == "/voice":
            try:
                question = await asyncio.to_thread(
                    record_and_transcribe,
                    4,
                )
            except Exception as error:
                print(f"\nAssistant: {error}")
                continue

            if not question:
                print("\nAssistant: I did not detect any speech.")
                continue

            print(f"\nYou: {question}")

            # Speak the answer if "/voice"
            if question:
                answer = await run_question(agent, question)
                print(f"\nAssistant: {answer}")
                await asyncio.to_thread(speak, answer)

        else:
            answer = await run_question(agent, question)
            print(f"\nAssistant: {answer}")


if __name__ == "__main__":
    asyncio.run(main())