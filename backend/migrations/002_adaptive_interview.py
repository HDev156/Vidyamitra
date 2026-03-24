"""
Migration: Adaptive Interview System Collections and Indexes

Creates MongoDB collections and indexes for the adaptive interview system.
"""
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime
import asyncio


async def upgrade(db):
    """
    Create collections and indexes for adaptive interview system
    """
    print("Starting adaptive interview migration...")
    
    # ========================================================================
    # 1. Create interview_profiles collection and indexes
    # ========================================================================
    print("Creating interview_profiles indexes...")
    
    # Unique index on user_id (one profile per user)
    await db.interview_profiles.create_index(
        "user_id",
        unique=True,
        name="idx_user_id_unique"
    )
    
    # Index on skills for filtering
    await db.interview_profiles.create_index(
        "skills.skill",
        name="idx_skills_skill"
    )
    
    # Index on desired_role for analytics
    await db.interview_profiles.create_index(
        "desired_role",
        name="idx_desired_role"
    )
    
    print("✓ interview_profiles indexes created")
    
    # ========================================================================
    # 2. Create interview_sessions collection and indexes
    # ========================================================================
    print("Creating interview_sessions indexes...")
    
    # Compound index on user_id and status for efficient queries
    await db.interview_sessions.create_index(
        [("user_id", 1), ("status", 1)],
        name="idx_user_status"
    )
    
    # TTL index for automatic session expiration (24 hours)
    await db.interview_sessions.create_index(
        "expires_at",
        expireAfterSeconds=0,
        name="idx_expires_at_ttl"
    )
    
    # Index on started_at for sorting
    await db.interview_sessions.create_index(
        [("user_id", 1), ("started_at", -1)],
        name="idx_user_started_at"
    )
    
    # Index on interview_type for analytics
    await db.interview_sessions.create_index(
        "interview_type",
        name="idx_interview_type"
    )
    
    print("✓ interview_sessions indexes created")
    
    # ========================================================================
    # 3. Create performance_reports collection and indexes
    # ========================================================================
    print("Creating performance_reports indexes...")
    
    # Unique index on session_id (one report per session)
    await db.performance_reports.create_index(
        "session_id",
        unique=True,
        name="idx_session_id_unique"
    )
    
    # Compound index on user_id and generated_at for user history
    await db.performance_reports.create_index(
        [("user_id", 1), ("generated_at", -1)],
        name="idx_user_generated_at"
    )
    
    # Index on interview_readiness for analytics
    await db.performance_reports.create_index(
        "interview_readiness",
        name="idx_interview_readiness"
    )
    
    # Index on overall_score for leaderboards/analytics
    await db.performance_reports.create_index(
        "overall_score",
        name="idx_overall_score"
    )
    
    print("✓ performance_reports indexes created")
    
    # ========================================================================
    # 4. Create question_bank collection and indexes
    # ========================================================================
    print("Creating question_bank indexes...")
    
    # Compound index for efficient question selection
    await db.question_bank.create_index(
        [("skill", 1), ("difficulty", 1), ("type", 1)],
        name="idx_skill_difficulty_type"
    )
    
    # Index on usage_count for question rotation
    await db.question_bank.create_index(
        "usage_count",
        name="idx_usage_count"
    )
    
    # Index on avg_score for question quality tracking
    await db.question_bank.create_index(
        "avg_score",
        name="idx_avg_score"
    )
    
    # Index on created_at for question freshness
    await db.question_bank.create_index(
        "created_at",
        name="idx_created_at"
    )
    
    print("✓ question_bank indexes created")
    
    # ========================================================================
    # 5. Verify collections exist
    # ========================================================================
    collections = await db.list_collection_names()
    expected_collections = [
        "interview_profiles",
        "interview_sessions",
        "performance_reports",
        "question_bank"
    ]
    
    for collection in expected_collections:
        if collection in collections:
            print(f"✓ Collection '{collection}' exists")
        else:
            # Create collection explicitly
            await db.create_collection(collection)
            print(f"✓ Collection '{collection}' created")
    
    print("\n✅ Adaptive interview migration completed successfully!")
    return True


async def downgrade(db):
    """
    Rollback: Drop indexes and collections
    """
    print("Rolling back adaptive interview migration...")
    
    collections_to_drop = [
        "interview_profiles",
        "interview_sessions",
        "performance_reports",
        "question_bank"
    ]
    
    for collection in collections_to_drop:
        try:
            await db.drop_collection(collection)
            print(f"✓ Dropped collection: {collection}")
        except Exception as e:
            print(f"⚠ Could not drop collection {collection}: {e}")
    
    print("✅ Rollback completed")
    return True


# ============================================================================
# Migration Runner (for standalone execution)
# ============================================================================

async def run_migration():
    """Run migration standalone"""
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    mongodb_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    database_name = os.getenv("MONGODB_DATABASE", "vidyamitra")
    
    print(f"Connecting to MongoDB: {mongodb_url}")
    print(f"Database: {database_name}")
    
    client = AsyncIOMotorClient(mongodb_url)
    db = client[database_name]
    
    try:
        await upgrade(db)
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        raise
    finally:
        client.close()


if __name__ == "__main__":
    asyncio.run(run_migration())
