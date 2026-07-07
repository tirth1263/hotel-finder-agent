from __future__ import annotations

import asyncio
import os
import shutil
from textwrap import dedent
from typing import Any


DEFAULT_MODEL = "deepseek-ai/DeepSeek-V3-0324"


def airbnb_mcp_args(ignore_robots_txt: bool = True) -> list[str]:
    """Return the npx arguments for the OpenBNB Airbnb MCP server."""
    args = ["-y", "@openbnb/mcp-server-airbnb"]
    if ignore_robots_txt:
        args.append("--ignore-robots-txt")
    return args


def response_template(search_mode: str) -> str:
    if search_mode == "Listing Details":
        return """
        Return one detailed property profile with:
        - Rating, review count, neighborhood, and full address when available.
        - Price breakdown and booking link when available.
        - Amenities grouped by recreation, dining, work, transport, accessibility, and family.
        - Policies for check-in, checkout, cancellation, pets, parking, and extra guests.
        - Nearby attractions and practical travel notes.
        - A short recommendation summary explaining who this property is best for.
        """

    if search_mode == "Advanced Search":
        return """
        Return a ranked comparison of hotels matching the structured filters:
        - Start with a concise recommendation summary.
        - Include a markdown table with hotel name, rating, nightly price, total estimate, neighborhood, standout amenities, and booking link.
        - Explain the best overall value, best luxury pick, best budget pick, and best location pick.
        - Mention tradeoffs clearly when a property misses one of the requested preferences.
        """

    return """
    Return a concise hotel shortlist:
    - Start with the best 3 to 5 options.
    - Include direct booking links whenever the MCP data provides them.
    - Show prices, ratings, review counts, location context, and standout amenities.
    - End with a practical next step for refining the search.
    """


def build_agent_instructions(message: str, params: dict[str, Any]) -> str:
    search_mode = params.get("search_mode", "Quick Search")
    max_results = params.get("max_results", 20)

    return dedent(
        f"""
        You are an advanced Hotel Finder assistant powered by Airbnb-style property data through MCP tools.
        Your goal is to help the user discover hotel and stay options that fit their location, dates, guests, budget, and preferences.

        Current search mode: {search_mode}
        Maximum results to consider: {max_results}

        User query:
        {message}

        Search parameters:
        {params}

        Required behavior:
        - Use the available MCP tools before giving recommendations.
        - Use the location and date parameters from the user's request when calling search tools.
        - For a specific property request, retrieve listing details when a listing ID or exact property name is available.
        - Prefer specific facts from the tool response over generic travel advice.
        - Include direct booking links when available.
        - If data is unavailable, write "Not available" instead of guessing.
        - Format the answer with clear markdown headings, tables, and short recommendation notes.

        Output format:
        {response_template(search_mode)}
        """
    ).strip()


async def _execute_agent(message: str, params: dict[str, Any], api_key: str) -> str:
    try:
        from agno.agent import Agent
        from agno.models.nebius import Nebius
        from agno.tools.mcp import MCPTools
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
    except ImportError as exc:
        return (
            "Dependency error: install the project requirements before running a "
            f"live search. Missing import: {exc.name or exc}"
        )

    os.environ["NEBIUS_API_KEY"] = api_key

    server_params = StdioServerParameters(
        command="npx",
        args=airbnb_mcp_args(bool(params.get("ignore_robots_txt", True))),
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            mcp_tools = MCPTools(session=session)
            await mcp_tools.initialize()

            agent = Agent(
                tools=[mcp_tools],
                instructions=build_agent_instructions(message, params),
                markdown=True,
                show_tool_calls=True,
                model=Nebius(
                    id=params.get("model_id", DEFAULT_MODEL),
                    api_key=api_key,
                    temperature=float(params.get("temperature", 0.3)),
                ),
            )
            response = await agent.arun(message)
            return str(response.content)


async def run_hotel_agent(
    message: str,
    params: dict[str, Any] | None = None,
    api_key: str | None = None,
) -> str:
    """Run the live hotel agent with timeout and user-friendly errors."""
    params = params or {}
    api_key = api_key or os.getenv("NEBIUS_API_KEY", "")

    if not api_key:
        return "Authentication error: please provide a Nebius API key."

    if not shutil.which("npx"):
        return (
            "Runtime error: Node.js and npx are required for the Airbnb MCP server. "
            "Install Node.js 20 or use the provided Dockerfile."
        )

    timeout = float(params.get("timeout", 30))
    try:
        return await asyncio.wait_for(_execute_agent(message, params, api_key), timeout)
    except TimeoutError:
        return (
            "Timeout error: the hotel search took too long. Try a narrower location, "
            "fewer filters, or a higher timeout."
        )
    except Exception as exc:
        error_message = str(exc)
        lower = error_message.lower()
        if "rate" in lower and "limit" in lower:
            return "Rate limit error: wait a moment, then try again."
        if "auth" in lower or "api key" in lower or "unauthorized" in lower:
            return "Authentication error: check your Nebius API key and permissions."
        if "network" in lower or "connection" in lower:
            return "Network error: the app could not reach the hotel data service."
        return f"Unexpected error: {error_message}"

