from dotenv import load_dotenv
load_dotenv() # This automatically loads the keys from your .env file!

import asyncio
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from state import AgentState
from nodes import (
    supervisor_node, 
    support_agent_node, 
    fraud_agent_node, 
    tool_execution_node, 
    generate_draft_node, 
    validation_node, 
    risk_check_node
)

def build_workflow():
    # 1. Initialize Graph
    workflow = StateGraph(AgentState)

    # 2. Add All Agents & Workers
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("support_agent", support_agent_node)
    workflow.add_node("fraud_agent", fraud_agent_node)
    workflow.add_node("execute_tools", tool_execution_node)
    workflow.add_node("generate", generate_draft_node)
    workflow.add_node("validate", validation_node)
    workflow.add_node("risk_check", risk_check_node)

    # 3. Define Entry & Multi-Agent Routing
    workflow.set_entry_point("supervisor")
    
    def route_supervisor(state: AgentState):
        if state.get("task_category") == "fraud_report":
            return "fraud_agent"
        # Support agent handles both balance inquiries and policy questions
        return "support_agent"

    workflow.add_conditional_edges(
        "supervisor", 
        route_supervisor, 
        {
            "fraud_agent": "fraud_agent", 
            "support_agent": "support_agent"
        }
    )
    
    # 4. Standard Flow from Sub-Agents
    workflow.add_edge("fraud_agent", "execute_tools")
    workflow.add_edge("support_agent", "execute_tools")
    workflow.add_edge("execute_tools", "generate")
    workflow.add_edge("generate", "validate")
    
    # 5. Critic Agent (Validation) & Infinite Loop Safeguard
    def check_validation(state: AgentState):
        if state.get("is_valid") or state.get("retry_count", 0) >= 3:
            return "risk_check"
        return "generate"

    workflow.add_conditional_edges(
        "validate", 
        check_validation, 
        {
            "risk_check": "risk_check", 
            "generate": "generate"
        }
    )
    
    workflow.add_edge("risk_check", END)

    # 6. Compile with Memory and Human Interrupt
    memory = MemorySaver()
    return workflow.compile(checkpointer=memory, interrupt_before=["risk_check"])

# --- Run the Async Application ---
async def main():
    app = build_workflow()
    
    # Config for persistent customer memory
    config = {"configurable": {"thread_id": "customer_98765"}}
    
    print("\n--- INITIATING ENTERPRISE AI BANKING SYSTEM ---")
    # Change this request to test different sub-agents! 
    # Try: "How long does a refund take?" to test the RAG Support Agent
    initial_state = {"user_request": "I see a suspicious unauthorized charge of $5000!", "retry_count": 0}
    
    # Run the graph asynchronously
    async for event in app.astream(initial_state, config=config):
        for node_name, node_state in event.items():
            print(f"✅ Finished Node: {node_name.upper()}")
            
    # Check if the graph was interrupted for high-risk human review
    current_state = app.get_state(config)
    
    if current_state.next and "risk_check" in current_state.next:
        print("\n[🚨 SYSTEM PAUSED] Graph interrupted for Bank Manager Review.")
        print(f"Manager sees draft: {current_state.values.get('draft_response')}")
        
        bank_approval = input("\nType 'approve' to execute action, or 'reject' to cancel: ")
        
        if bank_approval.lower() == 'approve':
            print("\n[SYSTEM RESUMING] Bank Manager approved. Finalizing...")
            final_result = await app.ainvoke(None, config=config)
            print(f"\n💬 FINAL OUTPUT TO CUSTOMER:\n{final_result['final_response']}\n")
        else:
            print("\n[SYSTEM ABORTED] Bank Manager rejected the action.")
    else:
        # If it wasn't interrupted (low risk), just print the final response
        print(f"\n💬 FINAL OUTPUT TO CUSTOMER:\n{current_state.values.get('final_response')}\n")

if __name__ == "__main__":
    # Execute the async event loop
    asyncio.run(main())