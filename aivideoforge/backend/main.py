import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from celery.result import AsyncResult

# Import the worker module
# Note: In a real environment, you'd ensure worker is in the path or same package
try:
    from worker import generate_video_task
except ImportError:
    pass

app = FastAPI(title="AiVideoForge API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class VideoRequest(BaseModel):
    prompt: str
    tone: str
    theme: str
    animation: str

class JobResponse(BaseModel):
    job_id: str
    status: str

@app.post("/api/generate", response_model=JobResponse)
async def start_video_generation(req: VideoRequest):
    if not req.prompt:
        raise HTTPException(status_code=400, detail="Prompt is required")
        
    try:
        task = generate_video_task.delay(req.prompt, req.tone, req.theme, req.animation)
        return JobResponse(job_id=task.id, status="processing")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/job/{job_id}")
async def get_job_status(job_id: str):
    task_result = AsyncResult(job_id)
    if task_result.state == 'PENDING':
        return {"status": "pending"}
    elif task_result.state == 'SUCCESS':
        return {"status": "completed", "result": task_result.result}
    elif task_result.state == 'FAILURE':
        return {"status": "failed", "error": str(task_result.info)}
    else:
        # Custom states like SCRIPT_GENERATION, ASSET_GENERATION, VIDEO_ASSEMBLY, UPLOADING
        return {"status": task_result.state, "info": task_result.info}

@app.get("/health")
async def health_check():
    return {"status": "ok"}
