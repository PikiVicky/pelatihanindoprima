from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException, Response, Request
import os
import uuid
from http import HTTPStatus
from pydantic import BaseModel
import tasks.celery_task as celeryTask
from  tasks.celery_app import celery_app
from celery.result import AsyncResult
from typing import Any

TEXT_FOLDER = "files_text"
EXCEL_FOLDER = "files_excel"
IMAGE_FOLDER = "files_image"

os.makedirs(TEXT_FOLDER, exist_ok=True)
os.makedirs(EXCEL_FOLDER, exist_ok=True)
os.makedirs(IMAGE_FOLDER, exist_ok=True)

ALLOWED_TYPES = {
    "text/plain": ".txt",
    "application/json": ".json",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
    "application/vnd.ms-excel": ".xls",
}

class ResearchInput(BaseModel):
    topic: str

class TaskStatus(BaseModel):
    task_id: str
    status: str
    # result: dict | str | None = None
    result: Any = None
    error: str | None = None

class HeldpdeskInput(BaseModel):
    tiket: str
    dept: str

app = FastAPI()

# Day 1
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

# Day 2
@app.post("/txt-analyzer")
async def txt_analyzer(file: UploadFile = File(...)):
    # if file.content_type != "text/plain":
    #     raise HTTPException(status_code=400, detail="File must be TXT")
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed types: txt, json, xlsx, xls"
        )
    
    file_extension = os.path.splitext(file.filename)[1] or ".txt"
    unique_name = f"{uuid.uuid4().hex}{file_extension}"
    file_loc = os.path.join(TEXT_FOLDER, unique_name)

    content = await file.read()
    with open(file_loc, "wb") as f:
        f.write(content)

    task = celeryTask.file_txt_analyzer.delay(file_loc)

    return {"file_loc": file_loc, "task_id": task.id}

@app.post("/deteksi-anomali")
async def deteksi_anomali(file: UploadFile = File(...)):
    # if file.content_type != "text/plain":
    #     raise HTTPException(status_code=400, detail="File must be TXT")
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed types: txt, json, xlsx, xls"
        )
    
    file_extension = os.path.splitext(file.filename)[1] or ".xlsx"
    unique_name = f"{uuid.uuid4().hex}{file_extension}"
    file_loc = os.path.join(EXCEL_FOLDER, unique_name)

    content = await file.read()
    with open(file_loc, "wb") as f:
        f.write(content)

    task = celeryTask.deteksi_anomali_excel.delay(file_loc)

    return {"file_loc": file_loc, "task_id": task.id}

@app.post("/prediksi")
async def prediksi(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="File type not allowed. Allowed types: xlsx, xls"
        )

    file_extension = os.path.splitext(file.filename)[1] or ".xlsx"
    unique_name = f"{uuid.uuid4().hex}{file_extension}"
    file_loc = os.path.join(EXCEL_FOLDER, unique_name)

    content = await file.read()
    with open(file_loc, "wb") as f:
        f.write(content)

    task = celeryTask.prediksi.delay(file_loc)
    return {"file_loc": file_loc, "task_id": task.id}
    
@app.post("/deteksi-helmet")
async def deteksi_helmet(image: UploadFile = File(...)):
    if image.content_type != "image/jpeg":
        raise HTTPException(status_code=400, detail="File must be JPG")
    
    file_extension = os.path.splitext(image.filename)[1] or ".jpg"
    unique_name = f"{uuid.uuid4().hex}{file_extension}"
    file_loc = os.path.join(IMAGE_FOLDER, unique_name)

    content = await image.read()
    with open(file_loc, "wb") as f:
        f.write(content)

    task = celeryTask.deteksi_helmet.delay(file_loc)

    return {"file_loc": file_loc, "task_id": task.id}
