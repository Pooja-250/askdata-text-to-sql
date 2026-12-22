#!/usr/bin/env python
# coding: utf-8

# In[21]:


import pandas as pd
import sqlite3

df = pd.read_csv("Tele Customer Churn.csv")
con = sqlite3.connect("churn.db")
df.to_sql("customers", con, if_exists="replace", index=False)

columns = pd.read_sql("PRAGMA table_info(customers)", con)
schema = ", ".join(columns["name"] + " (" + columns["type"] + ")")


# In[31]:


from google import genai
from getpass import getpass

client = genai.Client(api_key=getpass("Paste your Gemini API Key here: "))


# In[32]:


def run_sql(sql):
    query = sql.strip().rstrip(";")
    if not query.lower().startswith("select") or ";" in query:
        print("Blocked: only a single SELECT query is allowed.")
        return None
    read_only = sqlite3.connect("file:churn.db?mode=ro", uri=True)
    try:
        return pd.read_sql(query, read_only)
    except Exception as e:
        print("SQL error:", e)
        return None
    finally:
        read_only.close()


# In[33]:


base = "SELECT COUNT(*) FROM customers"
tests = [
    ("How many customers are there?", base),
    ("How many customers have churned?", base + " WHERE Churn='Yes'"),
    ("What percentage of customers churned?", "SELECT 100.0*AVG(Churn='Yes') FROM customers"),
    ("How many customers have a month-to-month contract?", base + " WHERE Contract='Month-to-month'"),
    ("How many customers have a two year contract?", base + " WHERE Contract='Two year'"),
    ("How many customers use fiber optic internet?", base + " WHERE InternetService='Fiber optic'"),
    ("How many customers are senior citizens?", base + " WHERE SeniorCitizen=1"),
    ("What is the average monthly charge of churned customers?", "SELECT AVG(MonthlyCharges) FROM customers WHERE Churn='Yes'"),
    ("Which payment method has the most churned customers?", "SELECT PaymentMethod FROM customers WHERE Churn='Yes' GROUP BY PaymentMethod ORDER BY COUNT(*) DESC LIMIT 1"),
    ("What is the average tenure of all customers?", "SELECT AVG(tenure) FROM customers"),
]

def first_value(table):
    if table is None or table.empty:
        return None
    value = table.iloc[0, 0]
    return value if isinstance(value, str) else round(float(value), 1)


# In[34]:


import json
from google.genai import errors

def ask_gemini(prompt):
    for model in ["gemini-3.1-flash-lite", "gemini-3.5-flash-lite", "gemini-2.5-flash"]:
        try:
            response = client.models.generate_content(model=model, contents=prompt)
            print("Model used:", model)
            return response.text
        except errors.APIError as e:
            print(model, "failed with error", e.code)
    raise RuntimeError("No model available. Try again later.")

questions = [q for q, _ in tests]
prompt = f"""
You are a SQLite expert.
Table: customers
Columns: {schema}
Churn is 'Yes' or 'No'. Contract is 'Month-to-month', 'One year' or 'Two year'.

Write one SELECT query for each question below.
Percentages must be on a 0 to 100 scale.
Return only a JSON list of SQL strings, in the same order.

Questions: {json.dumps(questions)}
"""

text = ask_gemini(prompt)
sqls = json.loads(text[text.find("["):text.rfind("]") + 1])

rows = []
for (question, correct_sql), sql in zip(tests, sqls):
    expected = first_value(run_sql(correct_sql))
    got = first_value(run_sql(sql))
    rows.append((question, expected, got, expected == got, sql))

report = pd.DataFrame(rows, columns=["question", "expected", "got", "correct", "sql"])
print(f"Accuracy: {report['correct'].sum()} / {len(report)}")
report


# In[38]:


def ask(question):
    prompt = f"""Write one SQLite SELECT query for this question.
Table: customers. Columns: {schema}
Write each clause (SELECT, FROM, WHERE, GROUP BY, ORDER BY, LIMIT) on a new line.
If the question asks for the highest or lowest, return only that name with LIMIT 1.
Return only the SQL, without markdown.
Question: {question}"""
    sql = ask_gemini(prompt).replace("```sql", "").replace("```", "").strip()
    print("SQL:", sql)
    return run_sql(sql)

ask("Among customers with tenure of 12 months or less, which internet service has the highest churn rate?")


# In[ ]:




