import chromadb

from functools import lru_cache

from config import (
    CHROMA_DB_PATH,
    RAG_TOP_K
)


# Initialize database only when retrieval is required
@lru_cache(maxsize=1)
def get_collections():

    if not CHROMA_DB_PATH.is_dir():

        raise FileNotFoundError(
            "ChromaDB database not found. "
            "Please build the RAG database first."
        )

    client = chromadb.PersistentClient(
        path=str(CHROMA_DB_PATH)
    )

    email_collection = client.get_collection(
        name="email_research"
    )

    knowledge_collection = client.get_collection(
        name="spam_knowledge"
    )

    return email_collection, knowledge_collection


def retrieve_context(
    email_text,
    top_k=RAG_TOP_K
):

    if top_k < 1:

        raise ValueError(
            "top_k must be positive"
        )

    email_collection, knowledge_collection = (
        get_collections()
    )

    context = {}

    for name, collection in [
        ("historical_cases", email_collection),
        ("research_knowledge", knowledge_collection)
    ]:

        count = collection.count()

        if count == 0:

            context[name] = []
            continue

        results = collection.query(
            query_texts=[email_text],
            n_results=min(top_k, count)
        )

        context[name] = []

        for i, metadata in enumerate(
            results["metadatas"][0]
        ):

            context[name].append({
                "id": results["ids"][0][i],

                "document":
                    results["documents"][0][i],

                "metadata": metadata,

                "distance":
                    results["distances"][0][i]
            })

    return context


if __name__ == "__main__":

    email = input("Enter email content: ")

    context = retrieve_context(email)

    for collection_name, records in context.items():

        print("\n" + "=" * 50)

        print(collection_name.upper())

        print("=" * 50)

        for record in records:

            print("\nID:", record["id"])

            print(
                "Category:",
                record["metadata"]["category"]
            )

            print(
                "Subcategory:",
                record["metadata"]["subcategory"]
            )

            print(
                "Distance:",
                record["distance"]
            )