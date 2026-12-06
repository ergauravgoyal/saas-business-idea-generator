from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from openai import OpenAI
from dotenv import load_dotenv
import os

app = FastAPI()
@app.get("/api", response_class=PlainTextResponse)
@app.get("/api/", response_class=PlainTextResponse, include_in_schema=False)
def idea():
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    api_base_url = os.getenv("OPENROUTER_API_BASE_URL")

    client = OpenAI(api_key=api_key, base_url=api_base_url)
    prompt = (
        "Create a concise, complete business idea for an AI concierge. Cover the target "
        "users, problem, key features, revenue model, and a simple MVP. Use plain-text "
        "labels instead of Markdown headings and keep it under 200 words."
    )
    response = client.chat.completions.create(
        model="nvidia/nemotron-3.5-lightning:free",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=600,
        extra_body={"reasoning": {"effort": "none"}},
    )
    idea_text = response.choices[0].message.content
    if not idea_text:
        raise HTTPException(
            status_code=502,
            detail="OpenRouter returned an empty response. Please try again.",
        )
    return idea_text