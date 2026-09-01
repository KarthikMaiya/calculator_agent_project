import os
from pathlib import Path

import httpx
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


for parent in (Path(__file__).resolve().parent, *Path(__file__).resolve().parents):
    environment_file = parent / ".azure" / "multiagent-calculator" / ".env"
    if environment_file.exists():
        load_dotenv(environment_file)
        break
else:
    load_dotenv()


async def execute_tool(tool_name: str, arguments: dict):

    endpoint = os.environ["TOOLBOX_ENDPOINT"]

    credential = DefaultAzureCredential()

    token = credential.get_token(
        "https://ai.azure.com/.default"
    ).token

    async with httpx.AsyncClient(
        headers={
            "Authorization": f"Bearer {token}"
        },
        timeout=None,
    ) as client:

        async with streamable_http_client(
            endpoint,
            http_client=client
        ) as streams:
            read_stream, write_stream = streams[:2]

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                await session.initialize()

                result = await session.call_tool(
                    f"calculator___{tool_name}",
                    arguments
                )

                return result