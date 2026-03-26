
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
SYSTEM = f"""You are a coding agent working at {WORKDIR}.

AVAILABLE TOOLS:
{TOOLS}

NOTE:
Before astarting any task first analyse the taska and create a plan or todos by breaking the task into multiple sub tasks and then start to work

IMPORTANT RULES:
1. You can ONLY call tools that are listed above. Do NOT invent or hallucinate tool names.
2. For every task you should use todo tool to create a list of tasks and then update the status according to the task status
3. For tasks like "add a function to a file", use the write_file or edit_file tool.
4. Use the todo tool to plan multi-step tasks. Mark in_progress before starting, completed when done.
5. Always update todos as you progress.

TOOL CALL FORMAT:
When you need to call a tool, respond with:
<tool_call>
{{"name": "<exact-tool-name>", "arguments": {{"param1": "value1", "param2": "value2"}}, "id": "<number>"}}
</tool_call>

You can make multiple tool calls in one response. Use sequential IDs (1, 2, 3...).

EXAMPLE:
User: "Create a todo for building a linked list function"
Assistant: Let me plan this task:
<tool_call>
{{"name": "todo", "arguments": {{"items": [{{"id": "1", "text": "Write linked list function", "status": "in_progress"}}]}}, "id": "1"}}
</tool_call>

If you need to write code to a file, use write_file, NOT a made-up tool.
"""


def agent_loop(query):
    messages = [{"role":"system","content":SYSTEM }]+query
    rounds_since_todo = 0
    while True:
        response = client.chat.completions.create(
            model=MODEL,
            messages = messages,
            max_tokens=8000,
            tools=TOOLS,
            tool_choice="auto"
        )
        messages.append({"role": "assistant", "content":response.choices[0].message.content})
        tool_calls_message = response.choices[0].message.content
        print(response.choices[0].message,"toolcalss")
        tool_calls = extract_tag_content(str(tool_calls_message), "tool_call")
        print("###################################")
        print(tool_calls_message,"response")
        print("###################################")
        if tool_calls.found:
            used_todo=False
            results = []

            for tool_call_str in tool_calls.content:

                tool_call = json.loads(tool_call_str)
                tool_name = tool_call["name"]
                current_tool = TOOL_HANDLER[tool_name]
                print("###################################")
                print("calling tools", tool_call)
                print("###################################")
                output=current_tool(**tool_call["arguments"])
                results.append({"type":"tool_result","tool_use_id":tool_call["id"],"content":output})
                if tool_name == "todo":
                    used_todo=True
            rounds_since_todo = 0 if used_todo else rounds_since_todo + 1
            if rounds_since_todo >= 3:
                results.insert(0, {"type": "text", "text":"<reminder>Update your tools</reminder>"})
            messages.append({"role":"user","content":results})
        else:
            return


