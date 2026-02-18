import json
import os
from datetime import datetime
from typing import ClassVar, Type, Any, Dict

from langchain.tools import BaseTool
from pydantic import BaseModel, Field


class SaveResultsInput(BaseModel):
    path: str = Field(description="Absolute or project-relative file path to save JSON into")
    data: Dict[str, Any] = Field(description="Dictionary payload to append or write as JSON")
    append: bool = Field(default=True, description="Append to JSON lines (.jsonl) if true, else overwrite .json")


class SaveResultsTool(BaseTool):
    name: ClassVar[str] = "save_results"
    description: ClassVar[str] = (
        "Saves results to disk as JSON. If append=true, writes newline-delimited JSON (.jsonl)."
        " Otherwise writes a single JSON object (.json)."
    )
    args_schema: ClassVar[Type[BaseModel]] = SaveResultsInput

    def _run(self, path: str, data, append: bool = True) -> str:
        try:
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)

            # Add a timestamp for traceability
            if isinstance(data, dict):
                data = {**data, "_saved_at": datetime.utcnow().isoformat() + "Z"}

            if append:
                # JSON Lines format
                with open(path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(data, ensure_ascii=False) + "\n")
            else:
                # Single JSON object overwrite
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)

            return f"Saved results to {os.path.abspath(path)}"
        except Exception as e:
            return f"Error saving results: {e}"

    async def _arun(self, path: str, data, append: bool = True):
        raise NotImplementedError("SaveResultsTool does not support async")


