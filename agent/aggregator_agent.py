#from agent import Agent

# Temporary placeholder Agent definition (for demo use)
class Agent:
    def __init__(self, name: str, instructions: str = ""):
        self.name = name
        self.instructions = instructions



aggregator = Agent(
    name="Aggregator",
    instructions=(
        "You receive a short list of prioritized candidate answers from Reasoner/Knowledge/Action.\n"
        "Write a concise result:\n"
        "- Up to 2 bullets merging the best points (no duplicates, be specific).\n"
        "- One final single-sentence line starting with 'Recommendation:'."
    ),
)
