import re
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, Any, Callable

app = FastAPI(title="Smart Command AI")

class Command(BaseModel):
    text: str
    context: Dict[str, Any] = {}

def tool_math(text: str, ctx: Dict[str, Any]) -> str:
    m = re.search(r"(-?\d+(\.\d+)?)\s*([+\-*/])\s*(-?\d+(\.\d+)?)", text)
    if not m:
        return "Tell me the math like: 12 * 4"
    a, op, b = float(m.group(1)), m.group(3), float(m.group(4))
    return str({"+": a+b, "-": a-b, "*": a*b, "/": a/b}[op])

def tool_help(text: str, ctx: Dict[str, Any]) -> str:
    return "Try: '12 * 4' or 'note: buy milk'"

def tool_notes(text: str, ctx: Dict[str, Any]) -> str:
    store = ctx.setdefault("notes", [])
    note = text.split("note", 1)[-1].strip(": ").strip()
    store.append(note)
    return f"Saved note: {note}"

TOOLS: Dict[str, Callable[[str, Dict[str, Any]], str]] = {
    "math": tool_math,
    "notes": tool_notes,
    "help": tool_help,
}

def route(text: str) -> str:
    t = text.lower().strip()
    if re.search(r"\d+\s*[+\-*/]\s*\d+", t):
        return "math"
    if t.startswith("note") or "save note" in t:
        return "notes"
    return "help"

@app.post("/run")
def run(cmd: Command):
    tool_name = route(cmd.text)
    result = TOOLS[tool_name](cmd.text, cmd.context)
    return {"tool": tool_name, "result": result, "context": cmd.context}