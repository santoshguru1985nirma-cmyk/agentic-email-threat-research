import pandas as pd

df = pd.read_csv(
    "data/evaluation/evaluation_results.csv"
)

# Incorrect primary category
category_errors = df[
    df["expected_category"]
    != df["predicted_category"]
]

print("\n===== CATEGORY ERRORS =====")

print(
    category_errors[[
        "email_id",
        "source",
        "expected_category",
        "predicted_category",
        "expected_subcategory",
        "predicted_subcategory",
        "status"
    ]].to_string(index=False)
)

# Correct category but incorrect subcategory
subcategory_errors = df[
    (df["expected_category"] == df["predicted_category"])
    &
    (
        df["expected_subcategory"]
        != df["predicted_subcategory"]
    )
]

print("\n===== SUBCATEGORY ERRORS =====")

print(
    subcategory_errors[[
        "email_id",
        "expected_category",
        "expected_subcategory",
        "predicted_subcategory"
    ]].to_string(index=False)
)

category_errors.to_csv(
    "data/evaluation/category_errors.csv",
    index=False
)

subcategory_errors.to_csv(
    "data/evaluation/subcategory_errors.csv",
    index=False
)