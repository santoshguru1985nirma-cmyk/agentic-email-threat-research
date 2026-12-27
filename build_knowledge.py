import json
import chromadb

from pathlib import Path
from config import CHROMA_DB_PATH

BASE_DIR = Path(__file__).resolve().parent

# Load classification knowledge
with open(
    BASE_DIR / "data" / "knowledge.json",
    encoding="utf-8"
) as f:
    records = json.load(f)

# Connect to existing ChromaDB
client = chromadb.PersistentClient(
    path=str(CHROMA_DB_PATH)
)

# Create a second collection
collection = client.get_or_create_collection(
    name="spam_knowledge"
)

documents = []
metadatas = []
ids = []

for record in records:

    document = f"""
    Category: {record['category']}
    Subcategory: {record['subcategory']}
    Definition: {record['description']}
    Indicators: {record.get('indicators', '')}
    """

    documents.append(document)

    metadatas.append({
        "category": record["category"],
        "subcategory": record["subcategory"],
        "source": "Research Taxonomy"
    })

    ids.append(record["id"])

# Store the knowledge documents
collection.upsert(
    ids=ids,
    documents=documents,
    metadatas=metadatas
)

print("Knowledge database created successfully.")
print("Collection:", collection.name)
print("Total knowledge documents:", collection.count())