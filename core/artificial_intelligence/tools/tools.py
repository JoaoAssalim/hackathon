import logging

from pydantic_ai.tools import Tool

from core.artificial_intelligence.services.rag_service import RAG
from core.databases.services.relational_database_service import RelationalDatabaseHandler

logger = logging.getLogger(__name__)

class AgentTools:
    def __init__(self):
        pass

    # ================================
    # RAG Tools
    # ================================
    
    def get_rag_context_tool(self, index_name: str) -> list:
        @Tool
        def get_rag_context(query: str, top_k: int) -> list:
            """
            Search the internal knowledge base for documents relevant to the user's question.
            CALL ONCE: Use this tool at most ONE time per user message. Formulate a single query that captures the full question. Do NOT call again with different queries.
            USE FOR: Internal docs, policies, technical documentation, company-specific info.
            DO NOT USE FOR: Real-time news, external events, greetings, or when the user asks about their devices/payments (use get_database_context instead).
            
            PARAMETERS:
            - query: One consolidated search query (e.g. "company vacation policy" not "vacation" then "policy")
            - top_k: Number of documents to retrieve (typically 5). Use 5 unless you need more.
            If the result is empty [], treat it as "no relevant documents" and do NOT retry.
            """
            logger.info(
                "Using RAG retrieval tool | index=%s | top_k=%s",
                index_name,
                top_k
            )
            try:
                rag = RAG()
                documents = rag.retrieve_documents_by_similarity(index_name=index_name, query=query, top_k=top_k)
                
                return documents
                
            except Exception as e:
                logger.error(f"Error to use RAG tool: {e}")
                return []
        
        return get_rag_context

    
    # ================================
    # DB Tools
    # ================================
    
    def get_database_tool(self) -> list:
        @Tool
        def get_database_context(user_id: str, table: str) -> list:
            """
            Query PostgreSQL for user data (devices or payments).

            CALL ONCE PER TABLE: Call get_database_context once for "device" and/or once for "payment". Do NOT call more than twice total per user message.

            USE FOR: Questions about user's devices, payments, or billing.
            DO NOT USE FOR: General knowledge, policies, or internal docs (use get_rag_context instead).

            TABLES:
            - device: user devices (id, name, unique_id, phone, contact, etc.)
            - payment: payments, billing, subscription (id, amount, kind, status, etc.)

            PARAMETERS:
            - user_id: Must be provided (from session/context). If unknown, ask the user.
            - table: "device" or "payment"

            Return the data clearly to the user. Do NOT call this tool again for the same table.
            """
            logger.info(
                "Using Database tool | user_id=%s | table=%s",
                user_id,
                table,
            )
            try:
                database_handler = RelationalDatabaseHandler()
                return database_handler.get_database_information(table, user_id)
                
            except Exception as e:
                logger.error(f"Error using database tool: {e}")
                return []
        
        return get_database_context