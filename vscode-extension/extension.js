const vscode = require('vscode');
const { spawn } = require('child_process');

let mcpProcess;

function activate(context) {
    console.log('GPT MCP Bridge activated!');
    
    // Start MCP server
    mcpProcess = spawn('python', ['c:\\Users\\DEV\\UE5\\mcp\\server.py']);
    
    let disposable = vscode.commands.registerCommand('gpt-mcp.chat', async () => {
        const input = await vscode.window.showInputBox({ prompt: 'Ask GPT anything' });
        if (!input) return;
        
        // Send to MCP server
        mcpProcess.stdin.write(JSON.stringify({
            jsonrpc: '2.0',
            method: 'tools/call',
            params: { name: 'list_directory', arguments: { path: vscode.workspace.rootPath } }
        }) + '\n');
        
        vscode.window.showInformationMessage('Sent to GPT!');
    });
    
    context.subscriptions.push(disposable);
}

function deactivate() {
    if (mcpProcess) mcpProcess.kill();
}

module.exports = { activate, deactivate };
