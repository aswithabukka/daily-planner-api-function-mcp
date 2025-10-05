#!/bin/bash
# Test script for Track A: Plain REST API

echo "=========================================="
echo "Testing Plain REST API (Track A)"
echo "=========================================="
echo ""

BASE_URL="http://localhost:8000"

echo "1. Health Check"
curl -s "$BASE_URL/health" | python3 -m json.tool
echo -e "\n"

echo "2. Add Task: 'Buy groceries'"
curl -s -X POST "$BASE_URL/tasks" \
  -H "Content-Type: application/json" \
  -d '{"text": "Buy groceries", "due_date": "2025-10-10"}' | python3 -m json.tool
echo -e "\n"

echo "3. Add Task: 'Finish project report'"
curl -s -X POST "$BASE_URL/tasks" \
  -H "Content-Type: application/json" \
  -d '{"text": "Finish project report", "due_date": "2025-10-15"}' | python3 -m json.tool
echo -e "\n"

echo "4. List All Tasks"
curl -s "$BASE_URL/tasks" | python3 -m json.tool
echo -e "\n"

echo "5. Complete Task 1"
curl -s -X POST "$BASE_URL/tasks/1/complete" | python3 -m json.tool
echo -e "\n"

echo "6. List Incomplete Tasks"
curl -s "$BASE_URL/tasks?completed=false" | python3 -m json.tool
echo -e "\n"

echo "7. Get Weather for Boston"
curl -s "$BASE_URL/weather?city=Boston" | python3 -m json.tool
echo -e "\n"

echo "8. Get Weather for NYC"
curl -s "$BASE_URL/weather?city=NYC" | python3 -m json.tool
echo -e "\n"

echo "=========================================="
echo "API Testing Complete!"
echo "=========================================="
