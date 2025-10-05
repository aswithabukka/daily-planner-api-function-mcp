# Daily Planner: Three Integration Approaches

A hands-on project demonstrating three different ways to integrate AI with backend services:
1. **Track A**: Plain REST API (traditional HTTP endpoints)
2. **Track B**: LLM Function/Tool Calling (model-specific integration)
3. **Track C**: MCP (Model Context Protocol - standardized, model-agnostic)

## 🎯 Project Overview

This project implements a simple daily planner with task management and weather features. The same functionality is exposed through three different integration methods, allowing you to compare and understand the trade-offs.

### Features
- **Tasks**: Add, list, complete, and manage tasks with due dates
- **Weather**: Get current weather for any city using Open-Meteo API (no API key needed)
- **Database**: SQLite for persistent task storage

## 📁 Project Structure

```
daily-planner/
├── api/                      # Track A: Plain REST API
│   ├── app.py               # FastAPI server with HTTP endpoints
│   ├── models.py            # SQLAlchemy database models
│   ├── weather_provider.py # Weather service integration
│   └── test_api.sh          # Test script for API
│
├── function_calling/         # Track B: LLM Function Calling
│   ├── app.py               # OpenAI function calling demo
│   ├── tools.py             # Tool definitions and implementations
│   └── demo.py              # Demo without API key
│
├── mcp_server/              # Track C: MCP Server
│   ├── server.py            # MCP server implementation
│   └── test_mcp.py          # MCP client test
│
├── requirements.txt         # Python dependencies
├── tasks.db                 # SQLite database (created on first run)
└── README.md               # This file
```

## 🚀 Setup

### 1. Install Dependencies

```bash
cd daily-planner
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Optional: Set OpenAI API Key (for Track B)

```bash
export OPENAI_API_KEY='your-api-key-here'
```

## 📊 Track A: Plain REST API

### What It Is
Traditional HTTP REST API with JSON request/response. This is the baseline approach that's been used for decades.

### How It Works
- Define HTTP endpoints (POST /tasks, GET /weather, etc.)
- Client makes HTTP requests with JSON payloads
- Server processes requests and returns JSON responses
- OpenAPI/Swagger documentation auto-generated

### Running Track A

```bash
# Terminal 1: Start the API server
cd api
python3 app.py

# Terminal 2: Test the API
chmod +x test_api.sh
./test_api.sh

# Or use curl directly
curl http://localhost:8000/tasks
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"text": "Buy groceries", "due_date": "2025-10-10"}'
curl http://localhost:8000/weather?city=Boston
```

### API Documentation
Visit http://localhost:8000/docs for interactive Swagger UI

### Key Characteristics
✅ **Pros:**
- Simple and well-understood
- Works with any HTTP client
- Language/framework agnostic
- Great tooling and debugging
- Full control over request/response

❌ **Cons:**
- No AI integration
- Client must know exact endpoints and parameters
- No natural language interface
- Requires manual API documentation
- Client handles all orchestration logic

### Use Cases
- Traditional web/mobile apps
- Microservices communication
- Public APIs
- When you need full control over HTTP layer
- Non-AI applications

## 🤖 Track B: LLM Function/Tool Calling

### What It Is
Register functions/tools with an LLM SDK (OpenAI, Anthropic, etc.). The model decides which functions to call based on user input.

### How It Works
1. Define tool schemas (JSON Schema describing your functions)
2. Register tools with LLM provider's SDK
3. Send user message to LLM
4. LLM decides which tools to call and with what arguments
5. Your code executes the tools
6. Feed results back to LLM
7. LLM generates natural language response

### Running Track B

```bash
cd function_calling

# Demo without API key (simulated flow)
python3 demo.py

# With OpenAI API key (real LLM interaction)
export OPENAI_API_KEY='your-key'
python3 app.py
```

### Example Interaction

```
User: "Add a task to buy groceries for Oct 10 and what's the weather in Boston?"

LLM thinks: "I need to call two tools: add_task and get_weather"

Tool Call 1: add_task(text="Buy groceries", due_date="2025-10-10")
Tool Call 2: get_weather(city="Boston")

Your code executes both tools and returns results

LLM: "I've added 'Buy groceries' to your task list with a due date of 
      October 10th. The current weather in Boston is 65°F and partly cloudy."
```

### Key Characteristics
✅ **Pros:**
- Natural language interface
- LLM handles intent recognition
- Can chain multiple tools automatically
- Conversational experience
- Model decides tool usage

❌ **Cons:**
- Tied to specific LLM provider's SDK
- Different schema formats per provider (OpenAI vs Anthropic vs others)
- Need to rewrite integration for each model
- Requires API key and costs money
- Less predictable than direct API calls
- Harder to debug

### Use Cases
- Chatbots and conversational AI
- AI assistants (like Siri, Alexa)
- When you want natural language interface
- Single LLM provider applications
- Rapid prototyping with AI

## 🌐 Track C: MCP (Model Context Protocol)

### What It Is
A standardized protocol for exposing tools to AI models. Think of it as "OpenAPI for AI tools" - any MCP-aware client can discover and use your tools without custom integration code.

### How It Works
1. Create MCP server that advertises tools
2. Client connects to server (stdio, HTTP, etc.)
3. Client asks: "What tools do you have?"
4. Server responds with tool definitions
5. Client calls tools using standard MCP protocol
6. Server executes and returns structured results
7. Any MCP client can use your server

### Running Track C

```bash
cd mcp_server

# Demo MCP concepts
python3 test_mcp.py

# Test with actual MCP client
python3 test_mcp.py --test

# Run as MCP server (for integration with MCP clients)
python3 server.py
```

### MCP Architecture

```
┌─────────────────┐
│   User Input    │
└────────┬────────┘
         │
┌────────▼─────────────────┐
│   MCP Client             │
│   (Claude Desktop,       │
│    Custom App, etc.)     │
│                          │
│   - Discovers tools      │
│   - Orchestrates calls   │
│   - Handles conversation │
└────────┬─────────────────┘
         │ MCP Protocol (standardized)
