from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

# Temporary in-memory storage — we'll swap this for Postgres in a later ticket
expenses = []

class Expense(BaseModel):
    title: str
    amount: float
    category: str

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/expenses")
def add_expense(expense: Expense):
    expenses.append(expense)
    return {"message": "Expense added", "expense": expense}

@app.get("/expenses")
def get_expenses():
    return expenses
