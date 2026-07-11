from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

expenses = []

class Expense(BaseModel):
    title: str
    amount: float
    category: str

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    total = sum(e["amount"] for e in expenses)
    return templates.TemplateResponse("index.html", {
        "request": request,
        "expenses": expenses,
        "total": total
    })

@app.post("/add", response_class=HTMLResponse)
def add_expense_form(request: Request, title: str = Form(...), amount: float = Form(...), category: str = Form(...)):
    expenses.append({"title": title, "amount": amount, "category": category})
    total = sum(e["amount"] for e in expenses)
    return templates.TemplateResponse("index.html", {
        "request": request,
        "expenses": expenses,
        "total": total
    })

# Keep the original JSON API endpoints too
@app.post("/expenses")
def add_expense(expense: Expense):
    expenses.append(expense.dict())
    return {"message": "Expense added", "expense": expense}

@app.get("/expenses")
def get_expenses():
    return expenses
