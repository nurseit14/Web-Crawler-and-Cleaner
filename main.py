import os
from dotenv import load_dotenv
from langchain_community.chat_models import ChatTongyi
from langchain.tools.render import render_text_description
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder

from tools.web_crawler_tool import ScrapeWebsiteTool
from tools.human_input_tool import HumanInputTool
from tools.search_tool import CleanTextTool, SortLinesTool
from tools.save_results_tool import SaveResultsTool

load_dotenv()

llm = ChatTongyi(
    model_name="qwen-max",
    temperature=0.0,
    dashscope_api_key=os.getenv("DASHSCOPE_API_KEY")
)

tools = [
    ScrapeWebsiteTool(),
    HumanInputTool(),
    CleanTextTool(),
    SortLinesTool(),
    SaveResultsTool(),
]

# Render tool descriptions for the prompt
tools_description = render_text_description(tools)
tool_names = ", ".join([t.name for t in tools])

system_prompt = """
You are a helpful web research assistant.
You have access to the following tools:
{tools}

When you decide to use a tool, you must reference it by one of its names from this list: {tool_names}.

If the user asks you to analyze, summarize, or read a website but does NOT provide a URL, you MUST use the "ask_human_for_url" tool to get one.
Once you have the URL, use "scrape_website" to fetch content. If the user asks to clean the text, call "clean_text" with the scraped text and any options they specify. If they ask to sort items, call "sort_lines" on the cleaned text. If they ask to save results, call "save_results" with a path and a JSON payload (e.g., original_text, cleaned_text, sorted_text, url). Then answer the question using the processed text.
Never guess a URL. Always ask the human if unsure.
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    MessagesPlaceholder("chat_history", optional=True),
    ("human", "{input}"),
    MessagesPlaceholder("agent_scratchpad"),
]).partial(tools=tools_description, tool_names=tool_names)

agent = create_tool_calling_agent(llm, tools, prompt)

agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True,
    max_iterations=8,
    early_stopping_method="force",
)

print("Web Scraping Agent — Will ask you for URLs!")
print("Examples: 'Summarize this site', 'Read this page for me', etc.")
print("Type 'quit' to exit.\n")

while True:
    user_query = input("You: ")
    if user_query.lower() in ["quit", "exit", "q"]:
        print("Goodbye!")
        break

    print("\nAgent is working...")
    try:
        result = agent_executor.invoke({"input": user_query})
        print(f"\nFinal Answer:\n{result['output']}")
    except Exception as e:
        print(f"Error: {e}")

    print("\n" + "─"*60 + "\n")