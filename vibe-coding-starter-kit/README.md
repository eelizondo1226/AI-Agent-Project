# Vibe-Coding Starter Kit

A starter kit for building a business app with an AI coding assistant, **the way professionals do**:
plan first, make the AI ask questions and label its assumptions, define "done" as real checks,
use separate passes to write, test, document and review, and keep a DEVBOOK and a BUGLOG.

It works with any AI tool: GitHub Copilot, Claude Code, Cursor, ChatGPT, etc.

**Start here → [`GUIDE.md`](GUIDE.md)**

| | |
|---|---|
| [`GUIDE.md`](GUIDE.md) | The step-by-step workflow |
| [`AGENTS.md`](AGENTS.md) | The rules your AI follows (fill in the Project section) |
| [`docs/PLAN.md`](docs/PLAN.md) | Plan template |
| [`DEVBOOK.md`](DEVBOOK.md) / [`BUGLOG.md`](BUGLOG.md) | Project records |
| [`agents/`](agents/) | Planner, Author, Tester, Docs writer and Reviewer prompts |
| [`prompts/PROMPTS.md`](prompts/PROMPTS.md) | Copy-paste questions for everyday use |
| [`examples/worked-example.md`](examples/worked-example.md) | One feature taken through the full loop |

## This app

A small dashboard for one retail owner. It reads `Online Retail.xlsx`, shows how many invoice lines loaded and how many United Kingdom lines remain after cleaning, then lets you pick a month from 2010-12 through 2011-12. For that month it shows the stock code that sold the most units, a bar chart of the top 10 products by units, the customer who bought the most units, a top-10 table for each, and the month's revenue in USD with a dollar sign and two decimal places.

From this folder:

```
pip install -r requirements.txt
streamlit run app.py
pytest
```
