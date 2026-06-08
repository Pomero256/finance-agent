import os
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent

# Import the fixed tool functions you wrote in Method 2
from finance_tools import get_monthly_summary, add_new_transaction

import dns.resolver

# Force Python's DNS resolver to look up through Google's DNS
dns.resolver.default_resolver = dns.resolver.Resolver(configure=False)
dns.resolver.default_resolver.nameservers = ["8.8.8.8", "8.8.4.4"]
import certifi
from pymongo import MongoClient

# ==========================================
# 1. DEFINE LLM TOOLS FROM YOUR FUNCTIONS
# ==========================================

@tool
def fetch_monthly_summary(month_string: str) -> dict:
    """
    Fetches the entire financial breakdown, totals, and transaction list for a specific month.
    Input format must be 'YYYY-MM' (e.g., '2026-05').
    """
    return get_monthly_summary(month_string)

@tool
def log_new_transaction(month_string: str, description: str, amount: int, type_string: str) -> str:
    """
    Dynamically adds a single transaction to a specific month's array and updates totals.
    Input format: month_string='YYYY-MM', description='SWIGGY', amount=-450, type_string='DEBIT' or 'CREDIT'.
    """
    return add_new_transaction(month_string, description, amount, type_string)

tools = [fetch_monthly_summary, log_new_transaction]

# ==========================================
# 2. CONFIGURE THE GEMINI MODEL
# ==========================================

# Insert your Gemini API key here
os.environ["GOOGLE_API_KEY"] = "YOUR_GEMINI_KEY_HERE"

# Initialize Gemini 1.5 Pro
llm = ChatGoogleGenerativeAI(model="gemini-2.5-pro", temperature=0)

# Set the system instruction/persona
system_prompt = (
    "You are a sophisticated personal finance AI assistant. You have access to the user's "
    "MongoDB financial records database via specialized tools. Always look up monthly summaries "
    "using 'fetch_monthly_summary' before making judgments about the user's spending habits or totals. "
    "When logging expenditures, use negative numbers for DEBIT items."
)

# ==========================================
# 3. BUILD THE MODERN AGENT EXECUTOR
# ==========================================
agent_executor = create_agent(llm, tools, system_prompt=system_prompt)

# ==========================================
# 4. RUN THE AGENT
# ==========================================
if __name__ == "__main__":
    print("🤖 Gemini Finance Agent is online! Ask a question (or type 'exit' to quit):")
    
    while True:
        user_input = input("\nYou: ")
        if user_input.lower() == "exit":
            break
            
        # Run the agent workflow (Modern invoke structure passes state messages)
        response = agent_executor.invoke({"messages": [("human", user_input)]})
        
        # Grab the last message from the agent's updated message history
        agent_response = response["messages"][-1].content
        print(f"\nAgent: {agent_response}")