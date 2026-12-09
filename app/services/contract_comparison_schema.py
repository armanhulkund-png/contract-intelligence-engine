
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ClauseDifference(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: str = Field(min_length=1)

    contract_a_clause: str = Field(min_length=1)

    contract_b_clause: str = Field(min_length=1)

    difference: str = Field(min_length=1)

    risk_impact: str = Field(min_length=1)

    risk_level: Literal["low", "medium", "high"]


class ContractComparison(BaseModel):
    model_config = ConfigDict(extra="forbid")

    overall_summary: str = Field(min_length=1)

    differences: list[ClauseDifference]

    clauses_missing_from_a: list[str]

    clauses_missing_from_b: list[str]

    recommendations: list[str]
