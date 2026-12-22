"""
simple-agent.py — A complete, runnable Claude agent example.

This agent can answer factual questions and do math.
Run it: python simple-agent.py "What is 2 to the power of 32?"

Requirements:
    pip install anthropic
    export ANTHROPIC_API_KEY=sk-ant-...
"""

import ast
import json
import math
import operator
import os
import sys
import anthropic

# Default model; override with the CLAUDE_MODEL environment variable.
MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5")  # one place to change the model
MAX_TURNS = 10  # an agent loop always has a hard stop

# ============================================================
# TOOL DEFINITIONS
# ============================================================

TOOLS = [
    {
        "name": "calculate",
        "description": """Evaluates a math expression and returns the numeric result.
        Use this for any arithmetic, algebra, or mathematical computation.
        Examples: '2 ** 32', '(100 * 1.07) ** 5', 'sum(1, 2, 3, 4, 5)'
        Do NOT use for string operations or non-math expressions.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "A math expression, such as sqrt(2) * pi"
                }
            },
            "required": ["expression"]
        }
    },
    {
        "name": "count_words",
        "description": """Counts the number of words in a given text string.
        Use when asked how many words are in a passage.""",
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "The text to count words in"
                }
            },
            "required": ["text"]
        }
    }
]

# ============================================================
# TOOL IMPLEMENTATIONS
# ============================================================

_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow, ast.USub: operator.neg,
}

def _evaluate(node):
    """Walk the parsed expression. Only numbers and the operators above are allowed."""
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        left, right = _evaluate(node.left), _evaluate(node.right)
        if isinstance(node.op, ast.Pow) and (abs(right) > 1000 or abs(left) > 10**6):
            raise ValueError("power too large")
        return _OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_evaluate(node.operand))
    if isinstance(node, ast.Name) and node.id in ("pi", "e", "tau"):
        return getattr(math, node.id)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _FUNCTIONS:
        return _FUNCTIONS[node.func.id](*[_evaluate(a) for a in node.args])
    raise ValueError("only numbers, math functions and + - * / // % ** are allowed")


_FUNCTIONS = {k: v for k, v in vars(math).items() if callable(v) and k not in ("factorial", "perm", "comb", "prod")}
_FUNCTIONS.update(abs=abs, round=round, min=min, max=max, sum=lambda *a: sum(a))


def calculate(expression: str) -> str:
    """Evaluates a math expression without eval()."""
    try:
        return str(_evaluate(ast.parse(expression, mode="eval").body))
    except Exception as e:
        return f"Error evaluating '{expression}': {e}"


def count_words(text: str) -> str:
    """Counts words in text."""
    count = len(text.split())
    return f"{count} words"


def execute_tool(name: str, inputs: dict) -> str:
    """Routes a tool call to the correct function."""
    if name == "calculate":
        return calculate(inputs["expression"])
    elif name == "count_words":
        return count_words(inputs["text"])
    else:
        return f"Unknown tool: {name}"


# ============================================================
# AGENT LOOP
# ============================================================

def run_agent(question: str) -> str:
    """
    Runs the Claude agent loop until a final answer is produced.

    1. Send question + tools to Claude
    2. If Claude calls a tool: execute it, add result, repeat
    3. If Claude returns end_turn: return the text
    """
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    messages = [{"role": "user", "content": question}]

    for _ in range(MAX_TURNS):
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            tools=TOOLS,
            messages=messages
        )

        if response.stop_reason == "tool_use":
            # Claude wants to call a tool — add its response to history
            messages.append({"role": "assistant", "content": response.content})

            # Execute each tool call and collect results
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    result = execute_tool(block.name, block.input)
                    print(f"  [tool] {block.name}({json.dumps(block.input)}) → {result}")
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })

            # Feed results back and continue
            messages.append({"role": "user", "content": tool_results})

        else:
            # Claude is done — extract the final text
            for block in response.content:
                if hasattr(block, "text"):
                    return block.text
            return "(no response)"

    return f"Stopped after {MAX_TURNS} turns without a final answer."


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Error: set ANTHROPIC_API_KEY first")
        sys.exit(1)

    if len(sys.argv) < 2:
        print('Usage: python simple-agent.py "Your question here"')
        sys.exit(1)

    question = " ".join(sys.argv[1:])
    print(f"Question: {question}\n")

    answer = run_agent(question)
    print(f"\nAnswer:\n{answer}")
