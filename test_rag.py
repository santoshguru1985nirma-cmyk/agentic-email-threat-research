import chromadb

from pathlib import Path

DB_PATH = (
    Path(__file__).resolve().parent / "chroma_db"
)

client = chromadb.PersistentClient(
    path=str(DB_PATH)
)

collection = client.get_collection(
    name="email_research"
)

query = input("Enter email content: ")

results = collection.query(
    query_texts=[query],
    n_results=min(3, collection.count())
)

print("\n===== SIMILAR RESEARCH CASES =====")

for i, metadata in enumerate(
    results["metadatas"][0]
):

    print("\nResult:", i + 1)
    print("Email ID:", results["ids"][0][i])
    print("Category:", metadata["category"])
    print("Subcategory:", metadata["subcategory"])
    print("Analyst reason:", metadata["analyst_reason"])
    print("Vector distance:", results["distances"][0][i])