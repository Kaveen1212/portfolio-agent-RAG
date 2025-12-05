from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from pydantic import BaseModel
from typing import Literal
import os 
from dotenv import load_dotenv

load_dotenv()


def get_llm (temperature: float = 0.7):
    return ChatOpenAI(
        model = "gpt-4o",
        temperature=temperature,
        openai_api_key = os.getenv("OPENAI_API_KEY")
    )

def get_embedding ():
    return OpenAIEmbeddings(
        model = "text-embedding-3-small",
        openai_api_key = os.getenv("OPENAI_API_KEY")
    )