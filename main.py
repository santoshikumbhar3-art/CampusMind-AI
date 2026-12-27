
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import fitz
import requests
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = FastAPI(title="CampusMind AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL = "qwen2.5:1.5b"
chunks = []
vectorizer = None
document_matrix = None
document_name = None
page_count = 0


class Question(BaseModel):
    question: str


@app.get("/")
def home():
    return {
        "project": "CampusMind AI",
        "status": "running",
        "model": MODEL
    }


@app.get("/health")
def health():
    try:
        response = requests.get(
            "http://localhost:11434/api/tags",
            timeout=5
        )
        return {
            "ollama": "connected",
            "model_service": response.status_code == 200
        }
    except requests.RequestException:
        return {"ollama": "not connected"}


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    global chunks, vectorizer, document_matrix
    global document_name, page_count

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Please upload a PDF file.")

    try:
        content = await file.read()
        pdf = fitz.open(stream=content, filetype="pdf")

        page_count = len(pdf)
        chunks = []

        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text")

            text = re.sub(r"\s+", " ", text).strip()

            if not text:
                continue

            chunk_size = 1200
            overlap = 150

            for start in range(0, len(text), chunk_size - overlap):
                passage = text[start:start + chunk_size]

                if passage.strip():
                    chunks.append({
                        "page": page_number,
                        "text": passage
                    })

        pdf.close()

        if not chunks:
            raise HTTPException(
                400,
                "No readable text found. This may be a scanned PDF."
            )

        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        document_matrix = vectorizer.fit_transform(
            [item["text"] for item in chunks]
        )

        document_name = file.filename

        return {
            "message": "Document indexed successfully",
            "filename": document_name,
            "pages": page_count,
            "chunks": len(chunks),
            "warning": (
                "Document has fewer than 40 pages."
                if page_count < 40 else None
            )
        }

    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(500, str(error))


@app.post("/ask")
def ask_question(data: Question):
    if not chunks or vectorizer is None:
        raise HTTPException(
            400,
            "Upload a PDF document first."
        )

    question = data.question.strip()

    if not question:
        raise HTTPException(400, "Enter a question.")

    question_vector = vectorizer.transform([question])

    scores = cosine_similarity(
        question_vector,
        document_matrix
    )[0]

    best_indices = scores.argsort()[-5:][::-1]

    relevant = [
        chunks[i] for i in best_indices
        if scores[i] > 0
    ]

    if not relevant:
        return {
            "answer": "I could not find relevant information in the uploaded document.",
            "sources": []
        }

    context = "\n\n".join(
        f"Page {item['page']}: {item['text']}"
        for item in relevant
    )

    prompt = f"""
You are CampusMind AI, a university document assistant.

Answer the question using ONLY the supplied document passages.
If the answer is not supported by these passages, say:
"I could not find this information in the document."

Do not invent facts.
Mention the page numbers supporting your answer.

DOCUMENT PASSAGES:
{context}

QUESTION:
{question}

ANSWER:
"""

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False
            },
            timeout=180
        )

        response.raise_for_status()
        answer = response.json()["response"]

        return {
            "question": question,
            "answer": answer,
            "document": document_name,
            "sources": [
                {
                    "page": item["page"],
                    "passage": item["text"]
                }
                for item in relevant
            ]
        }

    except requests.RequestException as error:
        raise HTTPException(
            503,
            f"Could not contact local Ollama: {error}"
        )
