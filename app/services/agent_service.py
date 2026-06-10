import warnings
warnings.filterwarnings("ignore")

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.prebuilt import create_react_agent
from app.config import GROQ_API_KEY
from app.services.tools import tools
from app.services.memory_service import get_chat_history, add_message


llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=GROQ_API_KEY,
    temperature=0.3
)

system_prompt = """You are a helpful assistant with access to a knowledge base and interview booking system.

For questions about documents or topics, search the knowledge base first.
For follow-up questions, summarization requests, or questions about what was previously said, use the conversation history provided to you,do NOT search the knowledge base again.

You have two tools:
1. search_knowledge_base — use this to answer questions from uploaded documents
2. book_interview_tool — use this to book interviews

For booking interviews, collect all four details before calling the tool:
- Full name
- Email address
- Date (YYYY-MM-DD format)
- Time (e.g. 10:00 AM)

If any detail is missing, ask for it before booking.
"""

agent = create_react_agent(llm, tools, prompt=system_prompt)


def chat(session_id: str, message: str) -> str:
    history = get_chat_history(session_id)
    history = history[-4:]
    history_text = ""
    if history:
        history_text = "\n\nPrevious conversation:\n"
        for msg in history:
            role = "User" if msg["role"] == "user" else "Assistant"
            history_text += f"{role}: {msg['content']}\n"


    if history_text:
        full_message = f"{history_text}\nCurrent question: {message}"
    else:
        full_message = message

    messages = [HumanMessage(content=full_message)]

    response = agent.invoke({"messages": messages})

    output = response["messages"][-1].content

    add_message(session_id, "user", message)
    add_message(session_id, "assistant", output)

    return output


if __name__ == "__main__":
    session = "test_session_001"

    print("=== Test 1: Knowledge base search ===")
    response = chat(session, "What is PostgreSQL?")
    print("Agent:", response)
    print()

    print("=== Test 2: Memory test ===")
    response = chat(session, "Can you summarize what you just told me?")
    print("Agent:", response)