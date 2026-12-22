# agents/reasoner_agent.py
#from agent import Agent

# Temporary placeholder Agent definition (for demo use)
# class Agent:
#     def __init__(self, name: str, instructions: str = ""):
#         self.name = name
#         self.instructions = instructions


# reasoner = Agent(
#     name="Reasoner",
#     instructions=(
#         "You are a structured thinker. Break problems into 2 clear steps, "
#         "then provide a short final answer."
#     ),
# )


# agent/reasoner_agent.py

# ------------------------------------------------------------
# Temporary placeholder Agent definition (for demo use)
# ------------------------------------------------------------
class Agent:
    def __init__(self, name: str, instructions: str = "", tools: list = None):
        """
        Minimal placeholder Agent for reasoning and decision-making.
        """
        self.name = name
        self.instructions = instructions
        self.tools = tools or []


# ------------------------------------------------------------
# Define Reasoner Agent
# ------------------------------------------------------------
reasoner = Agent(
    name="Reasoner",
    instructions=(
        "Analyze user input, interpret intent, and decide which sub-agent "
        "or tool should handle the task. Always reason briefly and clearly."
    ),
    tools=[]  # No external tools for Reasoner
)
