import asyncio
import os

from dotenv import load_dotenv
from azure.identity import AzureCliCredential

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

load_dotenv()


async def main():
    endpoint ="https://multiagent-calculator-resource.services.ai.azure.com/api/projects/multiagent-calculator/toolboxes/calculator-toolbox/mcp?api-version=v1" 

    credential = AzureCliCredential()

    token = credential.get_token(
        "https://ai.azure.com/.default"
    ).token

    headers = {
        "Authorization": f"Bearer {token}"
    }

    print("Connecting to Toolbox...")

    async with streamablehttp_client(
        endpoint,
        headers=headers
    ) as (read, write, _):

        async with ClientSession(read, write) as session:

            print("Initializing MCP...")
            await session.initialize()

            print("Getting tools...")
            tools = await session.list_tools()

            print("\nTOOLS AVAILABLE:")
            for tool in tools.tools:
                print("-", tool.name)

            print("\nCalling multiply directly...")

            result = await session.call_tool(
                "multiply",
                {
                    "a": 50,
                    "b": 40
                }
            )

            print("\nRESULT:")
            print(result)


if __name__ == "__main__":
    asyncio.run(main())