# Warning control
import warnings
import dotenv

dotenv.load_dotenv()  # Load environment variables from .env file
warnings.filterwarnings('ignore')

import os
import yaml
from crewai import Agent, Task, Crew

def clear_console():
	import os
	import platform

	if platform.system() == "Windows":
		os.system("cls")
	else:
		os.system("clear")

clear_console()

from crew_lib import build_llm_from_selection
selected_llm = build_llm_from_selection()

# Define file paths for YAML configurations
files = {
    'agents': 'config/agents.yaml',
    'tasks': 'config/tasks.yaml'
}

# Load configurations from YAML files
configs = {}
for config_type, file_path in files.items():
    with open(file_path, 'r') as file:
        configs[config_type] = yaml.safe_load(file)

# Assign loaded configurations to specific variables
agents_config = configs['agents']
tasks_config = configs['tasks']

from crewai_tools import FileReadTool
csv_tool = FileReadTool(file_path='./support_tickets_data.csv')

# Creating Agents
suggestion_generation_agent = Agent(
  config=agents_config['suggestion_generation_agent'],
  tools=[csv_tool],
  llm=selected_llm
)

reporting_agent = Agent(
  config=agents_config['reporting_agent'],
  tools=[csv_tool],
  llm=selected_llm
)

chart_generation_agent = Agent(
  config=agents_config['chart_generation_agent'],
  allow_code_execution=False,
  llm=selected_llm
)

# Creating Tasks
suggestion_generation = Task(
  config=tasks_config['suggestion_generation'],
  agent=suggestion_generation_agent
)

table_generation = Task(
  config=tasks_config['table_generation'],
  agent=reporting_agent
)

chart_generation = Task(
  config=tasks_config['chart_generation'],
  agent=chart_generation_agent
)

final_report_assembly = Task(
  config=tasks_config['final_report_assembly'],
  agent=reporting_agent,
  context=[suggestion_generation, table_generation, chart_generation]
)


# Creating Crew
support_report_crew = Crew(
  agents=[
    suggestion_generation_agent,
    reporting_agent,
    chart_generation_agent
  ],
  tasks=[
    suggestion_generation,
    table_generation,
    chart_generation,
    final_report_assembly
  ],
  verbose=True
)

# support_report_crew.train(n_iterations=1, filename='training.pkl')
support_report_crew.test(1, eval_llm='gpt-5')
# support_report_crew.kickoff()