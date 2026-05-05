from typing import Type, Any
from pydantic import BaseModel, Field, model_validator
from crewai.tools import BaseTool
import pandas as pd
from prophet import Prophet
import json

class Tool_prophet_input(BaseModel):
    file: Any = Field(..., description="path file excel untuk prediksi")

    @model_validator(mode='before')
    @classmethod
    def extract_file_path(cls, values):
        file = values.get("file", "")
        if isinstance(file, dict):
            for val in file.values():
                if isinstance(val, str) and ("/" in val or ".xlsx" in val or ".xls" in val):
                    values["file"] = val
                    return values
            for val in file.values():
                if isinstance(val, str):
                    values["file"] = val
                    return values
        return values

class Tool_prophet(BaseTool):
    name: str = "Tool prediksi"
    description: str = "untuk prediksi data time series menggunakan library prophet, input adalah path file excel"
    args_schema: Type[BaseModel] = Tool_prophet_input

    def _run(self, file: Any) -> dict:
        if isinstance(file, dict):
            for val in file.values():
                if isinstance(val, str) and (".xlsx" in val or ".xls" in val):
                    file = val
                    break

        try:
            # Baca file
            df = pd.read_excel(file, sheet_name=0)
            df = df.iloc[:, 1:]
            df.columns = ["ds", "y"]

            df["y"] = pd.to_numeric(df["y"], errors="coerce")
            df = df.dropna()

            # ✅ Resample ke harian (rata-rata per hari)
            df = df.set_index("ds").resample("D").mean().reset_index()

            # Training Prophet
            m = Prophet(
                yearly_seasonality=True,
                weekly_seasonality=True,
                daily_seasonality=False,  # ✅ Matikan daily karena sudah per hari
            )
            m.fit(df)

            # ✅ Prediksi 365 hari ke depan
            future = m.make_future_dataframe(periods=365, freq="D")
            forecast = m.predict(future)

            result_df = forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]].tail(365)
            last = result_df.iloc[-1]
            first = result_df.iloc[0]

            return {
                "status": "success",
                "total_prediksi": len(result_df),
                "prediksi_awal": {
                    "tanggal": str(first["ds"].date()),
                    "yhat": round(float(first["yhat"]), 2),
                    "yhat_lower": round(float(first["yhat_lower"]), 2),
                    "yhat_upper": round(float(first["yhat_upper"]), 2),
                },
                "prediksi_akhir": {
                    "tanggal": str(last["ds"].date()),
                    "yhat": round(float(last["yhat"]), 2),
                    "yhat_lower": round(float(last["yhat_lower"]), 2),
                    "yhat_upper": round(float(last["yhat_upper"]), 2),
                },
                "trend": "naik" if last["yhat"] > first["yhat"] else "turun"
            }

        except Exception as e:
            return {"status": "error", "message": str(e)}