from typing import Type
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
from ultralytics import YOLO


class Tool_helmet_detection_input(BaseModel):
    """Input schema for MyCustomTool."""

    image: str = Field(..., description="location file")


class Tool_helmet_detection(BaseTool):
    name: str = "Tool helmet detection"
    description: str = "tool untuk mendeteksi yang tidak menggunakan helm"
    args_schema: Type[BaseModel] = Tool_helmet_detection_input

    modelYolo: YOLO = YOLO("/home/vicky/Documents/project/pelatihanindoprima/src/pelatihanindoprima/tools/model_yolo.pt")

    def _run(self, image: str) -> str:
        result = self.modelYolo(image)
        detected_objects = result[0].boxes.cls.tolist()
        class_name = result[0].names
        head = 0
        helmet = 0
        person = 0

        for hasil in detected_objects:
            nama_class = class_name[int(hasil)]
            if(nama_class == "head"):
                head = head + 1
            elif(nama_class == "helmet"):
                helmet = helmet + 1
            else:
                person = person + 1

        result_dict = {
            # "result": f"head: {head}, helmet: {helmet}, person: {person}",
            "head": head,
            "helmet": helmet,
            "person": person
        }
        return str(result_dict)
