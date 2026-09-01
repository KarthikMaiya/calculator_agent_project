import azure.functions as func

app = func.FunctionApp(
    http_auth_level=func.AuthLevel.FUNCTION
)


@app.mcp_tool()
def multiply(context: func.MCPToolContext):
    """
    Multiplies two numbers and returns the result.
    """

    a = context.tool_arguments.get("a")
    b = context.tool_arguments.get("b")

    return a * b