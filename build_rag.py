import pandas as pd
import argparse
import chromadb
from config import CHROMA_DB_PATH

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

parser = argparse.ArgumentParser()

parser.add_argument(
    "--data-file",
    default="data/processed/annotation_dataset.csv",
    help="Path to annotated historical email cases"
)

args = parser.parse_args()

DATA_FILE = Path(args.data_file)

if not DATA_FILE.is_absolute():

    DATA_FILE = BASE_DIR / DATA_FILE

DB_PATH = CHROMA_DB_PATH

# Step 1: Load annotated dataset
df = pd.read_csv(
    DATA_FILE,
    keep_default_na=False
)

# Step 2: Select verified emails only
df = df[df["review_status"] == "verified"]

print("Verified emails:", len(df))

if df.empty:
    raise ValueError("No verified emails found.")

# Step 3: Initialize ChromaDB
client = chromadb.PersistentClient(
    path=str(DB_PATH)
)

# Step 4: Create a collection
collection = client.get_or_create_collection(
    name="email_research"
)

# Step 5: Prepare documents
documents = []
metadatas = []
ids = []

for _, row in df.iterrows():

    document = f"""
    Subject: {row['subject']}
    Body: {row['body']}
    """

    metadata = {
        "category": str(row["category"]),
        "subcategory": str(row["subcategory"]),
        "analyst_reason": str(row["analyst_reason"]),
        "source": str(
            row.get("source", "SpamAssassin")
            or "Unspecified"
        ),
        "review_status": "verified"
    }

    documents.append(document)
    metadatas.append(metadata)
    ids.append(str(row["email_id"]))

# Step 6: Generate embeddings and store documents
collection.upsert(
    ids=ids,
    documents=documents,
    metadatas=metadatas
)

# Step 7: Verify database
print("\nRAG database created successfully.")

print("Collection name:", collection.name)
print("Total stored documents:", collection.count())
print("Database location:", DB_PATH)