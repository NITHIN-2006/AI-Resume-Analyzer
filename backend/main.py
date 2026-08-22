from fastapi import FastAPI
from app.api.auth_routes import router as auth_router
from app.api.resume_routes import router as resume_router
from app.api.interview_routes import router as interview_router
from app.api.profile_routes import router as profile_router
from app.api.planner_routes import router as planner_router
from fastapi.middleware.cors import CORSMiddleware
from app.api.chatbot_routes import router as chatbot_router
from app.api.agent_routes import router as agent_router
app = FastAPI(title="AI Resume Analyzer & Mock Interview API")

app.include_router(agent_router)
app.include_router(auth_router)
app.include_router(resume_router)
app.include_router(interview_router)
app.include_router(profile_router)
app.include_router(planner_router)
app.include_router(chatbot_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok"}