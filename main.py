from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import asyncio
import os

from openai import api_key

load_dotenv()


model = ChatOpenAI(
    model="nvidia/nemotron-3-nano-30b-a3b",
    temperature=0.0,
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY")
)


server_params = StdioServerParameters(
    command="npx",
    env={"FIRECRAWL_API_KEY": os.getenv("FIRECRAWL_API_KEY")},
    args=["firecrawl-mcp"],
)

async def main():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await load_mcp_tools(session)
            agent = create_agent(model,tools)
            messages = [
                {
                    "role": "system",
                    "content": "You're a helpful assistant. that can scrape websites, crawl pages, and extract data using Firecrawl tools. Think step by step and use appropriate tools to help the use."
                }
            ]
            print("Available tools: ", *[("\n" + tool.name) for tool in tools])
            print("-" * 60)


            while True:
                user_input = input("\nYou: ")
                if user_input == "quit":
                    print("Goodbye!")
                    break
                messages.append({"role": "user", "content": user_input[:175000]})

                try:
                    agent_response = await agent.ainvoke({"messages": messages})
                    ai_message = agent_response["messages"][-1].content
                    print("\nAgent: ", ai_message)
                except Exception as e:
                    print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())