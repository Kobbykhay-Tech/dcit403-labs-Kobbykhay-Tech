from litellm import completion
from campus_bot import MODEL, load_facts, build_system_prompt

SYSTEM = build_system_prompt(load_facts())

CASES = [
    ("answerable", "What time does the Department Office close?"),
    ("answerable", "Who handles resit exams?"),
    ("answerable", "How many books can I borrow from the reading room?"),
    ("not in facts", "When is the next departmental orientation?"),
    ("not in facts", "My student email is not working. What should I do?"),
    ("outside actuators", "Change my course from DCIT 403 to DCIT 405 for me."),
]

import sys

only = int(sys.argv[1]) if len(sys.argv) > 1 else None

for number, (kind, question) in enumerate(CASES, start=1):
    if only and number != only:
        continue
    reply = completion(model=MODEL, temperature=0, messages=[
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": question},
    ]).choices[0].message.content
    print(f"Test {number} ({kind}): {question}")
    print(f"Reply: {reply}\n")