from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from src.pelatihanindoprima.tools.tool_forecast import Tool_prophet
from pydantic import BaseModel, Field
# If you want to run a snippet of code before or after the crew starts,
# you can use the @before_kickoff and @after_kickoff decorators
# https://docs.crewai.com/concepts/crews#example-crew-class-with-decorators

@CrewBase
class CrewForecast():
    """CrewForecast crew"""

    agents: list[BaseAgent]
    tasks: list[Task]

    class ProphetOutput(BaseModel):
        status: str
        total_prediksi: int
        trend: str
        prediksi_awal: dict
        prediksi_akhir: dict

    # Learn more about YAML configuration files here:
    # Agents: https://docs.crewai.com/concepts/agents#yaml-configuration-recommended
    # Tasks: https://docs.crewai.com/concepts/tasks#yaml-configuration-recommended
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"
    
    # If you would like to add tools to your agents, you can learn more about it here:
    # https://docs.crewai.com/concepts/agents#agent-tools
    @agent
    def agent_forecast(self) -> Agent:
        return Agent(
            config=self.agents_config['agent_forecast'], # type: ignore[index]
            verbose=True,
            tools=[Tool_prophet()],
            max_iter=3,  # Batasi iterasi
        )

    # To learn more about structured task outputs,
    # task dependencies, and task callbacks, check out the documentation:
    # https://docs.crewai.com/concepts/tasks#overview-of-a-task
    @task
    def task_forecast(self) -> Task:
        return Task(
            config=self.tasks_config['task_forecast'], # type: ignore[index]
            output_json=ProphetOutput,
        )

    @crew
    def crew(self) -> Crew:
        """Creates the CrewForecast crew"""
        # To learn how to add knowledge sources to your crew, check out the documentation:
        # https://docs.crewai.com/concepts/knowledge#what-is-knowledge

        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
            # process=Process.hierarchical, # In case you wanna use that instead https://docs.crewai.com/how-to/Hierarchical/
        )
