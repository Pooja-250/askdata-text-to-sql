import sqlite3
import pandas as pd
import streamlit as st
from google import genai

MODEL = "gemini-3.1-flash-lite"

st.title("AskData: Ask Questions About Customer Churn")


@st.cache_resource
def setup_database():
    df = pd.read_csv("Tele Customer Churn.csv")
    con = sqlite3.connect("churn.db")
    df.to_sql("customers", con, if_exists="replace", index=False)
    con.close()
    return ", ".join(df.columns)


def generate_sql(question, schema):
    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    prompt = f"""Write one SQLite SELECT query for this question.
Table: customers. Columns: {schema}
Churn is 'Yes' or 'No'. tenure is in months.
Return only the SQL, without markdown.
Question: {question}"""
    response = client.models.generate_content(model=MODEL, contents=prompt)
    return response.text.replace("```sql", "").replace("```", "").strip()


def run_sql(sql):
    query = sql.strip().rstrip(";")
    if not query.lower().startswith("select") or ";" in query:
        raise ValueError("Only a single SELECT query is allowed.")
    con = sqlite3.connect("file:churn.db?mode=ro", uri=True)
    try:
        return pd.read_sql(query, con)
    finally:
        con.close()


schema = setup_database()
st.write("This app answers questions about 7,043 telecom customers. Try:")
st.markdown("""
- How many customers have churned?
- Show churn percentage for each contract type.
- What is the average monthly charge of churned customers?
""")
question = st.text_input("Your question", "How many customers have churned?")

if st.button("Ask"):
    try:
        sql = generate_sql(question, schema)
        st.code(sql, language="sql")
        result = run_sql(sql)
        st.dataframe(result)
        if result.shape[1] == 2 and len(result) > 1 and pd.api.types.is_numeric_dtype(result.iloc[:, 1]):
            st.bar_chart(result, x=result.columns[0], y=result.columns[1])
    except Exception as error:
        print(error)
        st.error("Could not answer. Please rephrase or try again later.")
