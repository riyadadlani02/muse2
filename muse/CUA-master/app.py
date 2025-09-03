from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request
from pydantic import BaseModel
from typing import Optional
import json
import os
from run_agent import ChatAgent, ModelFactory, ModelPlatformType, ModelType, clean_text_for_speech, response_format
from owl.utils.tools.teacher_tool import TeacherToolkit
from owl.utils.tools.travel_tool import TravelToolkit
from owl.utils.tools.email_tool import EmailToolkit
from owl.utils.tools.language_tool import LanguageToolkit
from owl.utils.tools.rsvp_tool import RSVPToolkit

app = FastAPI(
    title="CUA Agent API",
    description="API for interacting with the CUA agent",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Mount static files and templates

# Initialize the agent
agent = ChatAgent(
    model=ModelFactory.create(
        model_platform=ModelPlatformType.OPENAI,
        model_type=ModelType.GPT_4O_MINI,
        model_config_dict={"temperature": 0.5},
    ),
    tools=[
        *TeacherToolkit().get_tools(),
        *EmailToolkit().get_tools(),
        *LanguageToolkit().get_tools(),
        *RSVPToolkit().get_tools(),
        *TravelToolkit().get_tools(),
    ],
)

class MessageRequest(BaseModel):
    message: str

class MessageResponse(BaseModel):
    text_response: str
    audio_url: Optional[str] = None
    language: str


@app.get("/")
async def root(request: Request):
    return {"request": request}

@app.post("/chat", response_model=MessageResponse)
async def chat(request: MessageRequest):
    try:
        # Process the message through the agent
        response = agent.step(
            input_message=request.message,
            response_format=response_format,
        )
        
        # Parse the response
        response_data = json.loads(response.msgs[0].content)
        response_text = response_data["response"]
        response_language = response_data["language"]
        
        # Clean the text
        clean_response = clean_text_for_speech(response_text)
        
        # Prepare response
        result = {
            "text_response": clean_response,
            "language": response_language,
            "audio_url": None
        }
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/audio/{filename}")
async def get_audio(filename: str):
    if not os.path.exists(filename):
        raise HTTPException(status_code=404, detail="Audio file not found")
    return FileResponse(filename, media_type="audio/mpeg")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 