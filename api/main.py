from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException, Response, Request
import os
import uuid
from http import HTTPStatus
from pydantic import BaseModel
import tasks.celery_task as celeryTask
from  tasks.celery_app import celery_app
from celery.result import AsyncResult

class ResearchInput(BaseModel):
    topic: str

class TaskStatus(BaseModel):
    task_id: str
    status: str
    result: str | None
    error: str | None

class HeldpdeskInput(BaseModel):
    tiket: str
    dept: str

app = FastAPI()

@app.post("/tes")
async def tes():
    return {"message": "hello world"}
    
@app.post("/research")
async def research(researchInput: ResearchInput):
    task = celeryTask.research.delay(researchInput.topic)
    return {"task_id": task.id}

@app.get("/status/{task_id}", response_model=TaskStatus)
async def get_status(task_id:str):
    task_result = AsyncResult(task_id, app=celery_app)

    response = {
        "task_id": task_id,
        "status": task_result.state,
        "result": None,
        "error": None
    }

    if task_result.state == 'SUCCESS':
        response["result"] = task_result.result
    elif task_result.state == 'FAILURE':
        response["error"] = str(task_result.info)
    
    return response

# Trial Sendiri
@app.post("/helpdesk/submit")
async def submit(heldpdeskInput: HeldpdeskInput):
    task = celeryTask.helpdeskit.delay(heldpdeskInput.tiket, heldpdeskInput.dept)
    return {"task_id": task.id}

@app.get("/helpdesk/status/{task_id}", response_model=TaskStatus)
async def get_status(task_id:str):
    task_result = AsyncResult(task_id, app=celery_app)

    response = {
        "task_id": task_id,
        "status": task_result.state,
        "result": None,
        "error": None
    }

    if task_result.state == 'SUCCESS':
        response["result"] = task_result.result
    elif task_result.state == 'FAILURE':
        response["error"] = str(task_result.info)
    
    return response