import openai
import sys
try:
    from openai import AsyncOpenAI
    print("AsyncOpenAI imported successfully.")
    print(f"OpenAI Version: {openai.__version__}")
except ImportError:
    print("Error: AsyncOpenAI not found.")
    print(f"OpenAI Version: {openai.__version__}")
except Exception as e:
    print(f"Error: {e}")
