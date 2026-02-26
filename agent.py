import asyncio
import os
import sys
import json
from typing import Optional, Dict, Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from litellm import completion
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Configuration
MCP_SERVER_SCRIPT = os.path.join(os.path.dirname(__file__), "main.py")
LLM_MODEL = "gpt-5-nano" # As requested

# Use environment variables for API Key and Base URL
# User should set LITELLM_API_KEY and LITELLM_BASE_URL in .env or environment
LITELLM_BASE_URL = os.getenv("LITELLM_BASE_URL") 
LITELLM_API_KEY = os.getenv("LITELLM_API_KEY")

async def run_agent():
    # Environment for the server
    server_env = os.environ.copy()
    
    # Ensure GITHUB_TOKEN is present
    if "GITHUB_TOKEN" not in server_env:
        print("Warning: GITHUB_TOKEN not found in environment. MCP Server operations might fail.")

    print(f"Starting MCP Server: {MCP_SERVER_SCRIPT}")
    
    server_params = StdioServerParameters(
        command="python",
        args=[MCP_SERVER_SCRIPT],
        env=server_env
    )

    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                
                # List available tools
                tools_list = await session.list_tools()
                print(f"Connected to MCP Server. Found {len(tools_list.tools)} tools.")
                
                # Convert MCP tools to OpenAI/LiteLLM tool format
                llm_tools = []
                for tool in tools_list.tools:
                    llm_tools.append({
                        "type": "function",
                        "function": {
                            "name": tool.name,
                            "description": tool.description,
                            "parameters": tool.inputSchema
                        }
                    })

                messages = [
                    {"role": "system", "content": "You are a helpful assistant capable of performing GitHub operations using the available tools. Use the tools to answer user questions."}
                ]

                print("\nGitHub Dev Copilot Agent (Type 'quit' to exit)")
                
                while True:
                    try:
                        user_input = input("\nUser: ")
                        if user_input.lower() in ["quit", "exit"]:
                            break
                        
                        messages.append({"role": "user", "content": user_input})

                        # ReAct Loop
                        while True:
                            print(".", end="", flush=True) # Loading indicator
                            
                            # Call LLM
                            response = completion(
                                model=LLM_MODEL,
                                messages=messages,
                                tools=llm_tools,
                                api_base=LITELLM_BASE_URL,
                                api_key=LITELLM_API_KEY
                            )
                            
                            msg = response.choices[0].message
                            # Append assistant message to history
                            # msg object might need to be converted to dict for next call if using raw list
                            # litellm handles the object usually, but let's be safe
                            messages.append(msg)
                            
                            if msg.tool_calls:
                                print(f"\n[Tool Call] {msg.tool_calls[0].function.name}")
                                # Execute tool calls
                                for tool_call in msg.tool_calls:
                                    func_name = tool_call.function.name
                                    arguments_str = tool_call.function.arguments
                                    
                                    if isinstance(arguments_str, str):
                                        try:
                                            func_args = json.loads(arguments_str)
                                        except json.JSONDecodeError:
                                            print(f"Error decoding arguments: {arguments_str}")
                                            func_args = {}
                                    else:
                                        func_args = arguments_str
                                    
                                    try:
                                        # Call MCP tool
                                        result = await session.call_tool(func_name, func_args)
                                        
                                        # Format result for LLM
                                        content_str = ""
                                        if result.content:
                                            for item in result.content:
                                                if item.type == "text":
                                                    content_str += item.text
                                                else:
                                                    content_str += str(item)
                                        else:
                                            content_str = "Tool executed successfully with no output."
                                            
                                    except Exception as e:
                                        content_str = f"Error executing tool: {str(e)}"

                                    messages.append({
                                        "role": "tool",
                                        "tool_call_id": tool_call.id,
                                        "content": content_str
                                    })
                            else:
                                # Final response
                                print(f"\nAgent: {msg.content}")
                                break
                                
                    except KeyboardInterrupt:
                        print("\nInterrupted.")
                        break
                    except Exception as e:
                        print(f"\nAn error occurred in the loop: {e}")
                        break

    except Exception as e:
        print(f"Failed to connect to MCP Server or run agent: {e}")

if __name__ == "__main__":
    asyncio.run(run_agent())

