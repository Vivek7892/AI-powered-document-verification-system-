"""
Initialize MongoDB Collections and Indexes
Run: python init_mongodb.py
"""

import sys
sys.path.append('app')

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.server_api import ServerApi
import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL")
DATABASE_NAME = os.getenv("DATABASE_NAME", "document_verification")

async def create_indexes():
    """Create indexes for all collections"""
    
    client = AsyncIOMotorClient(MONGODB_URL, server_api=ServerApi('1'))
    db = client[DATABASE_NAME]
    
    print("=" * 60)
    print("INITIALIZING MONGODB COLLECTIONS AND INDEXES")
    print("=" * 60)
    
    try:
        # Test connection
        await client.admin.command('ping')
        print("\n[OK] Connected to MongoDB Atlas")
        
        # Users Collection
        print("\n[1/4] Creating indexes for 'users' collection...")
        users = db.users
        await users.create_index("email", unique=True)
        await users.create_index("role")
        await users.create_index("is_active")
        await users.create_index([("created_at", -1)])
        print("  [OK] Users indexes created")
        
        # Documents Collection
        print("\n[2/4] Creating indexes for 'documents' collection...")
        documents = db.documents
        await documents.create_index("document_id", unique=True)
        await documents.create_index("user_id")
        await documents.create_index("status")
        await documents.create_index("document_type")
        await documents.create_index([("upload_date", -1)])
        await documents.create_index("fraud_probability")
        await documents.create_index("risk_level")
        await documents.create_index([("user_id", 1), ("status", 1)])
        await documents.create_index([("user_id", 1), ("upload_date", -1)])
        print("  [OK] Documents indexes created")
        
        # Verification Results Collection
        print("\n[3/4] Creating indexes for 'verification_results' collection...")
        verification_results = db.verification_results
        await verification_results.create_index("verification_id", unique=True)
        await verification_results.create_index("document_id")
        await verification_results.create_index("user_id")
        await verification_results.create_index("status")
        await verification_results.create_index("final_decision")
        await verification_results.create_index("risk_level")
        await verification_results.create_index([("verification_timestamp", -1)])
        await verification_results.create_index("fraud_probability")
        await verification_results.create_index([("user_id", 1), ("verification_timestamp", -1)])
        await verification_results.create_index([("document_type", 1), ("status", 1)])
        print("  [OK] Verification results indexes created")
        
        # Audit Logs Collection
        print("\n[4/4] Creating indexes for 'audit_logs' collection...")
        audit_logs = db.audit_logs
        await audit_logs.create_index("user_id")
        await audit_logs.create_index("document_id")
        await audit_logs.create_index("action")
        await audit_logs.create_index([("timestamp", -1)])
        await audit_logs.create_index([("user_id", 1), ("timestamp", -1)])
        print("  [OK] Audit logs indexes created")
        
        # List all collections
        print("\n" + "=" * 60)
        print("COLLECTIONS IN DATABASE")
        print("=" * 60)
        collections = await db.list_collection_names()
        for col in collections:
            print(f"  - {col}")
        
        # Show indexes for each collection
        print("\n" + "=" * 60)
        print("INDEXES SUMMARY")
        print("=" * 60)
        
        for collection_name in ['users', 'documents', 'verification_results', 'audit_logs']:
            collection = db[collection_name]
            indexes = await collection.index_information()
            print(f"\n{collection_name}:")
            for idx_name, idx_info in indexes.items():
                print(f"  - {idx_name}: {idx_info.get('key', [])}")
        
        print("\n" + "=" * 60)
        print("[SUCCESS] MONGODB INITIALIZATION COMPLETE")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
    finally:
        client.close()

if __name__ == "__main__":
    asyncio.run(create_indexes())
