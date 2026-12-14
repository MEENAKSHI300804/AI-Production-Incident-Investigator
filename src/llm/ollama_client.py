
import os

from ollama import Client, ResponseError


MODEL_NAME = "qwen2.5:1.5b"

OLLAMA_HOST = os.getenv(
    "OLLAMA_HOST",
    "http://localhost:11434"
)

client = Client(host=OLLAMA_HOST)


def generate_response(prompt):
    """
    Generate an AI response using an Ollama model.

    The Ollama host can be configured through
    the OLLAMA_HOST environment variable.
    """

    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    try:
        response = client.chat(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.message.content.strip()

    except ResponseError as error:
        raise RuntimeError(
            f"Ollama model error: {error}"
        ) from error

    except Exception as error:
        raise RuntimeError(
            f"Unable to connect to Ollama: {error}"
        ) from error
