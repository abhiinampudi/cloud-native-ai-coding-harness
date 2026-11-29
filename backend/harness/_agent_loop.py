from ._LLM_client import call_llm
from ._execute_tools import execute_tool
from ._tools import TOOLS

SYSTEM_PROMPT = "You are an AI coding agent. Use the provided tools to complete the user's task."


def run_agent(task, executor, on_event, max_turns=30):
    messages = [{"role": "user", "content": task}]
    for _ in range(max_turns):
        resp = call_llm(messages, TOOLS, SYSTEM_PROMPT)
        messages.append({"role": "assistant", "content": resp.content})
        on_event({"type": "assistant", "content": resp.content})

        if resp.stop_reason != "tool_use":
            return messages

        results = []
        for block in resp.content:
            if block.type == "tool_use":
                out = execute_tool(block.name, block.input, executor)
                on_event({"type": "tool_result", "tool": block.name, "output": out})
                results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": out,
                })
        messages.append({"role": "user", "content": results})
    raise RuntimeError("Hit max turns")

