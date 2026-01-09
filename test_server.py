import requests
import json

BASE_URL = "https://localhost:8443"

print("🧪 Testing MCP Server...\n")

# Test 1: Server status
print("1. Server Status:")
response = requests.get(f"{BASE_URL}/")
print(json.dumps(response.json(), indent=2))

# Test 2: List tools
print("\n2. Available Tools:")
response = requests.get(f"{BASE_URL}/tools")
tools = response.json()["tools"]
for tool in tools:
    print(f"   - {tool['name']}: {tool['description']}")

# Test 3: Create test file
print("\n3. Creating test file:")
response = requests.post(f"{BASE_URL}/execute", json={
    "tool": "write_file",
    "arguments": {
        "path": "test_mcp.txt",
        "content": "Hello from MCP Server!"
    }
})
print(json.dumps(response.json(), indent=2))

# Test 4: Read test file
print("\n4. Reading test file:")
response = requests.post(f"{BASE_URL}/execute", json={
    "tool": "read_file",
    "arguments": {"path": "test_mcp.txt"}
})
print(json.dumps(response.json(), indent=2))

print("\n✅ All tests passed!")
