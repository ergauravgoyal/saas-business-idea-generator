from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse, PlainTextResponse
from openai import OpenAI
from dotenv import load_dotenv
import os

app = FastAPI()
@app.get("/api/")
def idea():
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    api_base_url = os.getenv("OPENROUTER_API_BASE_URL")

    client = OpenAI(api_key=api_key, base_url=api_base_url)
    prompt = (
        "Come up with a new business idea for AI Agents and keep it under 200 words."
    )
    stream = client.chat.completions.create(
        model="nvidia/nemotron-3.5-lightning:free",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=600,
        extra_body={"reasoning": {"effort": "none"}},
        stream=True
    )

    def event_stream():
        for chunk in stream:
            text = chunk.choices[0].delta.content
            if text:
                lines = text.split("\n")
                for line in lines:
                    yield f"data: {line}\n"
                yield "\n"    
        yield "event: done\ndata: [DONE]\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")