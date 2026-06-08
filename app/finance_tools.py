import certifi
from bson.objectid import ObjectId
from pymongo import MongoClient

# Initialize Mongo connection
MONGO_URI = "mongodb+srv://pooja0570stellar_db_user:********@cluster0.m3gp03e.mongodb.net/?appName=Cluster0"
client = MongoClient(MONGO_URI, tlsCAFile=certifi.where())
db = client["finance_agent_db"]
collection = db["monthly_expenses"]


def get_monthly_summary(month_string: str) -> dict:
    """Tool: Fetches the entire financial breakdown for a specific month.

    Input format: 'YYYY-MM' (e.g., '2026-10')
    """
    query = {"month": month_string}
    result = collection.find_one(query)
    if result:
        # Remove MongoDB ObjectId for cleaner AI context parsing
        result.pop("_id", None)
        return result
    return {"error": f"No data found for the month: {month_string}"}


def add_new_transaction(month_string: str, description: str, amount: int, type_string: str) -> str:
    """Tool: Dynamically adds a single transaction to a specific month's array

    and recalculates the monthly totals.
    """
    from datetime import datetime

    today_str = datetime.now().strftime("%Y-%m-%d")

    # 1. Structure the new transaction sub-document
    new_tx = {
        "date": today_str,
        "description": description.upper(),
        "amount": amount,
        "type": type_string.upper(),
    }

    # 2. Update totals conditionally based on transaction type
    inc_field = "total_credit" if type_string.upper() == "CREDIT" else "total_debit"

    # 3. Push to array and update numbers simultaneously
    result = collection.update_one(
        {"month": month_string},
        {
            "$push": {"transactions": new_tx},
            "$inc": {inc_field: amount, "net_savings": amount},
        },
        upsert=True,  # Creates the month document if it doesn't exist yet
    )

    if result.modified_count > 0 or result.upserted_id:
        return f"Successfully added {description} transaction to {month_string}."
    return "Failed to log transaction."

def get_spending_breakdown(month_string: str) -> dict:
    """Tool: Uses MongoDB Aggregation to calculate total spending per category

    and find the highest expense item.
    """
    # 1. Unwind the transactions array to process items individually
    pipeline = [
        {"$match": {"month": month_string}},
        {"$unwind": "$transactions"},
        {
            "$group": {
                "_id": "$transactions.description",
                "total_spent": {"$sum": "$transactions.amount"},
                "count": {"$sum": 1},
            }
        },
        {"$sort": {"total_spent": 1}},  # Sorts lowest numbers (highest debits) to top
    ]

    results = list(collection.aggregate(pipeline))

    if not results:
        return {"message": f"No transactions found to analyze for {month_string}."}

    breakdown = {}
    for item in results:
        breakdown[item["_id"]] = {
            "total_amount": item["total_spent"],
            "transaction_count": item["count"],
        }
    return breakdown


def remove_transaction(month_string: str, description: str) -> str:
    """Tool: Uses MongoDB $pull to remove a specific transaction from the array

    and automatically updates the monthly summary totals.
    """
    # Find the transaction first to know how much to subtract from totals
    month_data = collection.find_one({"month": month_string})
    if not month_data:
        return f"No records found for month {month_string}."

    # Locate the target transaction item
    target_tx = None
    for tx in month_data.get("transactions", []):
        if tx["description"].upper() == description.upper():
            target_tx = tx
            break

    if not target_tx:
        return (
            f"Could not find any transaction named '{description}' in {month_string}."
        )

    amount_to_reverse = target_tx["amount"]
    dec_field = (
        "total_credit" if target_tx["type"] == "CREDIT" else "total_debit"
    )

    # Use $pull to remove the item from the array, and reverse its value from metrics
    result = collection.update_one(
        {"month": month_string},
        {
            "$pull": {"transactions": {"description": description.upper()}},
            "$inc": {dec_field: -amount_to_reverse, "net_savings": -amount_to_reverse},
        },
    )

    if result.modified_count > 0:
        return f"Successfully deleted '{description}' from {month_string} and recalculated totals."
    return "Failed to delete transaction."


# --- Quick local testing block ---
if __name__ == "__main__":
    # Test reading
    print(get_monthly_summary("2025-10"))

    # Test adding a quick coffee expense
    # print(add_new_transaction("2026-10", "STARBUCKS", -350, "DEBIT"))