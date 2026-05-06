import yfinance as yf
import pandas as pd
import sqlite3


# 拉取荷兰/欧洲能源相关数据
ticker = yf.Ticker("ENGI.PA")  # Engie，欧洲最大电力公司之一

df = ticker.history(start="2024-01-01", end="2024-12-31")

# 只保留有用的列
df = df[["Open", "High", "Low", "Close", "Volume"]]
df = df.reset_index()

# 存到SQLite
conn = sqlite3.connect("energy.db")
df.to_sql("prices", conn, if_exists="replace", index=False)
conn.close()

print("数据已存入energy.db")

# 验证读回来
conn = sqlite3.connect("energy.db")
result = pd.read_sql("SELECT * FROM prices LIMIT 5", conn)
conn.close()
print(result)
