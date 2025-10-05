# Quick Start Guide

Get up and running with all three tracks in 5 minutes!

## 🚀 Setup (One Time)

```bash
cd /Users/aswithabukka/CascadeProjects/daily-planner

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## 🎯 Track A: Plain REST API (No AI)

**What you'll see**: Traditional HTTP API with JSON responses

```bash
# Terminal 1: Start server
cd api
python3 app.py

# Terminal 2: Test it
chmod +x test_api.sh
./test_api.sh
```

**Try it yourself**:
```bash
# Add a task
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"text": "Learn about APIs", "due_date": "2025-10-15"}'

# Get weather
curl http://localhost:8000/weather?city=Boston

# List tasks
curl http://localhost:8000/tasks
```

**Visit**: http://localhost:8000/docs for interactive API docs

---

## 🤖 Track B: LLM Function Calling

**What you'll see**: How LLMs decide which functions to call

### Option 1: Demo (No API Key Needed)
```bash
cd function_calling
python3 demo.py
```

This shows you exactly how function calling works without needing an OpenAI API key!

### Option 2: Real LLM (Requires OpenAI API Key)
```bash
export OPENAI_API_KEY='your-key-here'
cd function_calling
python3 app.py
```

**Try these prompts**:
- "Add a task to buy milk for tomorrow"
- "What's the weather in NYC?"
- "Add task to finish report and show me Boston weather"
- "Show all my tasks"
- "Complete task 1"

---

## 🌐 Track C: MCP (Model Context Protocol)

**What you'll see**: Standardized protocol that works with any AI model

### Demo (Shows Concepts)
```bash
cd mcp_server
python3 test_mcp.py
```

### Test Actual Server
```bash
cd mcp_server
python3 test_mcp.py --test
```

---

## 📊 See the Differences

### Same Request, Three Ways

**Request**: "Add task 'Buy groceries' for Oct 10 and get Boston weather"

#### Track A (Plain API)
```bash
# You manually make two separate HTTP calls
curl -X POST http://localhost:8000/tasks -d '{"text":"Buy groceries","due_date":"2025-10-10"}'
curl http://localhost:8000/weather?city=Boston
# You combine the responses yourself
```

#### Track B (Function Calling)
```python
# You just say what you want in natural language
agent.chat("Add task 'Buy groceries' for Oct 10 and get Boston weather")

# LLM automatically:
# 1. Understands you need two tools
# 2. Calls add_task(text="Buy groceries", due_date="2025-10-10")
# 3. Calls get_weather(city="Boston")
# 4. Combines results into natural response
```

#### Track C (MCP)
```python
# Same natural language, but works with ANY model
# Server advertises tools via standard protocol
# Any MCP client can discover and use them
# Switch from OpenAI to Anthropic? No code changes!
```

---

## 🎓 What to Explore Next

1. **Read `README.md`** - Full documentation and architecture
2. **Read `COMPARISON.md`** - Deep dive into differences
3. **Try adding a new tool** - See how it differs across tracks
4. **Experiment with prompts** - Test function calling capabilities

---

## 🐛 Troubleshooting

### "Module not found"
```bash
# Make sure you're in the virtual environment
source venv/bin/activate
pip install -r requirements.txt
```

### "Address already in use"
```bash
# Kill existing server
lsof -ti:8000 | xargs kill -9
```

### "OpenAI API key not found"
```bash
# For Track B real LLM demo only
export OPENAI_API_KEY='your-key-here'
```

### Database errors
```bash
# Reset database
rm tasks.db
# Restart server (will recreate)
```

---

## 💡 Key Insights

After trying all three tracks, you'll understand:

1. **Plain API**: You control everything, but you handle everything
2. **Function Calling**: LLM handles intent, but you're locked to one provider
3. **MCP**: Best of both worlds - AI integration + model flexibility

---

## 🎯 Next Steps

- **Building a chatbot?** → Start with Track B
- **Need multi-model support?** → Use Track C
- **Traditional app?** → Stick with Track A
- **Not sure?** → Prototype with B, migrate to C for production

Happy coding! 🚀
