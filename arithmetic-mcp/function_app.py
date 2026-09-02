import azure.functions as func

app = func.FunctionApp(
    http_auth_level=func.AuthLevel.FUNCTION
)


@app.mcp_tool()
def multiply(a: float, b: float) -> float:
    """
    Multiplies two numbers and returns the result.
    """

    return a * b