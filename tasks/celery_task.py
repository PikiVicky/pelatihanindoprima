from tasks.celery_app import celery_app
from src.pelatihanindoprima.crews.content_crew.content_crew import ContentCrew
from src.pelatihanindoprima.crews.it_helpdesk.it_helpdesk import ItHelpdesk
from src.pelatihanindoprima.crews.file_analyzer.file_analyzer import FileAnalyzer
from src.pelatihanindoprima.crews.crew_anomali.crew_anomali import CrewAnomali
from src.pelatihanindoprima.crews.crew_forecast.crew_forecast import CrewForecast
from src.pelatihanindoprima.tools.tool_forecast import Tool_prophet
from src.pelatihanindoprima.crews.crew_deteksi_helmet.crew_deteksi_helmet import CrewDeteksiHelmet
import logging
import traceback
import os 
import json
import pandas as pd

logger = logging.getLogger(__name__)

@celery_app.task(bind=True, name="research")
def research(self, topic:str):
    self.update_state(state='RUNNING', meta={'current':f'start job for {topic}'})
    try:
        result = ContentCrew().crew().kickoff(inputs={"topic": topic})
        return str(result)
    except Exception as e:
        logger.error(f"Task failed with error: {e}\n{traceback.format_exc()}")
        raise

@celery_app.task(bind=True, name="helpdeskit")
def helpdeskit(self, tiket:str, dept:str):
    self.update_state(state='RUNNING', meta={'current':f'start job for {tiket}'f',and user dept {dept}'})
    try:
        result = ItHelpdesk().crew().kickoff(inputs={"tiket": tiket, "dept": dept})
        return str(result)
    except Exception as e:
        logger.error(f"Task failed with error: {e}\n{traceback.format_exc()}")
        raise

@celery_app.task(bind=True, name="file-txt-analyzer")
def file_txt_analyzer(self, file:str):
    self.update_state(state='RUNNING', meta={'current':f'start job for {file}'})
    try:
        # result = FileAnalyzer().crew().kickoff(inputs={"file": file})
        ext = os.path.splitext(file)[1].lower()
        if ext == ".txt":
            with open(file, "r", encoding="utf-8") as f:
                content = f.read()

        elif ext == ".json":
            with open(file, "r", encoding="utf-8") as f:
                data = json.load(f)
            content = json.dumps(data, indent=2)

        elif ext in [".xlsx", ".xls"]:
            df = pd.read_excel(file)
            content = df.to_string(index=False)

        else:
            raise ValueError(f"Unsupported file type: {ext}")

        result = FileAnalyzer().crew().kickoff(inputs={
            "file": file,
            "content": content  # tambahkan content
        })
        return result.json_dict
    except Exception as e:
        logger.error(f"Task failed with error: {e}\n{traceback.format_exc()}")
        raise
        
@celery_app.task(bind=True, name="deteksi-anomali-excel")
def deteksi_anomali_excel(self, file:str):
    self.update_state(state='RUNNING', meta={'current':f'start job for {file}'})
    try:
        result = CrewAnomali().crew().kickoff(inputs={"file": file})
        return result.json_dict
        # logger.info(f"result.raw: {result.raw}")
        # logger.info(f"result.json_dict: {result.json_dict}")
        # logger.info(f"result.pydantic: {result.pydantic}")

        # if result.json_dict:
        #     return result.json_dict
        
        # return {"raw": result.raw}
        # tool = Tool_anomali()
        # result = tool._run(file=file)

        # anomali = result["anomali"]
        # total_data = result["total_data"]

        # return {
        #     "anomali": anomali,
        #     "total_data": total_data,
        # }
    except Exception as e:
        logger.error(f"Task failed with error: {e}\n{traceback.format_exc()}")
        raise

@celery_app.task(bind=True, name="prediksi")
def prediksi(self, file: str):
    self.update_state(state='RUNNING', meta={'current': f'start job for {file}'})
    try:
        tool = Tool_prophet()
        result = tool._run(file=file)
        return result

    except Exception as e:
        logger.error(f"Task failed with error: {e}\n{traceback.format_exc()}")
        raise
        
@celery_app.task(bind=True, name="deteksi-helmet")
def deteksi_helmet(self, image: str):
    self.update_state(state='RUNNING', meta={'current': f'start job for {image}'})
    try:
        result = CrewDeteksiHelmet().crew().kickoff(inputs={"image": image})

        return str(result)
    except Exception as e:
        logger.error(f"Task failed with error: {e}\n{traceback.format_exc()}")
        raise
