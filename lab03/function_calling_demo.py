import os
import csv
import json
from dotenv import load_dotenv
from litellm import completion

load_dotenv()
MODEL = os.getenv("LLM_MODEL", "groq/openai/gpt-oss-120b")
STOCK_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "pharmacy_stock.csv")


def check_stock(item, strength=""):
    with open(STOCK_FILE, newline="") as f:
        rows = [r for r in csv.DictReader(f) if item.lower() in r["item"].lower()]
    if strength:
        rows = [r for r in rows if strength.lower() in r["strength"].lower()]
    return rows


SCHEMA = [{
    "type": "function",
    "function": {
        "name": "check_stock",
        "description": "Look up a medicine in the pharmacy stock list: quantity, price and expiry.",
        "parameters": {
            "type": "object",
            "properties": {
                "item": {"type": "string", "description": "Medicine name, e.g. paracetamol"},
                "strength": {"type": "string", "description": "Optional strength, e.g. 500mg"},
            },
            "required": ["item"],
        },
    },
}]

chat = [
    {"role": "system", "content": "You answer pharmacy stock questions using only tool results."},
    {"role": "user", "content": "How many packs of paracetamol 500mg do we have?"},
]

first = completion(model=MODEL, messages=chat, tools=SCHEMA, temperature=0).choices[0].message
print("Model asked for:", [(c.function.name, c.function.arguments) for c in first.tool_calls or []])

chat.append({"role": "assistant", "content": first.content or "",
             "tool_calls": [{"id": c.id, "type": "function",
                             "function": {"name": c.function.name, "arguments": c.function.arguments}}
                            for c in first.tool_calls or []]})
for c in first.tool_calls or []:
    result = check_stock(**json.loads(c.function.arguments))
    print("Tool returned:", result)
    chat.append({"role": "tool", "tool_call_id": c.id, "content": json.dumps(result)})

final = completion(model=MODEL, messages=chat, tools=SCHEMA, temperature=0).choices[0].message
print("Answer:", final.content)