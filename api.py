from fastapi import FastAPI
import sqlite3
import pandas as pd
from google import genai
from google.genai import types
from dotenv import load_dotenv
import os

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

app = FastAPI()

@app.get("/prices")
def get_prices(start: str = "2024-01-01", end: str = "2024-12-31"):
    conn = sqlite3.connect("energy.db")
    query = f"SELECT * FROM prices WHERE Date >= '{start}' AND Date <= '{end}'"
    df = pd.read_sql(query, conn)
    conn.close()
    return df.to_dict(orient="records")


# LLM分析接口，输入日期，输出分析结果
@app.get("/analysis")
def get_analysis(date: str = "2024-01-26"):
    conn = sqlite3.connect("energy.db")
    df = pd.read_sql("SELECT * FROM prices", conn)
    conn.close()

    row = df[df["Date"].str.startswith(date)]
    if row.empty:
        return {"error": "日期不存在"}

    close = round(float(row["Close"].values[0]), 2)
    volume = int(row["Volume"].values[0])

    prompt = f"欧洲能源公司Engie在{date}的收盘价为{close}欧元，成交量为{volume}。请用两句话分析这个交易日的市场表现。"

    response = client.models.generate_content(
        model="gemini-3-flash-preview", contents=prompt
    )

    return {
        "date": date,
        "close": close,
        "volume": volume,
        "analysis": response.text
    }
