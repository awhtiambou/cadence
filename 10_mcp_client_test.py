import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    params = StdioServerParameters(command="python", args=["mcp_server.py"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("Tools exposed:", [t.name for t in tools.tools])
            res = await session.call_tool("get_routes_at_stop", {"stop_name": "Berri-UQAM"})
            print("Result:", res.content)

asyncio.run(main())