┌────────▼─────────────────┐
│   MCP Server             │
│   (daily-planner)        │
│                          │
│   Tools:                 │
│   - add_task            │
│   - list_tasks          │
│   - complete_task       │
│   - get_weather         │
└──────────────────────────┘
```

### Key Characteristics
✅ **Pros:**
- **Model-agnostic**: Works with any MCP-aware client/model
- **Standardized**: One implementation works everywhere
- **Discovery**: Clients can find tools dynamically
- **Separation**: Tools live independently of models
- **Reusable**: Write once, use with multiple models
- **Future-proof**: As new models support MCP, they work automatically

❌ **Cons:**
- Newer protocol (less mature ecosystem)
- Requires MCP-aware clients
- Additional abstraction layer
- Learning curve for protocol
- Fewer examples and tools currently

### Use Cases
- Building tool servers for multiple AI models
- Enterprise AI infrastructure
- When you want model flexibility
- Public tool/service providers
- Future-proof AI integrations
- When you expect to support multiple LLM providers

## 📈 Comparison Matrix

| Aspect | Plain API (A) | Function Calling (B) | MCP (C) |
|--------|--------------|---------------------|---------|
| **Natural Language** | ❌ No | ✅ Yes | ✅ Yes |
| **Model Agnostic** | ✅ Yes | ❌ No | ✅ Yes |
| **Setup Complexity** | ⭐ Simple | ⭐⭐ Medium | ⭐⭐⭐ Complex |
| **Standardization** | ✅ HTTP/REST | ❌ Per-provider | ✅ MCP Protocol |
| **Discovery** | 📄 Manual docs | 📋 Schema registration | 🔍 Dynamic |
| **Debugging** | ✅ Easy | ⭐⭐ Medium | ⭐⭐ Medium |
| **Flexibility** | ✅ Full control | ⭐⭐ Model-dependent | ✅ High |
| **AI Integration** | ❌ Manual | ✅ Built-in | ✅ Built-in |
| **Multi-model Support** | N/A | ❌ Rewrite per model | ✅ Write once |
| **Ecosystem Maturity** | ✅✅✅ Very mature | ✅✅ Mature | ⭐ Growing |

## 🎓 When to Use Each Approach

### Use Plain API (Track A) When:
- Building traditional web/mobile apps
- No AI/LLM integration needed
- You need full HTTP control
- Working with non-AI clients
- Maximum compatibility required

### Use Function Calling (Track B) When:
- Building with a single LLM provider (e.g., only OpenAI)
- Rapid prototyping with AI
- You want conversational interface
- Provider lock-in is acceptable
- You need it working quickly

### Use MCP (Track C) When:
- Building for multiple AI models
- Creating reusable tool servers
- You want future-proof architecture
- Building enterprise AI infrastructure
- You expect to switch models
- Creating public tool services

## 🔄 Migration Path

**Start with Track B** (Function Calling) for quick prototyping and proof of concept.

**Move to Track C** (MCP) when:
- You need to support multiple models
- You're building production infrastructure
- You want to share tools across applications
- You need better separation of concerns

**Keep Track A** (Plain API) for:
- Non-AI clients
- Direct integrations
- Monitoring and debugging
- Traditional applications

## 🧪 Testing Each Track

### Track A: Plain API
```bash
cd api
python3 app.py &
sleep 2
./test_api.sh
```

### Track B: Function Calling
```bash
cd function_calling
python3 demo.py  # No API key needed for demo
```

### Track C: MCP
```bash
cd mcp_server
python3 test_mcp.py  # Shows concepts
python3 test_mcp.py --test  # Tests actual server
```

## 🛠️ Extending the Project

### Adding a New Tool

**Track A (API)**: Add endpoint in `api/app.py`
```python
@app.post("/tasks/{task_id}/delete")
def delete_task(task_id: int):
    # Implementation
    pass
```

**Track B (Function Calling)**: Add to `function_calling/tools.py`
```python
# 1. Add schema
TOOL_SCHEMAS.append({
    "type": "function",
    "function": {
        "name": "delete_task",
        "description": "Delete a task by ID",
        "parameters": {...}
    }
})

# 2. Add implementation
def delete_task(id: int):
    # Implementation
    pass

# 3. Register in AVAILABLE_TOOLS
AVAILABLE_TOOLS["delete_task"] = delete_task
```

**Track C (MCP)**: Add to `mcp_server/server.py`
```python
# 1. Add to list_tools()
Tool(
    name="delete_task",
    description="Delete a task by ID",
    inputSchema={...}
)

# 2. Add handler in call_tool()
elif name == "delete_task":
    return await handle_delete_task(arguments)

# 3. Implement handler
async def handle_delete_task(arguments: dict):
    # Implementation
    pass
```

## 📚 Learning Resources

### REST APIs
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [REST API Best Practices](https://restfulapi.net/)

### Function Calling
- [OpenAI Function Calling Guide](https://platform.openai.com/docs/guides/function-calling)
- [Anthropic Tool Use](https://docs.anthropic.com/claude/docs/tool-use)

### MCP
- [Model Context Protocol Spec](https://spec.modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)

## 🤝 Contributing

Feel free to extend this project with:
- Additional tools (calendar, notes, reminders)
- More weather providers
- Authentication
- Multi-user support
- Web UI for each track

## 📝 License

MIT License - feel free to use this for learning and building!

## 🎯 Key Takeaways

1. **Plain APIs** are simple and universal but require manual integration
2. **Function Calling** enables natural language but ties you to one provider
3. **MCP** provides standardization and flexibility but is newer and more complex
4. **Choose based on your needs**: prototyping speed vs. long-term flexibility
5. **You can use multiple approaches**: API for traditional clients, MCP for AI

---

**Built with ❤️ to demonstrate AI integration patterns**

Questions? Open an issue or reach out!
