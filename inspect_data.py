import pandas as pd
from pathlib import Path

for file in Path("data/raw").glob("*.csv"):

    print("\n" + "=" * 50)
    print("Dataset:", file.name)
    print("=" * 50)

    df = pd.read_csv(file, low_memory=False)

    print("Total emails:", len(df))
    print("Columns:", df.columns.tolist())
    print("Missing values:")
    print(df.isnull().sum())

    if "label" in df.columns:
        print("\nLabel distribution:")
        print(df["label"].value_counts())