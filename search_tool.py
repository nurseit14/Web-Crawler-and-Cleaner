from langchain.tools import BaseTool
from typing import ClassVar, Type
from pydantic import BaseModel, Field


class CleanTextInput(BaseModel):
    text: str = Field(description="Raw text to clean")
    min_length: int = Field(default=0, description="Drop lines shorter than this length")


class CleanTextTool(BaseTool):
    name: ClassVar[str] = "clean_text"
    description: ClassVar[str] = (
        "Cleans scraped text: trims whitespace, removes duplicate blank lines,"
        " collapses repeated spaces, removes very short lines, and normalizes quotes."
    )
    args_schema: ClassVar[Type[BaseModel]] = CleanTextInput

    def _run(self, text: str, min_length: int = 0) -> str:
        lines = [line.strip() for line in text.splitlines()]
        filtered = [ln for ln in lines if len(ln) >= min_length]
        collapsed = []
        for ln in filtered:
            if not ln:
                if collapsed and collapsed[-1] == "":
                    continue
                collapsed.append("")
            else:
                normalized = " ".join(ln.split())
                normalized = (
                    normalized.replace("“", '"').replace("”", '"')
                    .replace("‘", "'").replace("’", "'")
                )
                collapsed.append(normalized)

        result = "\n".join(collapsed).strip()
        return result

    async def _arun(self, text: str, min_length: int = 0):
        raise NotImplementedError("CleanTextTool does not support async")

class SortLinesInput(BaseModel):
    text: str = Field(description="Text to sort, typically the cleaned text")
    reverse: bool = Field(default=False, description="Sort descending if true")


class SortLinesTool(BaseTool):
    name: ClassVar[str] = "sort_lines"
    description: ClassVar[str] = (
        "Sorts lines of text alphabetically. Useful after cleaning to order items."
    )
    args_schema: ClassVar[Type[BaseModel]] = SortLinesInput

    def _run(self, text: str, reverse: bool = False) -> str:
        lines = [ln for ln in (ln.strip() for ln in text.splitlines()) if ln]
        lines.sort(reverse=reverse)
        return "\n".join(lines)

    async def _arun(self, text: str, reverse: bool = False):
        raise NotImplementedError("SortLinesTool does not support async")

# tools/search_tool.py
from langchain.utilities import GoogleSerperAPIWrapper
from langchain.tools import Tool

def build_search_tool():
    search = GoogleSerperAPIWrapper()
    return Tool(
        name="search",
        func=search.run,
        description="Useful for finding websites or URLs when the user doesn’t provide one. Input should be a search query (e.g., 'latest OpenAI blog post')."
    )