from langfuse import Langfuse
import os
from dotenv import load_dotenv

load_dotenv()

langfuse = Langfuse(
    public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
    secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
    host=os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com"),
)


def get_langfuse_client():
    return langfuse


def score_response(trace_id: str, name: str, value: float, comment: str = ""):
    langfuse.score(
        trace_id=trace_id,
        name=name,
        value=value,
        comment=comment,
    )


def flush():
    langfuse.flush()
