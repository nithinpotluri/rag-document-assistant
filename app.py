from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from ingest import load_pdf, make_chunks, build_database
from rag import search, build_prompt, ask_ai

app = FastAPI()
pages_data = load_pdf("notes.pdf")
chunks = make_chunks(pages_data)
collection = build_database(chunks)
class Question(BaseModel):
    question: str

@app.get("/")
def home():
    return FileResponse("static/index.html")
@app.post("/ask")
def ask(data: Question):
    try:
        question = data.question

        results = search(question, collection)
        prompt = build_prompt(question, results)
        answer = ask_ai(prompt)

        sources = []

        for metadata in results["metadatas"][0]:
            page = metadata["page"]

            if page not in sources:
                sources.append(page)

        return {"answer": answer, "sources": sources}

    except Exception as e:
        print("Error:", str(e))
        return {"answer": "Unable to generate an answer.", "sources": []}