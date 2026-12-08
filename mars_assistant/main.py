import asyncio

from agents import Runner

from .agent import create_agent, Agent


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
    print("Assistant ready. Type 'quit' to exit.")

    while True:
        question = input("\nYou: ").strip()

        if not question:
            continue
        if question.lower() in {"quit", "exit", "stop"}:
            break

        # result = await Runner.run(agent, question)
        # print(f"\nAssistant: {result.final_output}")
        print(f"\nAssistant: {await run_question(agent, question)}")


if __name__ == "__main__":
    asyncio.run(main())