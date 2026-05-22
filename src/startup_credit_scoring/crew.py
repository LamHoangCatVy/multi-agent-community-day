from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
import os
from crewai import LLM

from startup_credit_scoring.tools.auditable_search import AuditableSerperDevTool, SearchAuditLog

agents_config = 'config/agents.yaml'
tasks_config = 'config/tasks.yaml'

llm = LLM(model="bedrock/us.amazon.nova-pro-v1:0")


@CrewBase
class StartupCreditScoring():
    """Startup Credit Scoring crew — evaluates startup creditworthiness with a 5-agent pipeline."""

    agents: list[BaseAgent]
    tasks: list[Task]

    @agent
    def financial_analyst(self) -> Agent:
        search_tool = AuditableSerperDevTool(
            api_key=os.getenv('SERPER_API_KEY'),
            agent_name="Financial Analyst",
        )
        return Agent(
            config=self.agents_config['financial_analyst'], # type: ignore[index]
            verbose=True,
            tools=[search_tool],
            llm=llm,
        )

    @agent
    def market_analyst(self) -> Agent:
        search_tool = AuditableSerperDevTool(
            api_key=os.getenv('SERPER_API_KEY'),
            agent_name="Market Analyst",
        )
        return Agent(
            config=self.agents_config['market_analyst'], # type: ignore[index]
            verbose=True,
            tools=[search_tool],
            llm=llm,
        )

    @agent
    def team_evaluator(self) -> Agent:
        search_tool = AuditableSerperDevTool(
            api_key=os.getenv('SERPER_API_KEY'),
            agent_name="Team Evaluator",
        )
        return Agent(
            config=self.agents_config['team_evaluator'], # type: ignore[index]
            verbose=True,
            tools=[search_tool],
            llm=llm,
        )

    @agent
    def risk_assessor(self) -> Agent:
        return Agent(
            config=self.agents_config['risk_assessor'], # type: ignore[index]
            verbose=True,
            llm=llm,
        )

    @agent
    def compliance_officer(self) -> Agent:
        return Agent(
            config=self.agents_config['compliance_officer'], # type: ignore[index]
            verbose=True,
            llm=llm,
        )

    @task
    def financial_analysis_task(self) -> Task:
        return Task(
            config=self.tasks_config['financial_analysis_task'], # type: ignore[index]
        )

    @task
    def market_analysis_task(self) -> Task:
        return Task(
            config=self.tasks_config['market_analysis_task'], # type: ignore[index]
        )

    @task
    def team_evaluation_task(self) -> Task:
        return Task(
            config=self.tasks_config['team_evaluation_task'], # type: ignore[index]
        )

    @task
    def risk_assessment_task(self) -> Task:
        return Task(
            config=self.tasks_config['risk_assessment_task'], # type: ignore[index]
            context=[
                self.financial_analysis_task(),
                self.market_analysis_task(),
                self.team_evaluation_task(),
            ],
        )

    @task
    def compliance_scoring_task(self) -> Task:
        return Task(
            config=self.tasks_config['compliance_scoring_task'], # type: ignore[index]
            context=[self.risk_assessment_task()],
            output_file='report.md',
        )

    @crew
    def crew(self) -> Crew:
        """Creates the StartupCreditScoring crew with streaming enabled."""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
            stream=True,
        )


def build_agent_query(task_description: str, startup_name: str, context_outputs: list[str] | None = None) -> str:
    """Build a query string for an agent from the task description and previous context."""
    query = task_description.replace("{startup_name}", startup_name)
    query = query.replace("{current_year}", "2026")

    if context_outputs:
        labels = [
            "FINANCIAL ANALYSIS", "MARKET ANALYSIS", "TEAM EVALUATION",
            "RISK ASSESSMENT",
        ]
        parts = []
        for i, ctx in enumerate(context_outputs):
            label = labels[i] if i < len(labels) else f"PREVIOUS STEP {i+1}"
            parts.append(f"--- {label} OUTPUT ---\n{ctx}\n--- END {label} ---")
        query += "\n\n" + "\n\n".join(parts)

    return query
