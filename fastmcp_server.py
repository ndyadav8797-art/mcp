from fastmcp import FastMCP
import os
import subprocess
from pathlib import Path

mcp = FastMCP("Dev's VS Code Bridge 🚀")

@mcp.tool()
def read_file(path: str) -> str:
    """Read file content"""
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()

@mcp.tool()
def write_file(path: str, content: str) -> str:
    """Write/create file"""
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    return f"File written: {path}"

@mcp.tool()
def list_directory(path: str) -> list[str]:
    """List directory contents"""
    items = os.listdir(path)
    return [str(Path(path) / item) for item in items]

@mcp.tool()
def run_command(command: str, cwd: str = None) -> str:
    """Execute shell command"""
    result = subprocess.run(command, shell=True, cwd=cwd or os.getcwd(), 
                          capture_output=True, text=True)
    return f"STDOUT:\n{result.stdout}\n\nSTDERR:\n{result.stderr}\n\nReturn Code: {result.returncode}"

if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8000)
