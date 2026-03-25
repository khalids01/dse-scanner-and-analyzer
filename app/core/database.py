from motor.motor_asyncio import AsyncIOMotorClient
import os

# For MVP, we'll use a local MongoDB or a placeholder URI
# You can update this in your .env file later
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = "dse_watcher"

client = AsyncIOMotorClient(MONGODB_URL)
db = client[DATABASE_NAME]

# Collections
snapshots_collection = db["market_snapshots"]
