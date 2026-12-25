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
print("your question:",question)
question_embedding = embedding_model([question])
print("Number of embeddings:",len(question_embedding))
print("Dimensions;",len(question_embedding[0]))
results = collection.query(
    query_embeddings=question_embedding,
    n_results=5
)
for i in range(len(results["ids"][0])):
    print("Result:", i + 1)
    print("ID:", results["ids"][0][i])
    print("Text:", results["documents"][0][i])
    print("Page:", results["metadatas"][0][i]["page"])
    print("Source:", results["metadatas"][0][i]["source"])
    print("Distance:", results["distances"][0][i])
    print("----------------------------")