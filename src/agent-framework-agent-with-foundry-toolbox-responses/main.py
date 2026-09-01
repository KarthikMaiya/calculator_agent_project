import asyncio
import os
import re
from pathlib import Path

from agent_framework import Agent, AgentResponse, AgentResponseUpdate, Content, ResponseStream
from agent_framework.foundry import FoundryChatClient
from agent_framework_foundry_hosting import FoundryToolbox, ResponsesHostServer
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

from deterministic_router import route

for parent in (Path(__file__).resolve().parent, *Path(__file__).resolve().parents):
    environment_file = parent / ".azure" / "multiagent-calculator" / ".env"
    if environment_file.exists():
        load_dotenv(environment_file)
        break
else:
    load_dotenv()


class RoutedAgent(Agent):
    async def _deterministic_response(self, text: str) -> str:
        match = re.search(
            r"\bmultiply\b.*?(-?\d+(?:\.\d+)?).*?(-?\d+(?:\.\d+)?)\b",
            text,
            re.IGNORECASE,
        )
        if match is None:
            raise ValueError("Deterministic requests must include two numbers after multiply")

        def number(value: str) -> int | float:
            return float(value) if "." in value else int(value)

        result = await route(
            "multiply",
            {
                "a": number(match.group(1)),
                "b": number(match.group(2)),
            },
        )
        return str(result)

    def run(self, messages=None, **kwargs):
        user_text = ""
        if messages:
            message_list = messages if isinstance(messages, (list, tuple)) else [messages]
            for message in reversed(message_list):
                role = message.get("role") if isinstance(message, dict) else getattr(message, "role", None)
                if role == "user":
                    if isinstance(message, dict):
                        content = message.get("content", "")
                        if isinstance(content, list):
                            user_text = " ".join(
                                item.get("text", item.get("input_text", ""))
                                if isinstance(item, dict)
                                else getattr(item, "text", getattr(item, "input_text", ""))
                                for item in content
                            )
                        else:
                            user_text = str(content)
                    else:
                        user_text = message.text
                        if not user_text:
                            user_text = " ".join(
                                getattr(item, "text", "") or getattr(item, "input_text", "")
                                for item in getattr(message, "contents", [])
                            )
                    break

        if "multiply" not in user_text.lower():
            return super().run(messages=messages, **kwargs)

        async def deterministic_stream():
            result = await self._deterministic_response(user_text)
            yield AgentResponseUpdate(
                contents=[Content.from_text(result)],
                role="assistant",
                finish_reason="stop",
            )

        return ResponseStream(deterministic_stream(), finalizer=AgentResponse.from_updates)


async def main():
    credential = DefaultAzureCredential()

    toolbox = FoundryToolbox(credential)
    await toolbox.connect()

    client = FoundryChatClient(
        project_endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        model=os.environ["AZURE_AI_MODEL_DEPLOYMENT_NAME"],
        credential=credential,
    )

    agent = RoutedAgent(
        client=client,
        instructions="You are a helpful calculator assistant.",
        tools=toolbox,
        default_options={"store": False},
    )

    server = ResponsesHostServer(agent)
    await server.run_async()


if __name__ == "__main__":
    asyncio.run(main())