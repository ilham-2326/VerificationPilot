#connect to groq 
import os 
from pathlib import Path 

from dotenv import load_dotenv 
from groq import Groq 

#FIND THE PROJECT DIRECTORY 
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables
load_dotenv(BASE_DIR / ".env")

def get_client() -> Groq:

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing.")

    return Groq(
        api_key=api_key,
        timeout=20.0,
        max_retries=1
    )
def generate_text(
    system_prompt: str,
    user_prompt: str
) -> str:

    client = get_client()

    model = os.getenv("GROQ_MODEL")

    if not model:
        raise ValueError("GROQ_MODEL is missing.")

    response = client.chat.completions.create(
        model=model,

        messages=[ #contains the conversation sent to the model 
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],

        temperature=0.1, # encourages more consistent responses 
        max_tokens=1024# limit response length 
    )

    content = response.choices[0].message.content #acess the first generated response 

    if not content or not content.strip():
        raise ValueError("Empty LLM response.")

    return content.strip()# removes any unnesseary whitespaces 


if __name__ == "__main__":

    result = generate_text(
        system_prompt="You are a helpful assistant.",
        user_prompt="Explain OCR in one sentence."
    )

    print(result)
