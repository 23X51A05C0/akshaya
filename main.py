from fastapi import FastAPI
from pydantic import BaseModel
from groq import Groq
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI()


# Request model
class FashionRequest(BaseModel):
    prompt: str

@app.get("/")
def home():
    return {"message": "StyleSense Backend is Running with Groq 🚀"}

@app.post("/generate-style")
def generate_style(request: FashionRequest):
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a professional AI fashion stylist."},
                {"role": "user", "content": request.prompt}
            ]
        )

        return {
            "response": response.choices[0].message.content
        }

    except Exception as e:
        return {"error": str(e)}
