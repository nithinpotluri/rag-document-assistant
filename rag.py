import os
from dotenv import load_dotenv
from google import genai
from ingest import embedding_model


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise SystemExit("API key not found. Check your .env file.")

gemini_client = genai.Client(api_key=api_key)


def search(question, collection):
    question_embedding = embedding_model([question])

    results = collection.query(
        query_embeddings=question_embedding,
        n_results=8
    )

    return results


def build_prompt(question, results):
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

    return prompt


def ask_ai(prompt):
    try:
        print("Generating answer...", flush=True)

        response = gemini_client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=prompt
        )

        return response.output_text

    except Exception as e:
        print("Error type:", type(e).__name__)
        print("Error details:", str(e))

        return "Unable to generate an answer."