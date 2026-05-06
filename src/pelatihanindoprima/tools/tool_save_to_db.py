from typing import Type
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
import mysql.connector


class Tool_save_to_db_input(BaseModel):
    """Input schema for MyCustomTool."""

    head: int = Field(..., description="data jumlah deteksi head")
    helmet: int = Field(..., description="data jumlah deteksi helmet")
    person: int = Field(..., description="data jumlah deteksi person")


class Tool_save_to_db(BaseTool):
    name: str = "tool save to db"
    description: str = "Tools untuk save ke db."
    args_schema: Type[BaseModel] = Tool_save_to_db_input

    def _run(self, head: int, person: int, helmet: int) -> str:
        try:
            connec = mysql.connector.connect(
                host = "127.0.0.1",
                user = "wsl",
                password = "123456",
                database = "pelatihanindoprima",
            )
            cursor = connec.cursor()
            detil = f"{head} heads, {helmet} helmets, and {person} persons"
            query = "INSERT INTO pelatihanindoprima.helmet_report(report_result, report_detected) VALUES(%s, %s)"
            cursor.execute(query, (detil, head))
            connec.commit()

            cursor.close()
            connec.close()
            return ("stored to db")
            # if(head > 0):
            #     detil = f"{head} heads, {helmet} helmets, and {person} persons"
            #     query = "INSERT INTO pelatihanindoprima.helmet_report(report_result, report_detected) VALUES(%s, %s)"
            #     cursor.execute(query, (detil, head))
            #     connec.commit()

            #     cursor.close()
            #     connec.close()
            #     return ("stored to db")
            # else :
            #     return ("report that everybody is safe")
            return str("total of head is {head}")
        except Exception as e:
            raise(Exception(e))
