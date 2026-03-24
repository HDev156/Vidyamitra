import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

async def test():
    print("Connecting to MongoDB...")
    try:
        client = AsyncIOMotorClient('mongodb://localhost:27017', serverSelectionTimeoutMS=2000)
        await client.admin.command('ping')
        print("✅ Ping successful")
    except Exception as e:
        print(f"❌ Connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(test())
