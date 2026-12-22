# # agents/knowledge_agent.py
# #from agent import Agent
# from tools.kb_tools import kb_lookup, kb_learn

# # Temporary placeholder Agent definition (for demo use)
# class Agent:
#     def __init__(self, name: str, instructions: str = ""):
#         self.name = name
#         self.instructions = instructions


# knowledge = Agent(
#     name="Knowledge",
#     instructions=(
#         "Use the KB tools to answer or store facts. "
#         "For inputs that look like 'Learn: key = value', call kb_learn. "
#         "Otherwise, try kb_lookup."
#     ),
#     tools=[kb_lookup, kb_learn],
# )



# agents/knowledge_agent.py
# from agent import Agent   # old import (not needed)
# from tools.kb_tools import kb_lookup, kb_learn

# # Temporary placeholder Agent definition (for demo use)
# class Agent:
#     def __init__(self, name: str, instructions: str = "", tools: list = None):
#         self.name = name
#         self.instructions = instructions
#         self.tools = tools or []  # store attached tools safely


# # Define the Knowledge agent
# knowledge = Agent(
#     name="Knowledge",
#     instructions=(
#         "Use the KB tools to answer or store facts. "
#         "For inputs that look like 'Learn: key = value', call kb_learn. "
#         "Otherwise, try kb_lookup."
#     ),
#     tools=[kb_lookup, kb_learn],
# )


# agent/knowledge_agent.py

from tools.kb_tools import kb_lookup, kb_learn

# ------------------------------------------------------------
# Temporary placeholder Agent definition (for demo use)
# ------------------------------------------------------------
class Agent:
    def __init__(self, name: str, instructions: str = "", tools: list = None):
        """
        Minimal placeholder Agent for knowledge retrieval and learning.
        """
        self.name = name
        self.instructions = instructions
        self.tools = tools or []


# ------------------------------------------------------------
# Define Knowledge Agent
# ------------------------------------------------------------
knowledge = Agent(
    name="Knowledge",
    instructions=(
        "Use the KB tools to answer or store facts. "
        "For inputs that look like 'Learn: key = value', call kb_learn. "
        "Otherwise, use kb_lookup."
    ),
    tools=[kb_lookup, kb_learn],
)
