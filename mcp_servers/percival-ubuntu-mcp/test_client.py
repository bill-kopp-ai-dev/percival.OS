#!/usr/bin/env python3
"""
Test client for Ubuntu MCP Server
"""

import asyncio
import json
import os
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

_ROOT = Path(__file__).resolve().parent
_SRC = _ROOT / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))


def _extract_payload(text: str):
    payload = json.loads(text)
    if not payload.get("ok", False):
        error = payload.get("error", {})
        raise RuntimeError(f"MCP tool failed: {error.get('type')}: {error.get('message')}")
    return payload.get("data")


async def run_mcp_client():
    """Test the MCP server using a client"""
    
    print("🚀 Starting Ubuntu MCP Server test...")
    
    # Start the server process
    server_env = dict(os.environ)
    server_env["PYTHONPATH"] = f"{_SRC}{os.pathsep}{server_env.get('PYTHONPATH', '')}".rstrip(os.pathsep)
    server_params = StdioServerParameters(
        command="python3",
        args=["-m", "percival_ubuntu_mcp"],
        env=server_env
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the session
            await session.initialize()
            
            print("✅ Connected to Ubuntu MCP Server")
            
            # List available tools
            tools = await session.list_tools()
            print(f"\n📋 Available tools: {[tool.name for tool in tools.tools]}")
            
            # Test system info
            print("\n🖥️  Testing system info...")
            result = await session.call_tool("ubuntu_get_system_info", {"detailed": True})
            system_info = _extract_payload(result.content[0].text)
            print(f"OS: {system_info['os_info'].get('PRETTY_NAME', 'Unknown')}")
            print(f"User: {system_info['current_user']}")
            
            # Test directory listing
            print("\n📁 Testing directory listing...")
            result = await session.call_tool("ubuntu_list_directory", {"path": "/tmp"})
            items = _extract_payload(result.content[0].text)
            print(f"Found {len(items)} items in /tmp")
            
            # Test command execution
            print("\n⚡ Testing command execution...")
            result = await session.call_tool("ubuntu_execute_command", {
                "command": "echo 'Hello from MCP client!'"
            })
            cmd_result = _extract_payload(result.content[0].text)
            print(f"Command output: {cmd_result['stdout'].strip()}")
            
            # Test file operations
            print("\n📝 Testing file operations...")
            test_content = "This is a test from the MCP client"
            result = await session.call_tool("ubuntu_write_file", {
                "file_path": "/tmp/mcp_client_test.txt",
                "content": test_content
            })
            _extract_payload(result.content[0].text)
            
            result = await session.call_tool("ubuntu_read_file", {
                "file_path": "/tmp/mcp_client_test.txt"
            })
            read_content = _extract_payload(result.content[0].text)["content"]
            print(f"File content: {read_content}")
            
            # Test package search
            print("\n🔍 Testing package search...")
            result = await session.call_tool("ubuntu_search_packages", {"query": "curl"})
            search_output = _extract_payload(result.content[0].text)["stdout"]
            lines = search_output.split('\n')[:5]  # First 5 lines
            print("Package search results:")
            for line in lines:
                if line.strip():
                    print(f"  {line.strip()}")
            
            print("\n✅ All MCP tests completed successfully!")


async def simple_test():
    """Simple test without full MCP protocol"""
    print("🧪 Running simple functionality test...")
    
    from percival_ubuntu_mcp.server import create_secure_policy, SecureUbuntuController
    
    policy = create_secure_policy()
    controller = SecureUbuntuController(policy)
    
    # Test basic operations
    print("✅ Controller created")
    
    # Test command
    result = await controller.execute_command("whoami")
    print(f"Current user: {result['stdout'].strip()}")
    
    # Test system info
    info = controller.get_system_info()
    print(f"OS: {info['os_info'].get('PRETTY_NAME', 'Unknown')}")
    
    print("✅ Simple test completed")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--simple":
        asyncio.run(simple_test())
    else:
        asyncio.run(run_mcp_client())
