from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException, Response, Request
import os
import uuid
from http import HTTPStatus
from pydantic import BaseModel
import tasks.celery_task as celeryTask
from  tasks.celery_app import celery_app
from celery.result import AsyncResult
from typing import Any
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
from contextlib import asynccontextmanager
from http import HTTPStatus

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

TOKEN = "8729049034:AAF_ENSQpOSsN931IHsT7Ym9aLGvBi3UAeA"
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "https://pittsburgh-creator-brought-coordinates.trycloudflare.com/webhook")

ptb = (
    Application.builder()
    .updater(None)
    .token(TOKEN)
    .read_timeout(7)
    .get_updates_read_timeout(42)
    .build()
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    lifecycle manager fot PTB
    """
    await ptb.bot.set_webhook(WEBHOOK_URL)
    async with ptb:
        await ptb.start()
        yield
    await ptb.stop()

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

app = FastAPI(lifespan = lifespan)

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

@app.post("/webhook")
async def telegram_webhook(request: Request):
    """
    Broker
    """
    req_json = await request.json()
    update = Update.de_json(req_json, ptb.bot)

    await ptb.process_update(update)

    return Response(status_code = HTTPStatus.OK)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    HANDLER for the command /start
    """
    await update.message.reply_text("Starting...., Your Bot is Alive!")

async def image_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo_size = update.message.photo[-1]
    file_id = photo_size.file_id
    file_unique_id = photo_size.file_unique_id
    width = photo_size.width
    height = photo_size.height
    file_size = photo_size.file_size

    reply_text = (
        f"  <b>Received Image Metadata</b>\n"
        f"• Dimensions: {width}x{height}px\n"
        f"• File Size: {round(file_size / 1024, 2)} KB\n"
        f"• <code>file_id</code>: <code>{file_id}</code>\n"
        f"• <code>file_unique_id</code>: <code>{file_unique_id}</code>"
    )

    await update.message.reply_text(reply_text, parse_mode="HTML")

async def bot_research(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "pesan salah, gunakan perintah:\n /research ['topic']", parse_mode="MarkdownV2"
        )
        return
    input_data = ResearchInput(topic=context.args[0])
    task = celeryTask.research.delay(input_data.topic)
    await update.message.chat.send_action(action="typing")
    await update.message.reply_text(f"task_id: /{task.id}")

def split_long_message(text: str, max_len: int = 4096):
    """Split text into chunks without cutting words."""
    parts = []
    while len(text) > max_len:
        split_at = text.rfind(' ', 0, max_len)
        if split_at == -1:
            split_at = max_len
        parts.append(text[:split_at])
        text = text[split_at:].lstrip()
    parts.append(text)
    return parts

async def bot_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("command salah oii harusnya /cek [taskid]", parse_mode="MarkdownV2")
        return
    task_result = AsyncResult(context.args[0], app=celery_app)
    response = {
        "task_id": context.args[0],
        "status": task_result.state,
        "result": None,
        "error": None
    }
    if task_result.state == 'SUCCESS':
        response["result"] = task_result.result
    elif task_result.state == 'FAILURE':
        response["error"] = str(task_result.info)

    await update.message.chat.send_action(action="typing")

    # balas dengan cara cicil pesan
    for cicil in split_long_message(response["result"]):

        await update.message.reply_text(f"{cicil}")

ptb.add_handler(CommandHandler("start", start_command))
ptb.add_handler(MessageHandler(filters.PHOTO, image_handler))
ptb.add_handler(CommandHandler("research", bot_research))
ptb.add_handler(CommandHandler("cek", bot_status))