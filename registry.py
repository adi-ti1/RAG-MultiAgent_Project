# registry.py
from typing import Dict, List
#from agent import Agent
from agent.coordinator_agent import Agent


class AgentRegistry:
    """Simple in-memory registry for storing and retrieving agents."""

    def __init__(self):
        self._agents: Dict[str, Agent] = {}

    def register(self, agent: Agent):
        self._agents[agent.name] = agent

    def list_agents(self) -> List[str]:
        return sorted(self._agents.keys())

    def get(self, name: str) -> Agent:
        if name not in self._agents:
            raise KeyError(f"No agent registered with name '{name}'")
        return self._agents[name]
