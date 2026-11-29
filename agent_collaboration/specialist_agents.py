
class SpecialistAgentManager:
    def __init__(self):
        self.agents = []

    # Create an agent dynamically using details from the Lead Agent
    def create_agent(self, name, role, task, dependencies=None):
        agent = {
            "name": name,
            "role": role,
            "task": task,
            "dependencies": dependencies or [],
            "status": "assigned",
            "output": None
        }

        self.agents.append(agent)
        return agent

    # Get all created agents
    def get_agents(self):
        return self.agents

    # Find an agent by name
    def get_agent(self, name):
        for agent in self.agents:
            if agent["name"] == name:
                return agent

        return None

    # Update an agent's status and output
    def update_agent(self, name, status, output=None):
        agent = self.get_agent(name)

        if agent is None:
            return None

        agent["status"] = status
        agent["output"] = output
        return agent

    # Clear agents before starting a new task
    def reset_agents(self):
        self.agents = []
