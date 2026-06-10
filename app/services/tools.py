from langchain.tools import tool
from app.services.vector_store import search_embeddings
from app.services.embedder import get_embedding
from app.services.booking_service import book_interview


@tool
def search_knowledge_base(query: str) -> str:
    """Search the knowledge base to answer questions about uploaded documents."""
    try:
        query_vector = get_embedding(query)
        results = search_embeddings(query_vector, top_k=3)

        if not results:
            return "No relevant information found in the knowledge base."

        response = ""
        for i, result in enumerate(results):
            response += f"Result {i+1} (score: {result.score:.2f}):\n"
            response += f"{result.payload.get('text', '')}\n\n"

        return response.strip()

    except Exception as e:
        return f"Search failed: {str(e)}"


@tool
def book_interview_tool(full_name: str, email: str, date: str, time: str) -> str:
    """Book an interview for a candidate. Requires full name, email, date and time."""
    try:
        result = book_interview(
            full_name=full_name,
            email=email,
            date=date,
            time=time
        )
        return result["message"] + f". Email sent: {result['email_sent']}"

    except Exception as e:
        return f"Booking failed: {str(e)}"


tools = [search_knowledge_base, book_interview_tool]