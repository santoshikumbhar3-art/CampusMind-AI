
# CampusMind AI

## Overview
CampusMind AI is a locally running AI-powered document question-answering assistant.

## Features
- Local open-source language model using Ollama.
- PDF document processing.
- Text retrieval using TF-IDF.
- Context-based question answering.
- Page-level source references.
- FastAPI backend.

## Technology Stack
- Python
- FastAPI
- Ollama
- Qwen 2.5 1.5B
- PyMuPDF
- Scikit-learn

## Run Locally

Install dependencies:

pip install fastapi uvicorn pymupdf scikit-learn requests python-multipart

Start Ollama and download the model:

ollama run qwen2.5:1.5b

Start the backend:

python -m uvicorn main:app --reload

Open:

http://127.0.0.1:8000/docs

## Evaluation
The project was tested with 25 questions across easy, hard and unanswerable categories.

Baseline results are available in results_before.csv.

## Limitations
- Uploaded documents are stored in memory and must be uploaded again after a server restart.
- Retrieval uses TF-IDF rather than semantic embeddings.
- Evaluation accuracy requires manual verification.
