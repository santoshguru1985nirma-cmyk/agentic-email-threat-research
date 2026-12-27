import sys
import json

from pathlib import Path
from mcp import ClientSession
from mcp import StdioServerParameters
from mcp.client.stdio import stdio_client


def extract_result(result):

    if result.isError:
        raise RuntimeError("MCP tool execution failed")

    if result.structuredContent is not None:
        return result.structuredContent

    for item in result.content:

        if item.type == "text":
            return json.loads(item.text)

    raise ValueError("No MCP tool result found")


async def investigate_email(sender, reply_to, body):

    server = StdioServerParameters(
        command=sys.executable,
        args=[
            str(
                Path(__file__).resolve().parent /
                "mcp_server.py"
            )
        ]
    )

    findings = {}

    async with stdio_client(server) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            # Sender analysis
            result = await session.call_tool(
                "analyze_sender",
                {
                    "sender": sender,
                    "reply_to": reply_to
                }
            )

            findings["sender_analysis"] = extract_result(
                result
            )

            # Extract URLs
            result = await session.call_tool(
                "extract_urls",
                {"body": body}
            )

            extracted = extract_result(result)

            findings["url_extraction"] = extracted
            findings["url_analysis"] = []

            # Investigate up to five URLs
            for url in extracted["urls"][:5]:

                result = await session.call_tool(
                    "analyze_url",
                    {"url": url}
                )

                findings["url_analysis"].append(
                    extract_result(result)
                )

            findings["analyzed_url_count"] = len(
                findings["url_analysis"]
            )

    return findings