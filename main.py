from __future__ import annotations

import sys
import hashlib
import getpass
import platform
from typing import Dict, Any
from langchain_core.messages import SystemMessage, HumanMessage
from src.agent.workflow import build_workflow, AgentState


def run_agent_chat(user_id: str = "default_user", initial_query: str = None) -> None:
    print("🔧 Building workflow...")
    try:
        app = build_workflow()
        print("✅ Workflow built successfully!")
    except Exception as e:
        print(f"❌ Error building workflow: {e}")
        return

    config = {
        "configurable": {
            "thread_id": f"{user_id}_session",
            "user_id": user_id
        }
    }

    print(f"\n🤖 Agronomics Agent Chat Mode")
    print(f"User ID: {user_id}")
    print("=" * 50)
    print("Type 'quit', 'exit', or press Ctrl+C to end the conversation.")
    print("=" * 50)

    # If no initial query, start the interactive loop immediately
    if not initial_query:
        print("\n💬 Enter your question:")
        
    # ...existing code for initial_query handling...
    
    # Move the interactive loop outside of the initial_query condition
    while True:
        try:
            # Get user input
            user_input = input("\n💬 You: ").strip()
            
            # Check for exit conditions
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye! Thanks for chatting!")
                break
            
            if not user_input:
                print("Please enter a question or type 'quit' to exit.")
                continue
            
            print("\n🤖 Agent:")
            print("-" * 30)
            
            # Add the human message to continue the conversation
            input_state: AgentState = {"messages": [HumanMessage(content=user_input)]}
            
            # Stream the agent's response
            for step in app.stream(input_state, config, stream_mode="values"):
                message = step["messages"][-1]
                try:
                    message.pretty_print()
                except Exception:
                    print(message)
                sys.stdout.flush()
                
        except (EOFError, KeyboardInterrupt):
            print("\n\n👋 Goodbye! Thanks for chatting!")
            break
        except Exception as e:
            print(f"\n❌ An error occurred: {e}")
            print("Please try again or type 'quit' to exit.")
        

def get_user_id() -> str:
    """Generate a consistent user ID based on system information."""
    # Create a unique identifier based on username and machine
    username = getpass.getuser()
    machine_name = platform.node()
    
    user_info = f"{username}@{machine_name}"
    user_hash = hashlib.md5(user_info.encode()).hexdigest()[:8]
    
    return f"user_{user_hash}"

def main() -> None:
    """Entry point for the CLI.

    Starts the agent in continuous chat mode. If a query is provided on the 
    command line, it will be used as the initial message to start the conversation.
    """
    user_id = get_user_id()

    if len(sys.argv) > 1:
        initial_query = " ".join(sys.argv[1:])
        run_agent_chat(user_id, initial_query)
    else:
        run_agent_chat(user_id)

if __name__ == "__main__":
    main()