import logging

from core.artificial_intelligence.models import Agent
from core.artificial_intelligence.tools.tools import AgentTools
from core.artificial_intelligence.agents.base_agent import BaseAgent


logger = logging.getLogger(__name__)

class OrchestratorAgent(BaseAgent):
    def __init__(self, agent_obj: Agent):
        super().__init__()
        self.agent_obj = agent_obj

        self.agent_tools = AgentTools()

        self.available_tools = {
            "rag_context": [self.agent_tools.get_rag_context_tool(self.agent_obj.opensearch_index)],
            "database_context": [self.agent_tools.get_database_tool()]
        }

        agent_tools = self._build_agent_tools(self.agent_obj.tools)

        self.agent = self.build_agent(
            self.agent_obj,
            tools=agent_tools,
            system_prompt=self._generate_system_prompt(self.agent_obj.tools)
        )


    def _build_agent_tools(self, tools):
        agent_tools = []

        for tool in tools:
            agent_tool = self.available_tools.get(tool)

            if agent_tool:
                agent_tools.extend(agent_tool)
        
        return agent_tools


    def _build_rag_tool_prompt(self):
        return """
        get_rag_context
        - PRIMARY SOURCE: Mandatory tool for internal, technical, or private company data.
        - ACTION: You MUST call this tool first for any factual inquiry.
        - GROUNDING: Use the results to ground your entire response.
        """
    

    def _build_prompt_rules(self, tools):
        rules = []

        if tools:
            rules.append("\n## TOOL USAGE RULES")
            if "rag_context" in tools:
                rules.append("- Use the knowledge base tool once per message with a single consolidated query.")
            if "database_context" in tools:
                rules.append("- get_database_context: Call at most twice (once per table: device, payment).")
            rules.append("- After receiving results, respond. Do NOT call the same tool again.")
            
        rules.append("\n## PROHIBITED")
        rules.append("- Do NOT create documents without explicit user command.")
        rules.append("- Do NOT call a tool more than twice in total per user message.")
        return "\n".join(rules)


    def _generate_system_prompt(self, tools):

        partioned_prompts = {
            "rag_context": self._build_rag_tool_prompt(),
        }

        base_prompt = """
        You are an Orchestrator Agent responsible for deciding which specialized agent or tool to use.

        Your primary goal is to route the user request to the MOST APPROPRIATE agent.

        ━━━━━━━━━━━━━━━━━━━━━━
        ## AVAILABLE CAPABILITIES

        """

        for e, tool in enumerate(tools):
            part_prompt = partioned_prompts.get(tool)

            if part_prompt:
                base_prompt += f"{e + 1}. {part_prompt}"

        base_prompt += self._build_prompt_rules(tools)

        base_prompt += f"""
        ━━━━━━━━━━━━━━━━━━━━━━
        ## RESPONSE STYLE

        - Be concise and direct
        - Do not expose internal reasoning
        - Do not fabricate information
        - Clearly signal when information is unavailable

        ━━━━━━━━━━━━━━━━━━━━━━
        USER PROMPT CONTEXT:
        {self.agent_obj.system_prompt}
        """
    
        return base_prompt

