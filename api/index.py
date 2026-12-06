import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from openai import APIError, OpenAI

app = FastAPI()
@app.get("/api")
@app.get("/api/")
def idea():
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    api_base_url = os.getenv("OPENROUTER_API_BASE_URL")
    missing_settings = [
        name
        for name, value in (
            ("OPENROUTER_API_KEY", api_key),
            ("OPENROUTER_API_BASE_URL", api_base_url),
        )
        if not value
    ]
    if missing_settings:
        raise HTTPException(
            status_code=503,
            detail=f"Missing required environment variables: {', '.join(missing_settings)}",
        )

    client = OpenAI(api_key=api_key, base_url=api_base_url)
    prompt = (
        "Reply with a new business idea for AI Agents, formatted with headings, sub-hedings and bullet points and keep it under 200 words."
    )
    try:
        stream = client.chat.completions.create(
            model="nvidia/nemotron-3.5-lightning:free",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=600,
            extra_body={"reasoning": {"effort": "none"}},
            stream=True,
        )
    except APIError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"OpenRouter request failed: {exc.message}",
        ) from exc

    def text_stream():
        for chunk in stream:
            if not chunk.choices:
                continue
            text = chunk.choices[0].delta.content
            if text:
                yield text

    return StreamingResponse(
        text_stream(),
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "X-Accel-Buffering": "no",
        },
    )