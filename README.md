# StartupCreditScoring Crew

Welcome to the StartupCreditScoring Crew project, powered by [crewAI](https://crewai.com). This multi-agent AI system evaluates startup creditworthiness by analyzing financial health, market position, and risk factors to produce a comprehensive credit score and recommendation.

## Installation

Ensure you have Python >=3.10 <3.14 installed on your system. This project uses [UV](https://docs.astral.sh/uv/) for dependency management and package handling.

First, if you haven't already, install uv:

```bash
pip install uv
```

Next, navigate to your project directory and install the dependencies:

```bash
uv sync
```

(Optional) Lock the dependencies and install them by using the CLI command:
```bash
crewai install
```

### Customizing

**Add your AWS credentials and API keys into the `.env` file**

- Modify `src/startup_credit_scoring/config/agents.yaml` to define your agents
- Modify `src/startup_credit_scoring/config/tasks.yaml` to define your tasks
- Modify `src/startup_credit_scoring/crew.py` to add your own logic, tools and specific args
- Modify `src/startup_credit_scoring/main.py` to add custom inputs for your agents and tasks

## Running the Project

To kickstart your crew of AI agents and begin task execution, run this from the root folder of your project:

```bash
$ crewai run
```

To evaluate a specific startup:

```python
from startup_credit_scoring.crew import StartupCreditScoring

inputs = {"startup_name": "Your Startup Name", "current_year": "2026"}
StartupCreditScoring().crew().kickoff(inputs=inputs)
```

This produces a `report.md` file with the credit score, risk assessment, and recommendation.

## Understanding Your Crew

The StartupCreditScoring Crew has 2 AI agents:

- **Financial Analyst**: Researches the startup's financial health, market position, competitors, and industry trends using web search.
- **Credit Assessor**: Evaluates creditworthiness, calculates a 0-100 credit score, and provides a recommendation (Approve / Deny / Conditional Approval).

## Support

For support, questions, or feedback:
- Visit our [documentation](https://docs.crewai.com)
- Reach out to us through our [GitHub repository](https://github.com/joaomdmoura/crewai)
- [Join our Discord](https://discord.com/invite/X4JWnZnxPb)
