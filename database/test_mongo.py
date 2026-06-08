from pymongo import MongoClient

MONGO_URI = "mongodb+srv://pooja0570stellar_db_user:yb7kr7FRISbG2i8O@cluster0.m3gp03e.mongodb.net/?appName=Cluster0"

try:
    client = MongoClient(MONGO_URI)

    # Force connection
    client.admin.command("ping")

    print("✅ Successfully connected to MongoDB Atlas!")

    print("\nDatabases:")
    for db in client.list_database_names():
        print(f" - {db}")

except Exception as e:
    print(f"❌ Connection failed: {e}")