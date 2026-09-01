import os
from pathlib import Path

from azure.identity import DefaultAzureCredential
from agent_framework_foundry_hosting import FoundryToolbox
from dotenv import load_dotenv


for parent in (Path(__file__).resolve().parent, *Path(__file__).resolve().parents):
    environment_file = parent / ".azure" / "multiagent-calculator" / ".env"
    if environment_file.exists():
        load_dotenv(environment_file)
        break
else:
    load_dotenv()


async def route(operation: str, arguments: dict):
    """
    Deterministically routes an operation to a tool in Foundry Toolbox.

    The LLM is NOT involved in this function.
    """

    credential = DefaultAzureCredential()

    if operation == "multiply":
        async with FoundryToolbox(credential) as toolbox:
            result = await toolbox.call_tool(
                "calculator___multiply",
                **arguments,
            )

        if isinstance(result, list) and result and getattr(result[0], "text", None) is not None:
            return result[0].text
        return result

    raise ValueError(f"Unsupported operation: {operation}")