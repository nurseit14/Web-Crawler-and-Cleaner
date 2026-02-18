from langchain.tools import BaseTool
from typing import Optional, Type, ClassVar
from pydantic import BaseModel, Field
import re

class HumanInputInput(BaseModel):
    query:str = Field(description="The question or prompt to show the user.")

class HumanInputTool(BaseTool):
    name: ClassVar[str] = "ask_human_for_url"
    description: ClassVar[str] = "Asks the human user to provide a valid website URL. Use this when you need a URL to scrape but none was given."
    args_schema: ClassVar[Type[BaseModel]] = HumanInputInput

    def _run(self, query: str) -> str:
        print(f"\n[AGENT REQUEST] {query}")
        print("Please paste a valid URL (e.g., https://example.com):")

        while True:
            user_input = input("URL: ").strip()
            if self.is_valid_url(user_input):
                return user_input
            else:
                print("Invalid URL. Please enter a valid http or https URL.")

    def is_valid_url(self, url: str) -> bool:
        url_pattern = re.compile(
            r'^(https?://)'
            r'(([A-Za-z0-9-]+\.)+[A-Za-z]{2,})'
            r'(:\d+)?'
            r'(/.*)?$',
            re.IGNORECASE
        )
        return re.match(url_pattern, url) is not None

    async def _arun(self, query: str):
        raise NotImplementedError("HumanInputTool does not support async")