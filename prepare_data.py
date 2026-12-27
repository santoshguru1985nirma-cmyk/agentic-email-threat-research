import pandas as pd
from pathlib import Path

INPUT_FILE = "data/raw/SpamAssasin.csv"
OUTPUT_FILE = "data/processed/cleaned_emails.csv"

# Load dataset
df = pd.read_csv(INPUT_FILE, low_memory=False)

print("Original email count:", len(df))

# Standardize column names
df.columns = df.columns.str.strip().str.lower()

# Remove emails with missing or empty bodies
df = df.dropna(subset=["body"])
df = df[df["body"].str.strip().ne("")]

# Handle missing values
df["receiver"] = df["receiver"].fillna("")
df["subject"] = df["subject"].fillna("")

# Remove duplicate emails
df = df.drop_duplicates(
    subset=["subject", "body"]
)

# Rename original label
df = df.rename(
    columns={"label": "original_label"}
)

# Preserve the original binary classification
df["original_category"] = df["original_label"].map({
    0: "Ham",
    1: "Spam"
})

# Add custom classification fields
df["category"] = ""
df["subcategory"] = ""
df["analyst_reason"] = ""
df["review_status"] = "pending"

# Generate unique email IDs
df.insert(
    0,
    "email_id",
    [
        f"EMAIL_{i:05d}"
        for i in range(1, len(df) + 1)
    ]
)

# Create output directory
Path("data/processed").mkdir(
    parents=True,
    exist_ok=True
)

# Save cleaned data
df.to_csv(OUTPUT_FILE, index=False)

print("\nCleaned email count:", len(df))

print("\nOriginal category distribution:")
print(df["original_category"].value_counts())

print("\nProcessed dataset saved to:")
print(OUTPUT_FILE)