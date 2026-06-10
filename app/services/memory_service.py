import redis
import json
from app.config import REDIS_HOST, REDIS_PORT

client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

MAX_HISTORY = 10


def get_chat_history(session_id: str) -> list[dict]:
    data = client.get(f"chat:{session_id}")
    if data:
        return json.loads(data)
    return []


def save_chat_history(session_id: str, history: list[dict]) -> None:
    if len(history) > MAX_HISTORY:
        history = history[-MAX_HISTORY:]
    client.setex(
        f"chat:{session_id}",
        3600,  # expires after 1 hour
        json.dumps(history)
    )


def add_message(session_id: str, role: str, content: str) -> None:
    history = get_chat_history(session_id)
    history.append({"role": role, "content": content})
    save_chat_history(session_id, history)


def clear_history(session_id: str) -> None:
    client.delete(f"chat:{session_id}")


if __name__ == "__main__":
    add_message("test123", "user", "What is PostgreSQL?")
    add_message("test123", "assistant", "PostgreSQL is an open source database.")
    
    history = get_chat_history("test123")
    for msg in history:
        print(msg["role"], ":", msg["content"])
    
    clear_history("test123")
    print("History cleared.")