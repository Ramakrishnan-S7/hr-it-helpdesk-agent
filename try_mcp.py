import asyncio
import sys

from fastmcp import Client


async def main(me, target):
    server = {
        "command": sys.executable,
        "args": ["mcp_server.py"],
        "env": {"CURRENT_EMPLOYEE_ID": me},
    }
    async with Client({"mcpServers": {"employee_db": server}}) as client:
        print("Tools:", [tool.name for tool in await client.list_tools()])
        result = await client.call_tool("get_leave_balance", {"employee_id": target})
        print(f"{me} asks about {target}:", result.content[0].text)


asyncio.run(main(sys.argv[1], sys.argv[2]))