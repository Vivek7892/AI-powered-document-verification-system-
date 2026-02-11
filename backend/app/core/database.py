from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.server_api import ServerApi
import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL")
DATABASE_NAME = os.getenv("DATABASE_NAME", "document_verification")

class Database:
    client: AsyncIOMotorClient = None
    
db = Database()

async def connect_to_mongo():
    db.client = AsyncIOMotorClient(MONGODB_URL, server_api=ServerApi('1'))
    try:
        await db.client.admin.command('ping')
        print("✅ Connected to MongoDB Atlas")
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        raise e

async def close_mongo_connection():
    if db.client:
        db.client.close()
        print("🔌 MongoDB connection closed")

def get_database():
    return db.client[DATABASE_NAME]

def get_collection(collection_name: str):
    database = get_database()
    return database[collection_name]
