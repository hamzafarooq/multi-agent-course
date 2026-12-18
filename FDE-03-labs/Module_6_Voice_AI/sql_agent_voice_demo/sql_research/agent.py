"""Two agents and one MCP server: Module 5's SQL analyst, copied here to give it a voice.

    sql_analyst  owns the database: its only tools come from sql_server.py over MCP (read-only)
    assistant    talks to the user and hands every data question to sql_analyst (AgentTool)

Copied from FDE-03-labs/Module_5/sql_agent_demo/sql_research/agent.py. One thing is added:
the last two lines of the assistant's instruction, because its answer is now read aloud.
voice_sql.py imports this file. `adk web` still serves it in text, as in Module 5.
"""

import os
import sys

from dotenv import load_dotenv
from google.adk import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools.agent_tool import AgentTool
from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from mcp import StdioServerParameters

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(ROOT, ".env"))
MODEL = LiteLlm(model=os.environ.get("MODEL", "openai/gpt-5.6-luna"))

sql_tools = McpToolset(connection_params=StdioConnectionParams(
    server_params=StdioServerParameters(command=sys.executable, args=[os.path.join(ROOT, "sql_server.py")]),
    timeout=30,
))

sql_analyst = Agent(
    name="sql_analyst",
    model=MODEL,
    description="Answers questions about the companies and meetings tables by running read-only SQL.",
    instruction="""You answer data questions by querying the database. Call list_tables and describe_table
before your first query. Never estimate a number: run SQL. Reply with the answer, then the SQL you ran.""",
    tools=[sql_tools],
)

root_agent = Agent(
    name="assistant",
    model=MODEL,
    instruction="""You help an account manager prepare for client meetings.
For anything about companies, meetings, contacts or deal values, ask sql_analyst: never answer from memory.
Answer in two or three short sentences and say which table the numbers came from.
Your answer is read aloud. Plain sentences only: no lists, no symbols, no SQL.
Say amounts and dates the way a person would: "forty-five thousand dollars", "the tenth of December".""",
    tools=[AgentTool(sql_analyst)],
)
