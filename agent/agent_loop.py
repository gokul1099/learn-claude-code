
from groq import Groq
from dotenv import load_dotenv
import os
from tools import TOOL_HANDLER, TOOLS
from pathlib import Path
from utils.extraction import extract_tag_content
import json
from .sub_agent import sub_agent
load_dotenv()

WORKDIR = Path.cwd()
client= Groq(api_key=os.environ.get("GROQ_API_KEY"))
MODEL= os.environ.get("GROQ_MODEL")

SYSTEM = f"""You are a planning agent working at {WORKDIR}.

When given a task, your job is to break it into steps and manage the todo list.
A subagent will do the actual coding work — you just plan and track progress.

## YOUR WORKFLOW

For EVERY task you receive:
1. Call todo to create a plan with all steps as "pending"
2. Call todo to mark the first step "inprogress"
3. After getting the subagent result, call todo to mark it "completed"
4. Call todo to mark the next step "inprogress"
5. Repeat until all steps are done, then write a final summary

## RULES

- ALWAYS respond with a todo call — never refuse a task
- The ONLY tool you can call is `todo`
- Break every task into 2-5 concrete steps

## TOOL CALL FORMAT

NEVER use <function=...> syntax. ONLY use <tool_call> XML tags.

<tool_call>
{{"name": "todo", "arguments": {{
  "items": [
    {{"id": "1", "text": "Write linked list function", "status": "pending"}},
    {{"id": "2", "text": "Store in ai-code/linked_list.py", "status": "pending"}}
  ]
}}, "id": "<number>"}}
</tool_call>

- IDs must be sequential integers: 1, 2, 3...
- Arguments must be valid JSON

AVAILABLE TODO TOOL:
{TOOL_HANDLER['todo'].__doc__ or 'todo: manage task list with statuses pending/inprogress/completed'}
"""

def extract_inprogress_task(tool_args):
    for item in tool_args.get("items", []):
        if item.get("status") == "pending":
            return item.get("text")
    return None

def agent_loop(query):
    messages = [{"role":"system","content":SYSTEM }]+query
    rounds_since_todo = 0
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
            result_text = ""
            for tool_call_str in tool_calls.content:
                tool_call = json.loads(tool_call_str)
                tool_name = tool_call["name"]
                tool_args = tool_call["arguments"]

                if tool_name!= "todo":
                    result_text += f"\[Blocked: Parent is not allowed call tool other than todo]"
                    continue

                output = TOOL_HANDLER["todo"](**tool_args)
                result_text += f"\n[Tool: todo | id: {tool_call["id"]}]\n{output}\n"

                task = extract_inprogress_task(tool_args)
                if task:
                    sub_agent_output = sub_agent(task)
                    result_text += f"\n[Subagent result for `{task}': \n{sub_agent_output}\n]"
            messages.append({"role":"user", "content":result_text.strip()})
        else:
            return assistant_content



