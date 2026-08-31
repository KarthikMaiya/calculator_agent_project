import json

import azure.functions as func

app = func.FunctionApp(
    http_auth_level=func.AuthLevel.FUNCTION
)


@app.mcp_tool_trigger(
    arg_name="context",
    tool_name="multiply",
    description="Multiplies two numbers and returns the result.",
    tool_properties=json.dumps(
        [
            {
                "propertyName": "a",
                "propertyType": "number",
                "description": "The first number.",
                "isRequired": True,
            },
            {
                "propertyName": "b",
                "propertyType": "number",
                "description": "The second number.",
                "isRequired": True,
            },
        ]
    ),
)
def multiply(context: str) -> float:
    """
    Multiplies two numbers and returns the result.
    """

    arguments = json.loads(context)["arguments"]
    a = arguments["a"]
    b = arguments["b"]

    return a * b