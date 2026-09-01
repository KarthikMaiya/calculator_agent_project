import asyncio

from deterministic_router import route


async def main():

    result = await route(
        "multiply",
        {
            "a": 50,
            "b": 40
        }
    )

    print("Result:")
    print(result)


if __name__ == "__main__":
    asyncio.run(main())