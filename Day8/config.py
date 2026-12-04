from pathlib import Path
import os
from dotenv import load_dotenv
BASE_DIR=Path(__file__).resolve().parent
load_dotenv(BASE_DIR/".env")
DATA_DIR=BASE_DIR/"data"; CHECKPOINT_DIR=BASE_DIR/"checkpoints"
LOG_DIR=BASE_DIR/"logs"; CHROMA_DIR=BASE_DIR/"chroma_db"
GROQ_API_KEY=os.getenv("GROQ_API_KEY","")
MODEL_NAME=os.getenv("MODEL_NAME","llama-3.3-70b-versatile")
USE_LLM=os.getenv("USE_LLM","false").lower()=="true"
LOW_STOCK_THRESHOLD=int(os.getenv("LOW_STOCK_THRESHOLD","3"))
