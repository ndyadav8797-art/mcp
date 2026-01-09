import asyncio
import json
from mcp.server.models import InitializationOptions
import mcp.types as types
from mcp.server import NotificationOptions, Server
import mcp.server.stdio
import aiofiles
import os
import subprocess

server = Server("vscode-mcp-server")

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="read_file",
            description="Read file content",
            inputSchema={
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"]
            }
        ),
        types.Tool(
            name="write_file",
            description="Write/create file",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["path", "content"]
            }
        ),
        types.Tool(
            name="list_directory",
            description="List directory contents",
            inputSchema={
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"]
            }
        ),
        types.Tool(
            name="run_command",
            description="Execute shell command",
            inputSchema={
                "type": "object",
                "properties": {
                    "command": {"type": "string"},
                    "cwd": {"type": "string"}
                },
                "required": ["command"]
            }
        ),
    ]

@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    try:
        if name == "read_file":
            async with aiofiles.open(arguments["path"], 'r', encoding='utf-8') as f:
                content = await f.read()
            return [types.TextContent(type="text", text=content)]
        
        elif name == "write_file":
            async with aiofiles.open(arguments["path"], 'w', encoding='utf-8') as f:
                await f.write(arguments["content"])
            return [types.TextContent(type="text", text=f"File written: {arguments['path']}")]
        
        elif name == "list_directory":
            items = os.listdir(arguments["path"])
            return [types.TextContent(type="text", text=json.dumps(items, indent=2))]
        
        elif name == "run_command":
            cwd = arguments.get("cwd", os.getcwd())
            result = subprocess.run(arguments["command"], shell=True, cwd=cwd, capture_output=True, text=True)
            output = f"STDOUT:\n{result.stdout}\n\nSTDERR:\n{result.stderr}\n\nReturn Code: {result.returncode}"
            return [types.TextContent(type="text", text=output)]
        
    except Exception as e:
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

async def main():
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="vscode-mcp-server",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(main())
