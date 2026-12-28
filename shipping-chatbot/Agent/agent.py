from dotenv import load_dotenv
load_dotenv()

from pydantic_ai import Agent
from pydantic_ai.models.groq import GroqModel

model = GroqModel("openai/gpt-oss-120b")

shipping_agent = Agent(
    model,
    instructions="You are a helpful assistant for a shipping company.",
)


