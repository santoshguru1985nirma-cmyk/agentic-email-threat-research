import pandas as pd

FILE = "data/processed/annotation_dataset.csv"

df = pd.read_csv(FILE, keep_default_na=False)

categories = {
    "1": "Phishing",
    "2": "Spam",
    "3": "Legitimate"
}

subcategories = {
    "Phishing": [
        "Fileshare",
        "E-Signer",
        "Invoice Themed Fraud",
        "Password Reset",
        "Shipping Fraud",
        "Online Banking Fraud",
        "Brand Spoofing",
        "Voicemail",
        "Government Spoofing",
        "BEC",
        "DataChampion",
        "Other"
    ],
    "Spam": [
        "Moneymaking",
        "Meds",
        "Adult",
        "Dating",
        "Fraud/Scams",
        "Nigerian",
        "CanSpam",
        "B2B",
        "Advance Fee Fraud",
        "Other"
    ],
    "Legitimate": [
        "Phish Simulation",
        "Marketing",
        "Notification",
        "Bounceback",
        "Business Communication",
        "Other"
    ]
}

for index, row in df.iterrows():

    if row["review_status"] == "verified":
        continue

    print("\n" + "=" * 60)
    print("Email ID:", row["email_id"])
    print("Sender:", ascii(str(row["sender"])))
    print("Subject:", ascii(str(row["subject"])))
    print("=" * 60)

    # Display email as text without executing HTML.
    print(ascii(str(row["body"])))

    print("\n1. Phishing")
    print("2. Spam")
    print("3. Legitimate")
    print("4. Skip")
    print("0. Exit")

    choice = input("\nSelect category: ").strip()

    if choice == "0":
        break

    if choice not in categories:
        continue

    category = categories[choice]

    options = subcategories[category]

    print("\nSelect subcategory:")

    for number, option in enumerate(options, 1):
        print(f"{number}. {option}")

    try:
        selection = int(input("Enter number: "))

        if not 1 <= selection <= len(options):
            continue

        subcategory = options[selection - 1]

    except ValueError:
        continue

    reason = input("Classification reason: ").strip()

    if not reason:
        print("Please provide an evidence-based reason.")
        continue

    df.at[index, "category"] = category
    df.at[index, "subcategory"] = subcategory
    df.at[index, "analyst_reason"] = reason
    df.at[index, "review_status"] = "verified"

    # Save progress after every email.
    df.to_csv(FILE, index=False)

    print("Annotation saved successfully.")

print("\nAnnotation progress:")
print(df["review_status"].value_counts())