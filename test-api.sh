#!/bin/bash
# Quick test script for local API

echo "🧪 Testing Swift Cover Claims API"
echo "=================================="

# Check if API is running
echo -e "\n1️⃣  Health Check..."
curl -s http://localhost:8000/ | python -m json.tool

echo -e "\n\n2️⃣  Submitting Test Claim..."
curl -X POST http://localhost:8000/submit \
  -H "Content-Type: application/json" \
  -d @test-data.json | python -m json.tool

echo -e "\n\n3️⃣  Listing Submissions..."
curl -s http://localhost:8000/submissions | python -m json.tool

echo -e "\n\n✅ Test Complete"
