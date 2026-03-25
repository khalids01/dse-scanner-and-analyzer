import pytest
from datetime import datetime, timezone
from app.core.database import snapshots_collection

@pytest.mark.asyncio
async def test_mongodb_connection():
    """
    INTEGRATION TEST: Verifies MongoDB connectivity and writes a dummy snapshot.
    """
    test_snapshot = {
        "timestamp": datetime.now(timezone.utc),
        "data": [{"symbol": "TEST", "ltp": 99.9}],
        "test": True
    }
    
    # Insert
    result = await snapshots_collection.insert_one(test_snapshot)
    assert result.inserted_id is not None
    
    # Cleanup
    await snapshots_collection.delete_one({"_id": result.inserted_id})
    print("MongoDB connection and write/delete verified.")
