import os
from dotenv import load_dotenv
from google import genai
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
gemini_client = genai.Client(api_key=api_key)
if not api_key:
    raise SystemExit("API key not found. Check your .env file.")
import chromadb
from chromadb.utils import embedding_functions
import random
from pypdf import PdfReader
def load_pdf(file_path):
    reader = PdfReader(file_path)
    pages_data=[]
    for page_num, page in enumerate(reader.pages,start=1):
        text = page.extract_text()
        text = text.replace("Hidden equation", " ")
        pages_data.append({
            "page":page_num,
            "text":text
        })
    return pages_data
pages_data = load_pdf("notes.pdf")
def make_chunks(pages_data):
    chunk_size = 1000
    overlap = 200
    chunks = []
    for page in pages_data:
        if page["page"] in [1,2]:
            continue
        text = page["text"]
        page_num = page["page"]

        for start in range(0,len(text),chunk_size - overlap):
            chunk = text[start:start+chunk_size]
            chunks.append({
                "text":chunk,
                "page":page_num,
                "source":"notes.pdf"
            })
            if start + chunk_size >= len(text):
                break
    return chunks
chunks = make_chunks(pages_data)
embedding_model = embedding_functions.DefaultEmbeddingFunction()


def build_database(chunks):
    client = chromadb.PersistentClient(path="./chroma_db")

    collection = client.get_or_create_collection(
        name="heat_transfer"
    )

    if collection.count() == 0:
        ids = []
        documents = []
        metadatas = []

        for i, chunk in enumerate(chunks):
            ids.append("chunks_" + str(i))
            documents.append(chunk["text"])
            metadatas.append({
                "page": chunk["page"],
                "source": chunk["source"]
            })

        embeddings = embedding_model(documents)

        collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings
        )

        print("Chunks added successfully")

    else:
        print("Chunks already exist in database")

    print("Stored chunks:", collection.count())

    return collection


collection = build_database(chunks)
question = input("Enter your question: ")
question_embedding = embedding_model([question])

results = collection.query(
    query_embeddings=question_embedding,
    n_results=5
)
rule = "Answer only using the material below. If the answer isn't there, say you don't know."
material = ""
for i in range(len(results["documents"][0])):
    text = results["documents"][0][i]
    page_num = results["metadatas"][0][i]["page"]
    material += f"Page {page_num}:\n{text}\n--------------------\n\n"
prompt = f"""
{rule}

Material:
{material}

Question:
{question}
"""
try:
    print("Generating answer...", flush=True)

    response = gemini_client.interactions.create(
        model="gemini-3.5-flash-lite",
        input=prompt
    )

    print("\nAnswer:")
    print(response.output_text)

except Exception as e:
    print("Unable to generate an answer.")
    print("Error type:", type(e).__name__)
    print("Error details:", str(e))