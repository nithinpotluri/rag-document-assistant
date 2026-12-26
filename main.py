from ingest import load_pdf, make_chunks, build_database
from rag import search, build_prompt, ask_ai


pages_data = load_pdf("notes.pdf")

chunks = make_chunks(pages_data)

collection = build_database(chunks)


while True:
    question = input("\nEnter your question (or type quit): ")

    if question.lower().strip() == "quit":
        print("Goodbye!")
        break

    results = search(question, collection)

    prompt = build_prompt(question, results)

    answer = ask_ai(prompt)

    print("\nAnswer:")
    print(answer)