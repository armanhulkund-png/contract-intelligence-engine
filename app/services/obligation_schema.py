
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ContractObligation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    obligation_type: str = Field(min_length=1)
    description: str = Field(min_length=1)
    responsible_party: str = Field(min_length=1)

    due_date: date | None = None
    timing_description: str = Field(min_length=1)

    source_clause: str = Field(min_length=1)

    risk_level: Literal["low", "medium", "high"]


class ObligationExtraction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    contract_name: str = Field(min_length=1)

    obligations: list[ContractObligation]
