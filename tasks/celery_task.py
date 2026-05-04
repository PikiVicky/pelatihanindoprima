from tasks.celery_app import celery_app
from src.pelatihanindoprima.crews.content_crew.content_crew import ContentCrew
from src.pelatihanindoprima.crews.it_helpdesk.it_helpdesk import ItHelpdesk
import logging
import traceback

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


