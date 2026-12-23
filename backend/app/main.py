"""Run with: uvicorn app.main:app --reload (from the backend folder)."""

import logging
import os
from pathlib import Path

from dotenv import load_dotenv

from .api import create_app
from .catalog import Catalog, load_retrieval_config
from .llm.factory import model_from_env
from .retrieval import Retriever

load_dotenv(Path(__file__).resolve().parents[2] / ".env")
logging.basicConfig(level=logging.INFO)

catalog = Catalog.load()
retriever = Retriever(catalog.approved_passages(), load_retrieval_config())
app = create_app(catalog, retriever, model_from_env(os.environ))
