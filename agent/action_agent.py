# # agents/action_agent.py
# from agents import Agent
# from tools.action_tools import add_task, list_tasks

# action = Agent(
#     name="Action",
#     instructions="Use available tools to manage a simple to-do list. Be brief.",
#     tools=[add_task, list_tasks],
# )

# agents/action_agent.py
# from agents import Agent
# from tools.action_tools import add_task, list_tasks
# from tools.external_tools import gcal_list_next_week, gdocs_read  # NEW

# action = Agent(
#     name="Action",
#     instructions=(
#         "Use available tools to manage a simple to-do list and to call external services "
#         "(Google Calendar and Google Docs). Be brief."
#     ),
#     tools=[
#         add_task,
#         list_tasks,
#         gcal_list_next_week,  # NEW
#         gdocs_read,           # NEW
#     ],
# )


# agent/action_agent.py
#from agent import Agent  # if your base module is actually 'agent', keep that import consistent with your project
# from tools.action_tools import add_task, list_tasks
# from tools.external_tools import gcal_list_next_week, gdocs_read
# from tools.automation_tools import schedule_meeting, doc_notes, send_email  # NEW

# # Temporary placeholder Agent definition (for demo use)
# class Agent:
#     def __init__(self, name: str, instructions: str = ""):
#         self.name = name
#         self.instructions = instructions




# action = Agent(
#     name="Action",
#     instructions=(
#         "Use tools to manage tasks and call Google Calendar/Docs. "
#         "For scheduling use `schedule_meeting`. For document notes use `doc_notes`. Be brief."
#     ),
#     tools=[
#         add_task, list_tasks,
#         gcal_list_next_week, gdocs_read,  # read-only
#         schedule_meeting, doc_notes,      # NEW automation
#     ],
# )


# agent/action_agent.py

# Import your tool functions
from tools.action_tools import add_task, list_tasks
from tools.external_tools import gcal_list_next_week, gdocs_read
from tools.automation_tools import schedule_meeting, doc_notes, send_email  # NEW


# ------------------------------------------------------------
# Temporary placeholder Agent definition (for demo use)
# ------------------------------------------------------------
class Agent:
    def __init__(self, name: str, instructions: str = "", tools: list = None):
        """
        Minimal placeholder for an Agent.
        Supports name, instructions, and attached tool functions.
        """
        self.name = name
        self.instructions = instructions
        self.tools = tools or []  # safely store attached tools


# ------------------------------------------------------------
# Define the Action Agent
# ------------------------------------------------------------
action = Agent(
    name="Action",
    instructions=(
        "Use tools to manage tasks and call Google Calendar or Google Docs. "
        "For scheduling, use `schedule_meeting`. For document notes, use `doc_notes`. For sending emails, use `send_email`. "
        "Be concise and return only essential information."
    ),
    tools=[
        add_task,
        list_tasks,
        gcal_list_next_week,
        gdocs_read,        # read-only access
        schedule_meeting,  # new automation
        send_email,
        doc_notes,         # new automation
    ],
)
