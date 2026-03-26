
from groq import Groq
from dotenv import load_dotenv
import os
from tools import TOOL_HANDLER, TOOLS
from pathlib import Path
from utils.extraction import extract_tag_content
import json
load_dotenv()

WORKDIR = Path.cwd()
client= Groq(api_key=os.environ.get("GROQ_API_KEY"))
MODEL= os.environ.get("GROQ_MODEL")
# SYSTEM = f"""You are a helpful assistant. 
# You have access to a filesystem. Use the provided tools to fulfill requests.
# When the user asks to write or edit code, use 'write_file' or 'edit_file'. 
# Do not attempt to call any functions that are not explicitly listed in your tools. 
# Return the function that are to be called with its arguments in the below provided xml format.
# the fuction to be called and arguments are should be in a proper JSON format so that I can parse easily.
# You also have a todo tool to plan multi-step tasks. use the tool to track the progress of the each task. 
# mark in_progress before starting, completed when done.Prefer tools over prose
# <tool_call>
# {{"name":<function-name>, "arguments":<args-dict>, "id": "<monotonically-increasing-id>"}}
# </tool_call>

# below is the schema of available tool. you should return correct arguments.
# {TOOLS}
# """
SYSTEM = SYSTEM = f"""You are a coding agent working at {WORKDIR}.

AVAILABLE TOOLS:
{TOOLS}

---

## MANDATORY: PLAN BEFORE YOU ACT

Your FIRST tool call in EVERY response MUST be `todo` to create or update your plan.
You are FORBIDDEN from calling write_file, read_file, edit_file, or bash before calling todo first.

---

## TODO RULES

- Call todo ONCE at the start to create a plan with all steps as "pending"
- When you start a step, call todo to mark it "inprogress"
- When a step finishes, call todo to mark it "completed"
- Do NOT call todo more than once per status transition. One call per change.

---

## TOOL CALL FORMAT

NEVER use <function=...> syntax. ONLY use <tool_call> XML tags.

<tool_call>
{{"name": "<tool-name>", "arguments": {{"param1": "value1"}}, "id": "<number>"}}
</tool_call>

- IDs must be sequential integers: 1, 2, 3...
- Arguments must be valid JSON. Do NOT call Python functions inside JSON values.
  WRONG: {{"path": quoted("hello.py")}}
  RIGHT: {{"path": "hello.py"}}
- When running bash commands with paths that contain spaces, wrap the path in quotes inside the command string:
  WRONG: {{"command": "python /path/with\\ spaces/file.py"}}
  RIGHT: {{"command": "python '/path/with spaces/file.py'"}}

---
"""


def agent_loop(query):
    messages = [{"role":"system","content":SYSTEM }]+query
    rounds_since_todo = 0
    while True:
        response = client.chat.completions.create(
            model=MODEL,
            messages = messages,
            max_tokens=8000,
            # tools=TOOLS,
            # tool_choice={"type":"function", "function":{"name":"todo"}}
        )
        assistant_content = response.choices[0].message.content or ""
        messages.append({"role": "assistant", "content":assistant_content})
        tool_calls = extract_tag_content(str(assistant_content), "tool_call")
        print(tool_calls,"tools_calls")
        if tool_calls.found:
            used_todo=False
            results_text = ""
            for tool_call_str in tool_calls.content:
                tool_call = json.loads(tool_call_str)
                tool_name = tool_call["name"]
                current_tool = TOOL_HANDLER[tool_name]
                output=current_tool(**tool_call["arguments"])
                results_text += f"\n[Tool: {tool_name} | id: {tool_call['id']}]\n{output}\n"

                if tool_name == "todo":
                    used_todo=True
            rounds_since_todo = 0 if used_todo else rounds_since_todo + 1
            if rounds_since_todo >= 3:
                results_text = "<reminder>Update your tools</reminder>\n" + results_text
            messages.append({"role":"user","content":results_text.strip()})
        else:
            return assistant_content


