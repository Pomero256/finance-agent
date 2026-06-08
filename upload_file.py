import csv
from collections import defaultdict
import certifi
from pymongo import MongoClient

# File name of your existing CSV
CSV_FILENAME = "financial_transactions.csv"

# 1. Read the CSV and group by month
monthly_buckets = defaultdict(
    lambda: {"total_credit": 0, "total_debit": 0, "transactions": []}
)

with open(CSV_FILENAME, mode="r") as file:
    reader = csv.DictReader(file)
    for row in reader:
        date_str = row["date"]  # e.g., "2026-05-01"
        month_key = date_str[:7]  # Extracts "2026-05"
        amount = int(row["amount"])
        t_type = row["type"]

        # Add to the transaction list
        monthly_buckets[month_key]["transactions"].append(
            {
                "date": date_str,
                "description": row["description"],
                "amount": amount,
                "type": t_type,
            }
        )

        # Update totals
        if t_type == "CREDIT":
            monthly_buckets[month_key]["total_credit"] += amount
        else:
            monthly_buckets[month_key]["total_debit"] += amount

# 2. Convert to final MongoDB document format
final_documents = []
for month, data in monthly_buckets.items():
    doc = {
        "month": month,
        "total_credit": data["total_credit"],
        "total_debit": data["total_debit"],
        "net_savings": data["total_credit"] + data["total_debit"],
        "transactions": data["transactions"],
    }
    final_documents.append(doc)

# 3. Connect and upload to MongoDB Atlas
MONGO_URI="mongodb+srv://pooja0570stellar_db_user:yb7kr7FRISbG2i8O@cluster0.m3gp03e.mongodb.net/?appName=Cluster0"

try:
    print("Connecting to MongoDB Atlas...")
    client = MongoClient(MONGO_URI, tlsCAFile=certifi.where())

    db = client["finance_agent_db"]
    collection = db["monthly_expenses"]

    collection.delete_many({})  # Clear old data
    result = collection.insert_many(final_documents)

    print(
        f"🎉 Success! Read '{CSV_FILENAME}' and inserted {len(result.inserted_ids)} monthly records."
    )

except Exception as e:
    print(f"❌ An error occurred: {e}")