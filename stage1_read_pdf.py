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
reader = PdfReader("notes.pdf")
pages_data = []
for page_num, page in enumerate(reader.pages,start=1):
    text = page.extract_text()
    text = text.replace("Hidden equation", "")
    pages_data.append({
        "page":page_num,
        "text":text
    })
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
embedding_model = embedding_functions.DefaultEmbeddingFunction()
chunk_texts = []
for chunk in chunks:
    chunk_texts.append(chunk["text"])
embeddings = embedding_model(chunk_texts)
client = chromadb.PersistentClient(path= "./chroma_db")
collection = client.get_or_create_collection(name = "heat_transfer")
ids = []
documents = []
metadatas = []
for i, chunk in enumerate(chunks):
    ids.append("chunks_"+str(i))
    documents.append(chunk["text"])
    metadatas.append({
        "page":chunk["page"],
        "source":chunk["source"]
    })
if collection.count() == 0:
    collection.add(
        ids = ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings
     )
    print("Chunks added succesully")
else:
    print("Chunks already exist in database")
print("Stored chunks:",collection.count())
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
response = gemini_client.interactions.create(
    model="gemini-4-hydrogen",
    input=prompt
)
print("\nAnswer:")
print(response.output_text)
