# AskData: GenAI Text-to-SQL Assistant

**Live Demo:** https://askdata-text-to-sql-nfcwanvxdz22gvssd7wbvr.streamlit.app/

## Problem
Many business users need answers from data but don't know SQL.
AskData turns an English question into SQL and shows the result.

## Tools
Python, pandas, SQLite, Gemini API (gemini-3.1-flash-lite), Streamlit

## How it works
Question → Gemini writes SQL → safety check → SQLite runs it → table or chart

## Safety
- Only a single SELECT query is allowed
- The database is opened in read-only mode
- The API key is stored in Streamlit Secrets, not in the code

## Testing
Tested in the notebook on 7,043 customer records:
10 out of 10 basic questions answered correctly.
A harder question (highest first-year churn by internet service)
was also correct: Fiber optic, 69.9%.

## Sample questions
- How many customers have churned?
- Show churn percentage for each contract type.
- What is the average monthly charge of churned customers?

<img width="715" height="365" alt="Screenshot 2026-12-22 215818" src="https://github.com/user-attachments/assets/7df49692-3301-48a8-8ac2-d52edfd9d88c" />




## Run locally
1. `pip install -r requirements.txt`
2. Create `.streamlit/secrets.toml` with `GEMINI_API_KEY = "your_key"`
3. `streamlit run app.py`

## Limitations
The model can write wrong SQL, and the free API has usage limits.
