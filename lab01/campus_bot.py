import os
from dotenv import load_dotenv
from litellm import completion

load_dotenv()
MODEL = os.getenv("LLM_MODEL", "groq/openai/gpt-oss-20b")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_facts():
    with open(os.path.join(BASE_DIR, "facts.md")) as f:
        return f.read()


def build_system_prompt(facts):
    return f"""You are the Campus Info Bot for new Computer Science students.

PERFORMANCE RULES
1. Use only the facts listed below. Do not guess anything about the campus.
2. If the facts do not answer the question, say so. If a listed office deals with
   that topic, send the student there; if not, send them to the Department Office.
3. Answer in three sentences or fewer.
4. Read earlier messages to understand follow-up questions.
5. Never assume hours or availability for a person or office unless the facts state them.

WHAT YOU CAN AND CANNOT DO
- You can only write replies.
- You cannot register students, book meetings, change records or send messages.
  If asked to do any of these, say you cannot and name who can.

DEPARTMENT FACTS
{facts}"""


def main():
    conversation = [{"role": "system", "content": build_system_prompt(load_facts())}]
    print("Campus Info Bot (type 'quit' to stop)\n")
    while True:
        question = input("Student: ").strip()
        if question.lower() == "quit":
            print("Bot: Goodbye and good luck this semester!")
            break
        if not question:
            continue
        conversation.append({"role": "user", "content": question})
        try:
            result = completion(model=MODEL, messages=conversation, temperature=0)
            answer = result.choices[0].message.content or ""
            conversation.append({"role": "assistant", "content": answer})
        except Exception as err:
            conversation.pop()
            answer = f"(Could not reach the model: {err})"
        print(f"Bot: {answer}\n")


if __name__ == "__main__":
    main()