import math
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import (
    APIConnectionError,
    APIError,
    AuthenticationError,
    BadRequestError,
    NotFoundError,
    OpenAI,
    RateLimitError,
)


def get_price(environment_variable: str) -> float | None:
    value = os.getenv(environment_variable, "")
    try:
        price = float(value)
    except (TypeError, ValueError):
        return None

    if not math.isfinite(price) or price < 0:
        return None

    return price


def estimate_cost(
    prompt_tokens: int,
    completion_tokens: int,
    input_price: float,
    output_price: float,
) -> float:
    input_cost = prompt_tokens / 1_000_000 * input_price
    output_cost = completion_tokens / 1_000_000 * output_price
    return input_cost + output_cost


def main() -> None:
    env_path = Path(__file__).resolve().parent / ".env"
    load_dotenv(dotenv_path=env_path)

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        print("Error: Set OPENAI_API_KEY in your .env file.", file=sys.stderr)
        return

    input_price = get_price("OPENAI_INPUT_PRICE_PER_MILLION")
    output_price = get_price("OPENAI_OUTPUT_PRICE_PER_MILLION")
    model = os.getenv("OPENAI_MODEL", "gpt-6-luna").strip() or "gpt-6-luna"

    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {
                    "role": "user",
                    "content": "Explain what a Python virtual environment is in one sentence.",
                },
            ],
        )
    except AuthenticationError:
        print(
            "OpenAI authentication failed. Check OPENAI_API_KEY in your .env file.",
            file=sys.stderr,
        )
        return
    except NotFoundError:
        print(
            f"Model '{model}' was not found or is unavailable to this account. "
            "Check OPENAI_MODEL and model access.",
            file=sys.stderr,
        )
        return
    except BadRequestError:
        print(
            "OpenAI rejected the request. Check that OPENAI_MODEL supports "
            "Chat Completions and that the request is valid.",
            file=sys.stderr,
        )
        return
    except RateLimitError:
        print("OpenAI rate limit or quota reached. Try again later.", file=sys.stderr)
        return
    except APIConnectionError:
        print(
            "Could not connect to the OpenAI API. Check your network and try again.",
            file=sys.stderr,
        )
        return
    except APIError as error:
        print(
            f"OpenAI API request failed ({type(error).__name__}).",
            file=sys.stderr,
        )
        return

    print("Response:")
    if response.choices:
        answer = response.choices[0].message.content
        print(answer if answer else "(No text response.)")
    else:
        print("(No response choices were returned.)")

    usage = response.usage
    if usage is None:
        print("\nToken usage metadata was not included in the API response.")
        return

    prompt_tokens = usage.prompt_tokens
    completion_tokens = usage.completion_tokens
    total_tokens = usage.total_tokens

    print(f"\nPrompt tokens: {prompt_tokens}")
    print(f"Completion tokens: {completion_tokens}")
    print(f"Total tokens: {total_tokens}")
    if input_price is None or output_price is None:
        print("Cost: Cost pricing not configured")
    else:
        estimated_cost = estimate_cost(
            prompt_tokens, completion_tokens, input_price, output_price
        )
        print(f"Estimated cost: ${estimated_cost:.8f} USD")


if __name__ == "__main__":
    main()
