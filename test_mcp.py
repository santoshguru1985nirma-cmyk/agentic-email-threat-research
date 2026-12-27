import asyncio
import sys
import json

from pathlib import Path

from mcp import ClientSession
from mcp import StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    server = StdioServerParameters(
        command=sys.executable,
        args=[
            str(
                Path(__file__).resolve().parent /
                "mcp_server.py"
            )
        ]
    )

    async with stdio_client(server) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            # List available tools
            tools = await session.list_tools()

            print("\nAVAILABLE MCP TOOLS")

            for tool in tools.tools:
                print("-", tool.name)

            # Test sender analysis
            sender_result = await session.call_tool(
                "analyze_sender",
                {
                    "sender":
                        "Document Service <notice@example.com>",
                    "reply_to":
                        "support@example.net"
                }
            )

            print("\nSENDER ANALYSIS")

            print(json.dumps(
                sender_result.model_dump(),
                indent=2
            ))

            # Test URL extraction
            url_result = await session.call_tool(
                "extract_urls",
                {
                    "body":
                        "Review the document at "
                        "https://example.net/document"
                }
            )

            print("\nURL EXTRACTION")

            print(json.dumps(
                url_result.model_dump(),
                indent=2
            ))

            # Test URL analysis
            analysis_result = await session.call_tool(
                "analyze_url",
                {
                    "url":
                        "https://example.net/document"
                }
            )

            print("\nURL ANALYSIS")

            print(json.dumps(
                analysis_result.model_dump(),
                indent=2
            ))


if __name__ == "__main__":
    asyncio.run(main())