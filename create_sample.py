import pandas as pd

df = pd.read_csv(
    "data/processed/cleaned_emails.csv",
    keep_default_na=False
)

# Select 75 original ham emails
ham = df[df["original_label"] == 0].sample(
    n=75,
    random_state=42
)

# Select 75 original spam emails
spam = df[df["original_label"] == 1].sample(
    n=75,
    random_state=42
)

# Combine and shuffle
sample = pd.concat(
    [ham, spam],
    ignore_index=True
)

sample = sample.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)

# Save annotation dataset
sample.to_csv(
    "data/processed/annotation_dataset.csv",
    index=False
)

print("Total sampled emails:", len(sample))

print("\nOriginal label distribution:")
print(sample["original_label"].value_counts())