import os
import sys
import json
import time
import asyncio
from datetime import datetime
from dotenv import load_dotenv
from litellm import acompletion
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()
MODEL = os.getenv("LLM_MODEL", "groq/openai/gpt-oss-120b")
FOLDER = os.path.dirname(os.path.abspath(__file__))
CALL_LOG = os.path.join(FOLDER, "evidence", "tool_calls.jsonl")
SERVER = StdioServerParameters(command=sys.executable, args=[os.path.join(FOLDER, "server.py")])
STEP_LIMIT = 6

ROLE = ("You are the stock assistant for a community pharmacy. For every question about a "
        "medicine's stock, price or expiry, call a tool first; never answer from memory and never "
        "say you lack information without checking. Answer only from what the tools return. "
        "Never invent quantities, prices or dates. Be brief.")


def as_text(result):
    if getattr(result, "structuredContent", None):
        return json.dumps(result.structuredContent)
    return "\n".join(getattr(part, "text", "") for part in result.content)


def record(question, tool, args, text, ms):
    os.makedirs(os.path.dirname(CALL_LOG), exist_ok=True)
    with open(CALL_LOG, "a") as f:
        f.write(json.dumps({"timestamp": datetime.now().isoformat(timespec="seconds"),
                            "question": question, "tool": tool, "args": args,
                            "result_summary": text[:200], "duration_ms": ms}) + "\n")


async def answer(session, tool_specs, question):
    chat = [{"role": "system", "content": ROLE}, {"role": "user", "content": question}]
    for _ in range(STEP_LIMIT):
        msg = (await acompletion(model=MODEL, messages=chat, tools=tool_specs, temperature=0)).choices[0].message
        if not msg.tool_calls:
            return msg.content
        chat.append({"role": "assistant", "content": msg.content or "",
                     "tool_calls": [{"id": c.id, "type": "function",
                                     "function": {"name": c.function.name, "arguments": c.function.arguments}}
                                    for c in msg.tool_calls]})
        for c in msg.tool_calls:
            args = json.loads(c.function.arguments or "{}")
            print(f"   calls {c.function.name}({args})")
            started = time.perf_counter()
            result = await session.call_tool(c.function.name, args)
            text = as_text(result)
            record(question, c.function.name, args, text, round((time.perf_counter() - started) * 1000))
            chat.append({"role": "tool", "tool_call_id": c.id, "content": text})
    return "Stopped after reaching the step limit."


async def main(questions):
    async with stdio_client(SERVER) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            print("Tools found on the server:", [t.name for t in tools])
            specs = [{"type": "function", "function": {"name": t.name, "description": t.description,
                                                         "parameters": t.inputSchema}} for t in tools]
            for q in questions:
                print(f"\nQuestion: {q}")
                print("Answer:", await answer(session, specs, q))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:] or ["How many packs of paracetamol 500mg do we have?"]))