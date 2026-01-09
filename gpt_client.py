import openai
import json
import subprocess
import sys

class GPTMCPClient:
    def __init__(self, api_key: str):
        self.client = openai.OpenAI(api_key=api_key)
        self.conversation = []
    
    def call_mcp_tool(self, tool_name: str, arguments: dict) -> str:
        """MCP server ko tool call bhejta hai"""
        try:
            cmd = f'echo {json.dumps({"method": "tools/call", "params": {"name": tool_name, "arguments": arguments}})} | python server.py'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            return result.stdout
        except Exception as e:
            return f"Error: {str(e)}"
    
    def chat(self, user_message: str):
        """GPT se chat karo with MCP tools"""
        self.conversation.append({"role": "user", "content": user_message})
        
        tools = [
            {"type": "function", "function": {"name": "read_file", "description": "Read file content", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
            {"type": "function", "function": {"name": "write_file", "description": "Write/create file", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}}},
            {"type": "function", "function": {"name": "edit_file", "description": "Edit file lines", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "start_line": {"type": "number"}, "end_line": {"type": "number"}, "new_content": {"type": "string"}}, "required": ["path", "start_line", "end_line", "new_content"]}}},
            {"type": "function", "function": {"name": "list_directory", "description": "List directory", "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
            {"type": "function", "function": {"name": "run_command", "description": "Run shell command", "parameters": {"type": "object", "properties": {"command": {"type": "string"}, "cwd": {"type": "string"}}, "required": ["command"]}}},
        ]
        
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=self.conversation,
            tools=tools,
            tool_choice="auto"
        )
        
        message = response.choices[0].message
        
        if message.tool_calls:
            for tool_call in message.tool_calls:
                tool_name = tool_call.function.name
                arguments = json.loads(tool_call.function.arguments)
                
                print(f"\n🔧 Tool Call: {tool_name}")
                print(f"📝 Arguments: {arguments}")
                
                result = self.call_mcp_tool(tool_name, arguments)
                print(f"✅ Result: {result}\n")
                
                self.conversation.append({
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [tool_call]
                })
                self.conversation.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })
            
            final_response = self.client.chat.completions.create(
                model="gpt-4",
                messages=self.conversation
            )
            assistant_message = final_response.choices[0].message.content
        else:
            assistant_message = message.content
        
        self.conversation.append({"role": "assistant", "content": assistant_message})
        return assistant_message

if __name__ == "__main__":
    api_key = input("OpenAI API Key: ")
    client = GPTMCPClient(api_key)
    
    print("🤖 GPT + MCP Client Ready!")
    print("Type 'exit' to quit\n")
    
    while True:
        user_input = input("You: ")
        if user_input.lower() == 'exit':
            break
        
        response = client.chat(user_input)
        print(f"\nGPT: {response}\n")
