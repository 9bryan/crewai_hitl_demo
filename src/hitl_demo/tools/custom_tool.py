from typing import Type

from pydantic import BaseModel, Field

from crewai.tools import BaseTool


class AddNumbersToolInput(BaseModel):
    """Input schema for AddNumbersTool."""

    x: float = Field(..., description="First number to add.")
    y: float = Field(..., description="Second number to add.")


class AddNumbersTool(BaseTool):
    name: str = "Add numbers"
    description: str = "Add two numbers and return the sum."
    args_schema: Type[BaseModel] = AddNumbersToolInput

    def _run(self, x: float, y: float) -> str:
        return str(x + y)
