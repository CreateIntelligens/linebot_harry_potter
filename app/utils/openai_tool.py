import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))
from dotenv import load_dotenv
from openai import OpenAI
from logger import get_logger

logger = get_logger()

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    logger.error("OPENAI_API_KEY not found in environment variables")
    raise ValueError("OPENAI_API_KEY not found in environment variables")

client = OpenAI(api_key=api_key)

def get_embeddings(text: str, model="text-embedding-3-small"):
    """
    Get embeddings for a given text using OpenAI API.
    """
    if not text or not isinstance(text, str):
        logger.warning("get_embeddings received invalid input.")
        return None
        
    text = text.replace("\n", " ")
    try:
        response = client.embeddings.create(input=[text], model=model)
        return response.data[0].embedding
    except Exception as e:
        logger.error(f"Error getting embeddings from OpenAI: {e}")
        return None
