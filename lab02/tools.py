import ast
import operator
import requests

ALLOWED = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
}


def _walk(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in ALLOWED:
        return ALLOWED[type(node.op)](_walk(node.left), _walk(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in ALLOWED:
        return ALLOWED[type(node.op)](_walk(node.operand))
    raise ValueError("only numbers and + - * / are allowed")


def calculator(expression: str) -> str:
    try:
        tree = ast.parse(expression.replace(",", ""), mode="eval")
        return str(_walk(tree.body))
    except Exception as err:
        return f"Error: {err}"


def wiki_lookup(title: str) -> str:
    page = title.strip().replace(" ", "_")
    resp = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{page}",
                        headers={"User-Agent": "DCIT403-student-lab"}, timeout=10)
    if resp.status_code != 200:
        return f"No Wikipedia page found for '{title}'."
    return resp.json().get("extract", "")[:800]


if __name__ == "__main__":
    print(calculator("4*185 + 3*95"))
    print(calculator("1,200 - 1025"))
    print(calculator("__import__('os').system('ls')"))
    print(wiki_lookup("Oti Region")[:200])
    print(wiki_lookup("Not A Real Page At All 987"))