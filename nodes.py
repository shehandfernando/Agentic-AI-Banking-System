import asyncio
from state import AgentState
from tools import execute_tool, send_sms_alert
from concurrent.futures import ThreadPoolExecutor

# --- SUPERVISOR AGENT ---
async def supervisor_node(state: AgentState) -> AgentState:
    request = state.get("user_request", "").lower()
    if any(word in request for word in ["fraud", "stolen", "unauthorized", "suspicious"]):
        category = "fraud_report"
    elif any(word in request for word in ["policy", "refund", "how long", "rules"]):
        category = "policy_question" # New Category!
    else:
        category = "balance_inquiry"
    
    print(f"--> [SUPERVISOR AGENT]: Routing to '{category}' department.")
    return {"task_category": category}

# --- SUPPORT / KNOWLEDGE AGENT ---
async def support_agent_node(state: AgentState) -> AgentState:
    category = state.get("task_category")
    if category == "policy_question":
        print("--> [SUPPORT AGENT]: Complex question detected. Planning Knowledge Base Search (RAG).")
        return {"action_plan": "Search handbook.", "tools_to_use": ["search_bank_policy"]}
    
    print("--> [SUPPORT AGENT]: Planning balance inquiry.")
    return {"action_plan": "Retrieve balance.", "tools_to_use": ["check_balance"]}

# --- FRAUD AGENT ---
async def fraud_agent_node(state: AgentState) -> AgentState:
    print("--> [FRAUD AGENT]: Initiating lockdown protocol.")
    return {"action_plan": "Fetch transactions and lock account.", "tools_to_use": ["fetch_transactions", "lock_account"]}

# --- SHARED WORKERS ---
async def tool_execution_node(state: AgentState) -> AgentState:
    tools = state.get("tools_to_use", [])
    request = state.get("user_request", "")
    results = []
    
    loop = asyncio.get_running_loop()
    with ThreadPoolExecutor() as pool:
        # Pass the user's request as the search argument for the RAG tool
        tasks = [loop.run_in_executor(pool, execute_tool, t, request) for t in tools]
        completed = await asyncio.gather(*tasks)
        for t, res in zip(tools, completed):
            results.append(f"{t} Result: {res}")
            
    retrieved_data = " | ".join(results) if results else "No tools needed."
    print(f"--> [TOOL WORKER]: (Parallel Execution) Data retrieved.")
    return {"retrieved_data": retrieved_data}

async def generate_draft_node(state: AgentState) -> AgentState:
    data = state.get("retrieved_data", "")
    draft = f"Based on our records/policies: {data} Is there anything else I can help with?"
    print(f"--> [DRAFT WORKER]: Draft response created.")
    return {"draft_response": draft}

# --- UPGRADE: THE CRITIC AGENT (Self-Reflection) ---
async def validation_node(state: AgentState) -> AgentState:
    """Acts as a Critic AI to grade the draft response before showing the user."""
    draft = state.get("draft_response", "")
    retries = state.get("retry_count", 0) + 1
    
    print(f"--> [CRITIC AGENT]: Reviewing draft for tone and compliance... (Attempt {retries})")
    
    # Simulate an LLM grading the response
    if "Tool not found" in draft or len(draft) < 20:
        print("--> [CRITIC AGENT]: ❌ REJECTED. Draft failed quality check. Forcing rewrite.")
        is_valid = False
    else:
        print("--> [CRITIC AGENT]: ✅ APPROVED. Draft meets banking standards.")
        is_valid = True
        
    return {"is_valid": is_valid, "retry_count": retries}

async def risk_check_node(state: AgentState) -> AgentState:
    category = state.get("task_category")
    
    if state.get("retry_count", 0) >= 3 and not state.get("is_valid"):
        return {"risk_level": "HIGH", "requires_human": True, "final_response": "SYSTEM ERROR: Max retries. Escalating."}
    
    elif category == "fraud_report":
        send_sms_alert(message="SECURITY ALERT: Account locked due to suspicious activity.")
        return {"risk_level": "HIGH", "confidence_score": 0.60, "requires_human": True, "final_response": "ALERT: Fraud case secured by Manager override."}
    
    return {"risk_level": "LOW", "confidence_score": 0.95, "requires_human": False, "final_response": state.get("draft_response")}