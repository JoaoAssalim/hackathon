
import os
import logging

from datetime import datetime
from dotenv import load_dotenv

from pydantic_ai import Agent
from pydantic_ai.tools import Tool
from pydantic_ai.models.groq import GroqModel
from pydantic_ai.providers.groq import GroqProvider
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.ollama import OllamaProvider
from pydantic_ai.providers.openai import OpenAIProvider

from core.artificial_intelligence.models import Agent as AgentModel
from core.databases.services.non_relational_database_service import NonRelationalDatabaseHandler

logger = logging.getLogger(__name__)

load_dotenv()

MONGO_HISTORY_COLLECTION = os.getenv("MONGODB_HISTORY_COLLECTION")

class BaseAgent:
    def __init__(self):
        self.ollama_model_name = os.getenv("OLLAMA_MODEL")
        self.ollama_base_url = os.getenv("OLLAMA_BASE_URL")
        self.openai_model_name = os.getenv("OPENAI_MODEL")
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.groq_model_name = os.getenv("GROQ_MODEL")
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        self.agent = None
        self.database_handler = NonRelationalDatabaseHandler(MONGO_HISTORY_COLLECTION)
    
    def get_ollama_model(self):
        logger.info(f"Getting ollama model: {self.ollama_model_name}")
        return OpenAIChatModel(
            model_name=self.ollama_model_name,
            provider=OllamaProvider(base_url=self.ollama_base_url),
        )

    def get_groq_model(self):
        logger.info(f"Getting grqo model: {self.openai_model_name}")
        return GroqModel(
            model_name=self.groq_model_name,
            provider=GroqProvider(api_key=self.groq_api_key)
        )
    
    def get_openai_model(self):
        logger.info(f"Getting openai model: {self.openai_model_name}")
        return OpenAIChatModel(
            model_name=self.openai_model_name,
            provider=OpenAIProvider(api_key=self.openai_api_key),
        )
    
    def _build_base_prompt(self, base_prompt):
        now = datetime.now().strftime("%A, %B %d, %Y") 
        return f"""
        ### TEMPORAL CONTEXT
        - Current Date: {now}
        - Use this date to determine if information is outdated or if a web search is needed for 'recent' events.

        ### AGENT INSTRUCTIONS
        {base_prompt}
        """
    
    def build_agent(self, agent_obj: AgentModel, tools: list[Tool], system_prompt: str):
        logger.info(f"Building agent with tools: {tools} - Agent: {agent_obj.name}")

        if agent_obj.provider == "OPENAI":
            model = self.get_openai_model()
        elif agent_obj.provider == "GROQ":
            model = self.get_groq_model()
        else:
            model = self.get_ollama_model()

        self.agent = Agent(
            model, 
            tools=tools,
            system_prompt=self._build_base_prompt(system_prompt)
        )
        return self.agent
    
    def execute(self, user_input: str, user_id: int):
        try:
            logger.info(f"Executing agent: {self.agent}")
            agent_history = self.database_handler.load_history_json(user_id, self.agent_obj.id)
            response = self.agent.run_sync(user_input, message_history=agent_history)
            agent_response = response.output

            self.database_handler.insert_history(user_input, agent_response, user_id, self.agent_obj.id)

            return agent_response
        except Exception as e:
            logger.error(f"Error to execute agent: {e}")
            raise e


class AuxiliarBaseAgent(BaseAgent):
    def execute(self, user_input: str):
        try:
            logger.info(f"Executing auxiliar agent: {self.agent}")
            response = self.agent.run_sync(user_input)
            return response.output
        except Exception as e:
            logger.error(f"Error to execute auxiliar agent: {e}")
            raise e