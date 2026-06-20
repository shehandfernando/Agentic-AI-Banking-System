import asyncio
from main import build_workflow

async def time_travel_demo():
    app = build_workflow()
    config = {"configurable": {"thread_id": "customer_98765"}} # Must match the main.py ID
    
    print("\n--- ACCESSING LANGGRAPH MEMORY VAULT ---")
    
    # Fetch all past states for this customer
    history = list(app.get_state_history(config))
    
    if not history:
        print("No history found. Run main.py first!")
        return

    print(f"Total steps saved in memory: {len(history)}")
    
    # Look at the state exactly as it was BEFORE the Bank Manager clicked approve
    past_state = history[0] # The most recent saved state
    print(f"State saved at step: {past_state.next}")
    print(f"Draft response stored in past memory: {past_state.values.get('draft_response')}")

if __name__ == "__main__":
    asyncio.run(time_travel_demo())