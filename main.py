"""Small API over the cleaned data. Run index.ipynb first, then: uvicorn main:app"""
import pandas as pd
from fastapi import FastAPI, HTTPException

app = FastAPI(title='ArticleInsights')


def load_data():
    try:
        return pd.read_csv('outputs/articles_clean.csv')
    except FileNotFoundError:
        raise HTTPException(503, 'Run index.ipynb first to create outputs/articles_clean.csv')


@app.get('/')
def home():
    return {'message': 'Home Page'}


@app.get('/view')
def view(limit: int = 50, offset: int = 0):
    rows = load_data().iloc[max(offset, 0):max(offset, 0) + max(limit, 0)]
    return rows.astype(object).where(rows.notna(), None).to_dict(orient='records')


@app.get('/articles-by-each-author')
def articles_by_author():
    return load_data()['Author'].value_counts().to_dict()
