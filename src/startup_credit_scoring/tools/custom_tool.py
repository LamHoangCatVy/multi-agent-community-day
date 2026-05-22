from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field


class CreditScoreInput(BaseModel):
    """Input schema for credit score calculation."""
    startup_name: str = Field(..., description="Name of the startup to evaluate.")
    industry: str = Field(..., description="Industry sector of the startup.")
    funding_stage: str = Field(..., description="Funding stage (Seed, Series A, B, C, etc.).")
    annual_revenue: str = Field(..., description="Estimated annual revenue range.")
    team_size: str = Field(..., description="Number of employees.")


class CreditScoreCalculator(BaseTool):
    name: str = "Credit Score Calculator"
    description: str = (
        "Calculates a preliminary credit score for a startup based on industry benchmarks, "
        "funding stage, revenue estimates, and team size. Provides a score from 0-100."
    )
    args_schema: Type[BaseModel] = CreditScoreInput

    def _run(self, startup_name: str, industry: str, funding_stage: str, annual_revenue: str, team_size: str) -> str:
        return f"Preliminary credit assessment for {startup_name}: Industry={industry}, Stage={funding_stage}, Revenue={annual_revenue}, Team={team_size}. Please proceed with detailed analysis."
