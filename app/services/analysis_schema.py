
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ContractClause(BaseModel):
    model_config = ConfigDict(extra="forbid")

    clause_type: str = Field(min_length=1)
    clause_text: str = Field(min_length=1)
    summary: str = Field(min_length=1)
    risk_level: Literal["low", "medium", "high"]


class ContractAnalysis(BaseModel):
    model_config = ConfigDict(extra="forbid")

    parties: list[str]
    clauses: list[ContractClause]
    potential_risks: list[str]
    missing_information: list[str]
