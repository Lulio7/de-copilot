"""Terminal chat with a Data Engineering assistant (stage 3: no database access yet).

Usage: python src/copilot/chat.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from openai import OpenAI, OpenAIError  # noqa: E402
from pydantic import BaseModel, ValidationError  # noqa: E402

from copilot.config import OPENAI_MODEL  # noqa: E402

SYSTEM_PROMPT = """You are a Data Engineering assistant.
You help with SQL (PostgreSQL), data quality and ETL pipelines.
You cannot access the user's database. If the user asks about their own data,
start your explanation by saying you cannot see it, then give the query to run.
Never invent query results. State which table or column names you are assuming.
Answer in the language of the question. Be concise."""

MAX_HISTORY = 10  # messages kept: limits context size and cost
MAX_OUTPUT_TOKENS = 2000


class Answer(BaseModel):
    explanation: str
    sql: str | None
    assumptions: list[str]


def ask(client, history, question):
    """Send the question with the recent history. Return (answer, usage)."""
    messages = history[-MAX_HISTORY:] + [{"role": "user", "content": question}]
    response = client.responses.parse(
        model=OPENAI_MODEL,
        instructions=SYSTEM_PROMPT,
        input=messages,
        text_format=Answer,
        max_output_tokens=MAX_OUTPUT_TOKENS,
    )
    answer = response.output_parsed
    if response.status == "incomplete" or answer is None:
        raise RuntimeError("The model did not return a complete answer. Try a shorter question.")
    # Only successful exchanges are remembered.
    history += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": response.output_text},
    ]
    return answer, response.usage


def main():
    client = OpenAI(timeout=60, max_retries=2)  # the SDK retries temporary errors
    history = []
    print("Data Engineering Copilot. Type 'exit' to quit.")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue
        try:
            answer, usage = ask(client, history, question)
        except (OpenAIError, ValidationError, RuntimeError) as error:
            print(f"Error: {error}")
            continue
        print(f"\nCopilot: {answer.explanation}")
        if answer.sql:
            print(f"\n{answer.sql}")
        if answer.assumptions:
            print("\nAssumptions: " + "; ".join(answer.assumptions))
        print(f"\n[tokens: {usage.input_tokens} in, {usage.output_tokens} out]")


if __name__ == "__main__":
    main()