# tools/action_tools.py
#from agent import function_tool

from tools.function_tool import function_tool


TODO = []

@function_tool
def add_task(task: str) -> str:
    """Add a simple task to an in-memory to-do list."""
    TODO.append(task.strip())
    return f"Task added: '{task}'. Total tasks: {len(TODO)}"


# add
@function_tool
def list_tasks() -> str:
    """List tasks from the in-memory to-do list."""
    if not TODO:
        return "No tasks yet."
    return "Tasks:\n- " + "\n- ".join(TODO)