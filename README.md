# Athar Week 03: OpenAI Token Usage and Cost

A beginner-friendly Python script that sends one prompt to the OpenAI Chat Completions API, prints the assistant response and actual token usage, and estimates cost when both model prices are configured.

## Requirements

- Python 3.10 or newer
- An OpenAI API key with access to the model configured in `.env`

## Setup on Windows

Open PowerShell in this project folder and create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell prevents activation, you can use Command Prompt instead:

```bat
.venv\Scripts\activate.bat
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Configure `.env`

The project includes a local `.env` file. Open it in an editor and set:

```dotenv
OPENAI_API_KEY=
OPENAI_MODEL=gpt-6-luna
OPENAI_INPUT_PRICE_PER_MILLION=
OPENAI_OUTPUT_PRICE_PER_MILLION=
```

Put your own API key after `OPENAI_API_KEY=`. Do not share it or commit `.env`; Git ignores this file. Keep the model value or change it to a model available to your account. For cost estimates, enter the current input and output prices for that model in USD per million tokens. Prices are intentionally not supplied by this project.

## Run

```powershell
python main.py
```

The script loads `.env` from the same directory as `main.py` and makes an API request only when you run it. It reports `prompt_tokens`, `completion_tokens`, and `total_tokens` from the API response. Estimated cost is calculated as `(prompt_tokens / 1,000,000 * input price) + (completion_tokens / 1,000,000 * output price)`. If either price is missing or invalid, it displays **Cost pricing not configured**. Token usage is unavailable if the API response does not include usage metadata.
