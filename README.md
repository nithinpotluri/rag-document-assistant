# RAG Document Assistant

A Retrieval-Augmented Generation (RAG) application that answers questions from PDF documents using semantic search and Google Gemini AI.

## Demo

### Document-Based Question
![Correct Answer](screenshots/correct_answer.png)

### Out-of-Scope Question
![Unknown Answer](screenshots/unknown_answer.png)

## How It Works

1. Extracts text from a PDF and divides it into overlapping chunks.
2. Generates vector embeddings and retrieves relevant content using ChromaDB.
3. Uses Gemini AI to generate answers grounded in the retrieved document content.

## Architecture

PDF → Text Extraction → Chunking → Embeddings → ChromaDB

User Question → Semantic Search → Retrieved Context → Gemini AI → Answer

## Features

- PDF text extraction
- Semantic similarity search
- Persistent vector database
- Context-grounded AI responses
- Out-of-scope question rejection
- Retrieved page references
- Interactive web interface
- Docker configuration

## Evaluation Results

The application was manually evaluated using 24 questions based on a 17-page Heat Transfer Fundamentals document.

| Category | Correct | Total |
|---|---:|---:|
| Theoretical questions | 10 | 10 |
| Formula-based questions | 5 | 5 |
| Numerical questions | 5 | 5 |
| Out-of-scope questions | 4 | 4 |
| Total | 24 | 24 |

**Evaluation summary:** Successfully answered 20 document-based questions and correctly rejected 4 out-of-scope questions during manual testing.

During earlier development, the system failed to retrieve relevant information for some questions. Increasing the number of retrieved chunks from 5 to 8 improved retrieval performance on the earlier document.

The evaluation demonstrates reliable performance on a limited test dataset. Accuracy may vary depending on document complexity, retrieval quality and question ambiguity.

## Technologies Used

- Python 3.12
- FastAPI
- ChromaDB
- Google Gemini API
- all-MiniLM-L6-v2
- pypdf
- HTML, CSS and JavaScript
- Docker
- Git and GitHub

## Project Structure

```text
rag-document-assistant/
├── static/
│   └── index.html
├── screenshots/
├── ingest.py
├── rag.py
├── main.py
├── app.py
├── notes.pdf
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
└── README.md
```

## Installation and Usage

Clone the repository:

```bash
git clone https://github.com/nithinpotluri/rag-document-assistant.git
cd rag-document-assistant
```

Create and activate a virtual environment (Windows):

```bash
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project directory:

```text
GEMINI_API_KEY=your_api_key_here
```

Start the web application:

```bash
uvicorn app:app --reload
```

Open http://127.0.0.1:8000 in your browser.

Alternatively, run the command-line application:

```bash
python main.py
```

## Deployment Status

The application runs locally and includes Docker configuration for future cloud deployment. Public hosting has not yet been completed.

## Future Improvements

- Support multiple PDF documents.
- Allow PDF uploads through the web interface.
- Implement section-aware text chunking.
- Add automated accuracy evaluation.
- Improve source citation precision.
- Deploy the application online.

## Author

Nithin Chowdary
