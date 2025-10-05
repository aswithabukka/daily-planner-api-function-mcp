"""
Simple demo script for Track B without requiring OpenAI API key
Shows how the function calling flow works
"""
import json
from tools import TOOL_SCHEMAS, execute_tool

def demo_function_calling():
    """Demonstrate function calling without actual LLM"""
    print("=" * 60)
    print("Function Calling Demo (Track B)")
    print("=" * 60)
    print("\nThis demo simulates how an LLM would use function calling")
    print("to interact with your tools.\n")
    
    # Scenario 1: Add a task
    print("-" * 60)
    print("Scenario 1: User says 'Add a task to buy groceries'")
    print("-" * 60)
    print("\n1. LLM receives tool schemas and decides to call 'add_task'")
    print("   Tool: add_task")
    print("   Arguments: {\"text\": \"Buy groceries\", \"due_date\": \"2025-10-10\"}")
    
    result = execute_tool("add_task", {"text": "Buy groceries", "due_date": "2025-10-10"})
    print(f"\n2. Tool execution result:")
    print(f"   {json.dumps(result, indent=3)}")
    
    print("\n3. LLM receives result and responds:")
    print("   'I've added \"Buy groceries\" to your task list with a due date of Oct 10.'")
    
    # Scenario 2: Check weather
    print("\n" + "-" * 60)
    print("Scenario 2: User says 'What's the weather in Boston?'")
    print("-" * 60)
    print("\n1. LLM decides to call 'get_weather'")
    print("   Tool: get_weather")
    print("   Arguments: {\"city\": \"Boston\"}")
    
    result = execute_tool("get_weather", {"city": "Boston"})
    print(f"\n2. Tool execution result:")
    print(f"   {json.dumps(result, indent=3)}")
    
    print("\n3. LLM receives result and responds:")
    print("   'The current weather in Boston is [temperature] with [condition].'")
    
    # Scenario 3: Multiple tools
    print("\n" + "-" * 60)
    print("Scenario 3: User says 'Add task to finish report and check NYC weather'")
    print("-" * 60)
    print("\n1. LLM decides to call TWO tools:")
    print("   Tool 1: add_task")
    print("   Arguments: {\"text\": \"Finish report\", \"due_date\": \"2025-10-15\"}")
    print("   Tool 2: get_weather")
    print("   Arguments: {\"city\": \"NYC\"}")
    
    result1 = execute_tool("add_task", {"text": "Finish report", "due_date": "2025-10-15"})
    result2 = execute_tool("get_weather", {"city": "NYC"})
    
    print(f"\n2. Tool execution results:")
    print(f"   Task result: {json.dumps(result1, indent=3)}")
    print(f"   Weather result: {json.dumps(result2, indent=3)}")
    
    print("\n3. LLM receives both results and responds:")
    print("   'I've added \"Finish report\" due Oct 15. The weather in NYC is...'")
    
    # Scenario 4: List and complete
    print("\n" + "-" * 60)
    print("Scenario 4: User says 'Show my tasks and complete the first one'")
    print("-" * 60)
    print("\n1. LLM calls 'list_tasks' first")
    
    result = execute_tool("list_tasks", {})
    print(f"   Result: {json.dumps(result, indent=3)}")
    
    if result.get('success') and result.get('tasks'):
        first_task_id = result['tasks'][0]['id']
        print(f"\n2. LLM sees task ID {first_task_id} and calls 'complete_task'")
        
        result2 = execute_tool("complete_task", {"id": first_task_id})
        print(f"   Result: {json.dumps(result2, indent=3)}")
        
        print("\n3. LLM responds:")
        num_tasks = len(result["tasks"])
        print(f"   'You have {num_tasks} tasks. I've completed the first one.'")
    
    # Show available tools
    print("\n" + "=" * 60)
    print("Available Tool Schemas (what LLM sees):")
    print("=" * 60)
    for tool in TOOL_SCHEMAS:
        func = tool['function']
        print(f"\n📦 {func['name']}")
        print(f"   Description: {func['description']}")
        print(f"   Parameters: {json.dumps(func['parameters'], indent=6)}")
    
    print("\n" + "=" * 60)
    print("Key Takeaways:")
    print("=" * 60)
    print("""
1. **Tool Schemas**: You define what tools are available and their parameters
2. **LLM Decision**: The model decides WHICH tools to call based on user input
3. **Execution**: Your code executes the tools and returns results
4. **Context**: The model uses tool results to formulate a natural response
5. **Multi-step**: The model can call multiple tools in sequence or parallel
    """)

if __name__ == "__main__":
    demo_function_calling()
