import os
from dotenv import load_dotenv
from litellm import completion

load_dotenv()
MODEL = os.getenv("LLM_MODEL")

BUDGET = ("I have GHS 1,200. I want 4 bags of rice at GHS 185 each and "
          "3 gallons of oil at GHS 95 each. How much will I have left?")

QUESTIONS = [BUDGET] * 3 + [
    "What is the capital of the Oti Region of Ghana?",
    "Who designed the flag of Ghana?",
]


def ask(question):
    reply = completion(model=MODEL, messages=[{"role": "user", "content": question}])
    return reply.choices[0].message.content


if __name__ == "__main__":
    for i, q in enumerate(QUESTIONS, start=1):
        print(f"--- Question {i}: {q}")
        print(ask(q))
        print()