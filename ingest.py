from pypdf import PdfReader
import chromadb
from chromadb.utils import embedding_functions


embedding_model = embedding_functions.DefaultEmbeddingFunction()


def load_pdf(file_path):
    reader = PdfReader(file_path)
    pages_data = []

    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        text = text.replace("Hidden equation", " ")

        pages_data.append({
            "page": page_num,
            "text": text
        })

    return pages_data


def make_chunks(pages_data):
    chunk_size = 1000
    overlap = 200
    chunks = []

    for page in pages_data:
        if page["page"] in [1, 2]:
            continue

        text = page["text"]
        page_num = page["page"]

        for start in range(0, len(text), chunk_size - overlap):
            chunk = text[start:start + chunk_size]

            chunks.append({
                "text": chunk,
                "page": page_num,
                "source": "notes.pdf"
            })

            if start + chunk_size >= len(text):
                break

    return chunks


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