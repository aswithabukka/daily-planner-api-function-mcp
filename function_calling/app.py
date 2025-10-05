"""
Track B: LLM Function/Tool Calling Demo
This demonstrates how to use function calling with OpenAI's API
"""
import os
import json
from typing import List, Dict, Any
from openai import OpenAI

from tools import TOOL_SCHEMAS, execute_tool

class DailyPlannerAgent:
    """Agent that uses function calling to interact with tasks and weather"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the agent with OpenAI API
        
        Args:
            api_key: OpenAI API key (or set OPENAI_API_KEY env var)
        """
        self.client = OpenAI(api_key=api_key or os.getenv('OPENAI_API_KEY'))
        self.model = "gpt-4o-mini"  # or gpt-4, gpt-3.5-turbo
        self.conversation_history: List[Dict[str, Any]] = []
    
    def chat(self, user_message: str, max_iterations: int = 5) -> str:
        """
        Send a message and handle function calling loop
        
        Args:
            user_message: The user's message
            max_iterations: Maximum number of function calling iterations
            
        Returns:
            The assistant's final response
        """
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        print(f"\n🧑 User: {user_message}")
        
        iteration = 0
        while iteration < max_iterations:
            iteration += 1
            
            # Call the model
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.conversation_history,
                tools=TOOL_SCHEMAS,
                tool_choice="auto"
            )
            
            assistant_message = response.choices[0].message
            
            # Check if the model wants to call functions
            if assistant_message.tool_calls:
                # Add assistant's message to history
                self.conversation_history.append({
                    "role": "assistant",
                    "content": assistant_message.content,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": tc.type,
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in assistant_message.tool_calls
                    ]
                })
                
                # Execute each tool call
                for tool_call in assistant_message.tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)
                    
                    print(f"\n🔧 Calling tool: {function_name}")
                    print(f"   Arguments: {json.dumps(function_args, indent=2)}")
                    
                    # Execute the tool
                    result = execute_tool(function_name, function_args)
                    
                    print(f"   Result: {json.dumps(result, indent=2)}")
                    
                    # Add tool result to history
                    self.conversation_history.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result)
                    })
                
                # Continue loop to let model process tool results
                continue
            else:
                # No more tool calls, return final response
                final_response = assistant_message.content
                self.conversation_history.append({
                    "role": "assistant",
                    "content": final_response
                })
                
                print(f"\n🤖 Assistant: {final_response}\n")
                return final_response
        
        return "Maximum iterations reached. Please try again."
    
    def reset(self):
        """Reset conversation history"""
        self.conversation_history = []

# ============ DEMO USAGE ============

def main():
    """Demo the function calling agent"""
    print("=" * 60)
    print("Daily Planner Agent - Function Calling Demo")
    print("=" * 60)
    
    # Check for API key
    if not os.getenv('OPENAI_API_KEY'):
        print("\n⚠️  Please set OPENAI_API_KEY environment variable")
        print("   export OPENAI_API_KEY='your-api-key-here'")
        return
    
    agent = DailyPlannerAgent()
    
    # Demo scenarios
    scenarios = [
        "Add a task 'Buy groceries' due on Oct 10",
        "What's the weather in Boston?",
        "Add another task 'Finish project report' due Oct 15 and tell me the weather in NYC",
        "Show me all my tasks",
        "Complete task 1",
        "Show me only incomplete tasks"
    ]
    
    print("\n🎬 Running demo scenarios...\n")
    
    for scenario in scenarios:
        agent.chat(scenario)
        print("-" * 60)
    
    # Interactive mode
    print("\n💬 Interactive mode (type 'quit' to exit, 'reset' to clear history)\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if user_input.lower() == 'quit':
                print("Goodbye!")
                break
            
            if user_input.lower() == 'reset':
                agent.reset()
                print("Conversation history cleared.")
                continue
            
            if not user_input:
                continue
            
            agent.chat(user_input)
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    from typing import Optional
    main()
