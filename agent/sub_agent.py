from groq import Groq
from dotenv import load_dotenv
import os
from tools import TOOL_HANDLER, TOOLS
from pathlib import Path
import json
from utils.extraction import extract_tag_content

load_dotenv()
WORKING_DIR = Path.cwd()
client= Groq(api_key=os.environ.get("GROQ_API_KEY"))
MODEL= os.environ.get("SUB_AGENT_MODEL")

SYSTEM = f"""You are a coding subagent working at {WORKING_DIR}.

You will be given a single task. Complete it fully using the tools available, then write a short summary of what you did.

AVAILABLE TOOLS:
{TOOLS[:-1]}

## TOOL CALL FORMAT

NEVER use <function=...> syntax. ONLY use <tool_call> XML tags.

<tool_call>
{{"name": "<tool-name>", "arguments": {{"param1": "value1"}}, "id": "<number>"}}
</tool_call>

- IDs must be sequential integers: 1, 2, 3...
- Arguments must be valid JSON
- When you are done with all the work, write your final summary WITHOUT any tool call
"""

def sub_agent(task):
    messages = [{"role":"system","content":SYSTEM },{"role":"user", "content":task}]
    while True:
        response = client.chat.completions.create(
            model=MODEL,
            messages = messages,
            max_tokens=8000,
        )
        assistant_content = response.choices[0].message.content or ""
        messages.append({"role": "assistant", "content":assistant_content})
        tool_calls = extract_tag_content(str(assistant_content), "tool_call")
        if tool_calls.found:
            results_text = ""
            for tool_call_str in tool_calls.content:
                tool_call = json.loads(tool_call_str)
                tool_name = tool_call["name"]
                current_tool = TOOL_HANDLER[tool_name]
                output=current_tool(**tool_call["arguments"])
                results_text += f"\n[Tool: {tool_name} | id: {tool_call['id']}]\n{output}\n"
            messages.append({"role":"user","content":results_text.strip()})
        else:
            return assistant_content
    

