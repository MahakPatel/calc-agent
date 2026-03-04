from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
import asyncio
import ast
import operator as op

app = FastAPI()

AGENT_NAME = "CalcAgent"

# Supported operators for safe eval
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

@app.get("/")
async def root():
    return {"message": f"{AGENT_NAME} is running!"}

# Chat endpoint
@app.post("/chat")
async def chat(message: dict):
    text = message.get("text", "").strip()
    if not text:
        return {"response": "Send a math expression like '2 + 3 * 4'."}
    result = safe_eval(text)
    return {"response": f"Result: {result}"}

# Streaming WebSocket
@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            msg = await ws.receive_text()
            result = safe_eval(msg)
            response = f"Result: {result}"
            for ch in response:
                await ws.send_text(ch)
                await asyncio.sleep(0.05)
            await ws.send_text("\n")
    except WebSocketDisconnect:
        print("Client disconnected")