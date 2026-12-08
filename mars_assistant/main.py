import asyncio

from agents import Runner

from .agent import create_agent


async def run_question(question: str):
    agent = create_agent()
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
    print("Assistant ready. Type 'quit' to exit.")

    while True:
        question = input("\nYou: ").strip()

        if not question:
            continue
        if question.lower() in {"quit", "exit", "stop"}:
            break

        result = await Runner.run(agent, question)
        print(f"\nAssistant: {result.final_output}")


if __name__ == "__main__":
    asyncio.run(main())