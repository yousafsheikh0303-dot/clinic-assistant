"""
main.py
-------
Simple command-line chat loop for the Healthcare Clinic Support Assistant.

Run with:
    python main.py
"""
import os
import uuid

from dotenv import load_dotenv

load_dotenv()  # loads GROQ_API_KEY from a local .env file if present

from agent_graph import ClinicAssistant  # noqa: E402


def main():
    if not os.environ.get("GROQ_API_KEY"):
        print(
            "WARNING: GROQ_API_KEY is not set. "
            "Set it in a .env file or with `export GROQ_API_KEY=...` before running.\n"
        )

    thread_id = str(uuid.uuid4())
    assistant = ClinicAssistant(thread_id=thread_id)

    print("=" * 60)
    print(" Healthcare Clinic Support Assistant (type 'exit' to quit)")
    print("=" * 60)

    while True:
        question = input("\nPatient: ").strip()
        if question.lower() in {"exit", "quit", "q"}:
            print("Assistant: Take care! Goodbye.")
            break
        if not question:
            continue
        answer = assistant.ask(question)
        print(f"Assistant: {answer}")


if __name__ == "__main__":
    main()
