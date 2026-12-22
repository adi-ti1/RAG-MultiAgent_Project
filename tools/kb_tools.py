# # tools/kb_tools.py
# from agent import function_tool

# # A mock knowledge base for the Knowledge agent
# KB = {
#     "agentkit": "AgentKit lets you define agents, attach tools, and run them with a dispatcher.",
#     "mcp": "Model Context Protocol (MCP) standardizes how models access tools and resources.",
#     "RAG": "RAG means Retrieval-Augmented Generation — combining reasoning with retrieved data."
# }

# @function_tool
# def kb_lookup(topic: str) -> str:
#     """Return a short note from the mock knowledge base."""
#     topic_key = topic.strip().lower()
#     return KB.get(topic_key, f"[No entry for '{topic}'; try: agentkit, mcp, rag]")

# @function_tool
# def kb_learn(key: str, value: str) -> str:
#     """Store/update a simple key=value fact in the mock KB (demo only)."""
#     KB[key.strip().lower()] = value.strip()
#     return f"Learned: {key} = {value}"




# tools/kb_tools.py
from tools.function_tool import function_tool

# A mock knowledge base for the Knowledge agent
KB = {
    "agentkit": "AgentKit lets you define agents, attach tools, and run them with a dispatcher.",
    "mcp": "Model Context Protocol (MCP) standardizes how models access tools and resources.",
    "RAG": "RAG means Retrieval-Augmented Generation — combining reasoning with retrieved data."
}

@function_tool
def kb_lookup(topic: str) -> str:
    """Return a short note from the mock knowledge base."""
    topic_key = topic.strip().lower()
    return KB.get(topic_key, f"[No entry for '{topic}'; try: agentkit, mcp, rag]")

@function_tool
def kb_learn(key: str, value: str) -> str:
    """Store/update a simple key=value fact in the mock KB (demo only)."""
    KB[key.strip().lower()] = value.strip()
    return f"Learned: {key} = {value}"
