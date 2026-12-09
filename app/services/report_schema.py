
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ReportContractInfo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    contract_name: str = Field(min_length=1)
    party_a: str = Field(min_length=1)
    party_b: str = Field(min_length=1)
    contract_type: str = Field(min_length=1)


class ReportRisk(BaseModel):
    model_config = ConfigDict(extra="forbid")

    risk_title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    risk_level: Literal["low", "medium", "high"]
    source_clause: str = Field(min_length=1)


class ReportObligation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: str = Field(min_length=1)
    responsible_party: str = Field(min_length=1)
    due_date: date | None = None
    timing_description: str = Field(min_length=1)
    risk_level: Literal["low", "medium", "high"]


class ContractReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    contract_info: ReportContractInfo
    executive_summary: str = Field(min_length=1)
    key_clauses: list[str]
    risks: list[ReportRisk]
    missing_clauses: list[str]
    recommendations: list[str]
    obligations: list[ReportObligation]
    ai_provider: str = Field(min_length=1)
