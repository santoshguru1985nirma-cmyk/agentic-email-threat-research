import pandas as pd

df = pd.read_csv(
    "data/processed/annotation_dataset.csv",
    keep_default_na=False
)

# Only select emails not used in the RAG database
pending = df[df["review_status"] == "pending"]

ham = pending[
    pending["original_label"] == 0
].sample(n=10, random_state=100)

spam = pending[
    pending["original_label"] == 1
].sample(n=10, random_state=100)

evaluation = pd.concat(
    [ham, spam],
    ignore_index=True
)

evaluation = evaluation.sample(
    frac=1,
    random_state=100
)

evaluation.to_csv(
    "data/evaluation/real_test_emails.csv",
    index=False
)

print("Real evaluation emails:", len(evaluation))