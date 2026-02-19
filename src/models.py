from strands.models.openai import OpenAIModel
from dotenv import load_dotenv
import os

load_dotenv()
KEY = os.getenv("OPENAI_API_KEY")

model = OpenAIModel(
    client_args={
        "api_key": KEY,
    },
    model_id="gpt-4o-mini",
    params={
        "max_completion_tokens": 1000,
        "temperature": 0,
    }
)