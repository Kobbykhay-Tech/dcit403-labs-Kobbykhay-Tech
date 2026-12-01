import os
import re
import sys
import json
import time
from dotenv import load_dotenv
from litellm import completion
from litellm.exceptions import BadRequestError
from tools import calculator, wiki_lookup

load_dotenv()
MODEL = os.getenv("LLM_MODEL", "groq/openai/gpt-oss-120b")
TRACE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "evidence")
MAX_STEPS = 6

ACTIONS = {"calculator": calculator, "wiki_lookup": wiki_lookup}

INSTRUCTIONS = """You help a Makola Market trader with sums and quick facts.

You cannot call functions. Write your next move as plain text and the program will carry it out.

Actions you may choose:
  calculator  - works out arithmetic such as 4*185 + 3*95
  wiki_lookup - returns a short Wikipedia summary for a page title such as Oti Region
  finish      - gives your final answer to the trader

Every reply must be exactly three lines:
Thought: <what you are thinking>
Action: <calculator, wiki_lookup or finish>
Action Input: <the input, or your final answer when the action is finish>

Do all arithmetic with the calculator, never in your head.
Do not write Observation lines; the program supplies them."""

EXAMPLE = [
    {"role": "user", "content": "What is 9 * 6?"},
    {"role": "assistant", "content": "Thought: I should multiply 9 by 6.\nAction: calculator\nAction Input: 9 * 6"},
    {"role": "user", "content": "Observation: 54"},
    {"role": "assistant", "content": "Thought: I now know the answer.\nAction: finish\nAction Input: 9 * 6 = 54."},
]

BAD_FORMAT = ("Your reply was not in the required format. Reply with three lines: "
              "Thought: ..., Action: calculator | wiki_lookup | finish, Action Input: ...")
BAD_ANSWER = "Your final answer was blank or unreadable. Give the answer again as a clear sentence."
STEP_PATTERN = re.compile(r"Action:\s*(\w+)\s*\nAction Input:\s*(.*)", re.DOTALL)
CUT_PATTERN = re.compile(r"Thought:|Observation:|\nAction:")


def keep_first_step(reply):
    pos = reply.find("Action Input:")
    if pos == -1:
        return reply
    rest = pos + len("Action Input:")
    hit = CUT_PATTERN.search(reply[rest:])
    return reply[:rest + hit.start()].rstrip() if hit else reply


def read_action(reply):
    first = re.search(r"^Action:", reply, re.M)
    match = STEP_PATTERN.search(reply)
    if not match or (first and match.start() != first.start()):
        return None, None
    return match.group(1).strip(), match.group(2).strip()


def unreadable(answer):
    letters = re.sub(r"\s", "", answer)
    if not letters or len(re.findall(r"[A-Za-z0-9]{2,}", answer)) < 3:
        return True
    return len(re.findall(r"[A-Za-z0-9]", letters)) / len(letters) < 0.6


def salvage_tool_call(error):
    text = str(error)
    start = text.find('{"error"')
    if start == -1:
        return None
    try:
        payload, _ = json.JSONDecoder().raw_decode(text[start:])
        generated = payload["error"].get("failed_generation", "")
    except Exception:
        return None
    try:
        call = json.loads(generated)
        args = call.get("arguments", {})
        value = next(iter(args.values()), "") if isinstance(args, dict) else args
        return f"Thought: (rebuilt from a function call)\nAction: {call['name']}\nAction Input: {value}"
    except Exception:
        return generated or None


def think(history):
    try:
        out = completion(model=MODEL, messages=history, stop=["Observation:"])
        return out.choices[0].message.content or ""
    except BadRequestError as err:
        salvaged = salvage_tool_call(err)
        if salvaged:
            return salvaged
        raise


def act(name, value):
    try:
        return ACTIONS[name](value)
    except Exception as err:
        return f"Error: the tool failed ({err})"


def solve(question, trace_name=None):
    history = [{"role": "system", "content": INSTRUCTIONS}] + EXAMPLE + [{"role": "user", "content": question}]
    log = [f"Question: {question}", f"Model: {MODEL}", ""]
    final = None
    for step in range(1, MAX_STEPS + 1):
        reply = keep_first_step(think(history).strip())
        log += [f"=== Step {step} ===", reply]
        history.append({"role": "assistant", "content": reply})
        name, value = read_action(reply)
        if name is None:
            observation = BAD_FORMAT
        elif name == "finish":
            if unreadable(value):
                observation = BAD_ANSWER
            else:
                final = value
                log.append(f"\nFinal answer: {final}")
                break
        elif name in ACTIONS:
            observation = act(name, value)
        else:
            observation = f"'{name}' is not an action. Choose calculator, wiki_lookup or finish."
        log.append(f"Observation: {observation}")
        history.append({"role": "user", "content": f"Observation: {observation}"})
        time.sleep(1)
    else:
        log.append(f"\nGave up after {MAX_STEPS} steps without a final answer.")
    text = "\n".join(log)
    print(text, "\n" + "-" * 60)
    if trace_name:
        os.makedirs(TRACE_DIR, exist_ok=True)
        with open(os.path.join(TRACE_DIR, trace_name), "w") as f:
            f.write(text + "\n")
    return final


TEST_QUESTIONS = [
    "I have GHS 1,200. I want 4 bags of rice at GHS 185 each and 3 gallons of oil at GHS 95 each. How much will I have left?",
    "What is the capital of the Oti Region, and what do 30 tubers of yam cost at GHS 12 each?",
    "Look up the Wikipedia page for the Ama Serwaa Tilapia Cooperative of Kpong.",
    "Which region is Dambai the capital of? If I sell 15 crates of tomatoes at GHS 210 each, what do I earn?",
    "Greet me in Ga, please.",
    "yam 30 at 12, tomato 15 at 210, how much altogether??",
]


if __name__ == "__main__":
    picks = [int(a) for a in sys.argv[1:]] or range(1, len(TEST_QUESTIONS) + 1)
    for n in picks:
        solve(TEST_QUESTIONS[n - 1], trace_name=f"trace_{n}.txt")
        time.sleep(3)