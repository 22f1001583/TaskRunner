from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from app.agent import QuizAgent
import os
import uvicorn
import asyncio
from dotenv import load_dotenv # Import load_dotenv

load_dotenv() # Load environment variables from .env file

app = FastAPI()

class QuizRequest(BaseModel):
    email: str
    secret: str
    url: str

@app.get("/")
async def root():
    return {"message": "Quiz Solver Agent is running"}

@app.post("/solve")
@app.post("/run")
async def run_quiz(request: Request):
    """
    Main entry point for the quiz solver.
    """
    try:
        data = await request.json()
        email = data.get("email")
        secret = data.get("secret")
        url = data.get("url")

        if not all([email, secret, url]):
            raise HTTPException(status_code=400, detail="Missing email, secret, or url")

        # Verify secret from .env if provided
        expected_secret = os.getenv("QUIZ_SECRET")
        if expected_secret and secret != expected_secret:
            raise HTTPException(status_code=403, detail="Invalid secret")

        # Initialize the Agent
        agent = QuizAgent(email=email, secret=secret)
        
        # Run the agent loop
        result = await agent.run(start_url=url)
        
        return result

    except Exception as e:
        print(f"Error in /run: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
