import os
import anthropic

client = anthropic.Anthropic()


def call_llm(messages, tools, system):
    return client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=4096,
        system=system,
        tools=tools,
        messages=messages,
    )