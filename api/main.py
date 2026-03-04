# api/main.py
import json
import ast
import operator as op

AGENT_NAME = "CalcAgent"

# Supported operators
operators = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.Mod: op.mod
}

# Safe evaluation
def safe_eval(expr):
    try:
        tree = ast.parse(expr, mode='eval')
        return eval_(tree.body)
    except Exception as e:
        return f"Error: {str(e)}"

def eval_(node):
    if isinstance(node, ast.Num):
        return node.n
    elif isinstance(node, ast.BinOp):
        left = eval_(node.left)
        right = eval_(node.right)
        oper = operators[type(node.op)]
        return oper(left, right)
    else:
        raise TypeError(node)

# Vercel serverless handler
def handler(request):
    """request: dict with keys 'method', 'query', 'body'"""
    path = request.get("url", "")
    body = request.get("body", {})

    # Root endpoint
    if path.endswith("/main"):
        return {
            "statusCode": 200,
            "body": json.dumps({
                "message": f"{AGENT_NAME} is running! Send math expressions to /main/chat"
            })
        }

    # Chat endpoint
    if path.endswith("/main/chat"):
        text = body.get("text", "")
        if not text:
            return {
                "statusCode": 200,
                "body": json.dumps({
                    "response": "Send a math expression like '2 + 3 * 4'."
                })
            }
        result = safe_eval(text)
        return {
            "statusCode": 200,
            "body": json.dumps({
                "response": f"Result: {result}"
            })
        }

    # Fallback 404
    return {"statusCode": 404, "body": "Not Found"}