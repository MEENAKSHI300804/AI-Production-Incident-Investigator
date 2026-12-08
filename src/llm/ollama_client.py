
from ollama import chat, ResponseError


MODEL_NAME = "qwen2.5:1.5b"


def generate_response(prompt):
    """
    Generate an AI response using a local Ollama model.

    Args:
        prompt (str): Input prompt for the LLM.

    Returns:
        str: Generated response from the model.
    """

    # Validate input
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    try:
        # Send prompt to the local Ollama model
        response = chat(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        # Extract generated text
        return response.message.content.strip()

    except ResponseError as error:
        raise RuntimeError(
            f"Ollama model error: {error}"
        ) from error

    except Exception as error:
        raise RuntimeError(
            f"Unable to connect to Ollama: {error}"
        ) from error
