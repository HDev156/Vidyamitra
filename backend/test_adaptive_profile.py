"""
Test script for Adaptive Interview Profile API
"""
import asyncio
import sys
from app.services.profile_service import profile_service
from app.models.adaptive_interview import ProfileCreateRequest, SkillLevel, SkillLevelEnum
from core.database import connect_to_mongo, close_mongo_connection


async def test_profile_service():
    """Test profile service operations"""
    print("🧪 Testing Adaptive Interview Profile Service\n")
    
    # Connect to database
    print("Connecting to MongoDB...")
    await connect_to_mongo()
    print("✓ Connected\n")
    
    try:
        # Test 1: Create profile
        print("Test 1: Create Profile")
        print("-" * 50)
        
        test_user_id = "test_user_adaptive_001"
        
        profile_data = ProfileCreateRequest(
            desired_role="Full Stack Developer",
            skills=[
                SkillLevel(skill="Python", level=SkillLevelEnum.ADVANCED, priority=5),
                SkillLevel(skill="JavaScript", level=SkillLevelEnum.INTERMEDIATE, priority=4),
                SkillLevel(skill="React", level=SkillLevelEnum.INTERMEDIATE, priority=3)
            ],
            years_of_experience=3,
            interview_focus=["Conceptual", "Coding", "Problem-solving"]
        )
        
        # Delete existing profile if any
        existing = await profile_service.get_profile(test_user_id)
        if existing:
            await profile_service.delete_profile(existing.id, test_user_id)
            print(f"Deleted existing profile for {test_user_id}")
        
        profile = await profile_service.create_profile(test_user_id, profile_data)
        print(f"✓ Created profile: {profile.id}")
        print(f"  Role: {profile.desired_role}")
        print(f"  Skills: {len(profile.skills)}")
        print(f"  Experience: {profile.years_of_experience} years")
        print(f"  Focus: {', '.join(profile.interview_focus)}\n")
        
        # Test 2: Get profile
        print("Test 2: Get Profile")
        print("-" * 50)
        
        retrieved = await profile_service.get_profile(test_user_id)
        if retrieved:
            print(f"✓ Retrieved profile: {retrieved.id}")
            print(f"  User ID: {retrieved.user_id}")
            print(f"  Skills: {[s.skill for s in retrieved.skills]}\n")
        else:
            print("✗ Failed to retrieve profile\n")
        
        # Test 3: Update profile
        print("Test 3: Update Profile")
        print("-" * 50)
        
        update_data = {
            "desired_role": "Senior Full Stack Developer",
            "years_of_experience": 5,
            "interview_focus": ["Conceptual", "Coding", "Problem-solving", "System design"]
        }
        
        updated = await profile_service.update_profile(
            profile_id=profile.id,
            user_id=test_user_id,
            update_data=update_data
        )
        
        if updated:
            print(f"✓ Updated profile: {updated.id}")
            print(f"  New role: {updated.desired_role}")
            print(f"  New experience: {updated.years_of_experience} years")
            print(f"  New focus: {', '.join(updated.interview_focus)}\n")
        else:
            print("✗ Failed to update profile\n")
        
        # Test 4: Validation - System design without advanced skill
        print("Test 4: Validation Test")
        print("-" * 50)
        
        invalid_profile_data = ProfileCreateRequest(
            desired_role="Junior Developer",
            skills=[
                SkillLevel(skill="Python", level=SkillLevelEnum.BEGINNER, priority=3)
            ],
            years_of_experience=1,
            interview_focus=["Conceptual", "System design"]  # Should fail
        )
        
        try:
            test_user_id_2 = "test_user_adaptive_002"
            await profile_service.create_profile(test_user_id_2, invalid_profile_data)
            print("✗ Validation failed - should have rejected System design for beginner\n")
        except ValueError as e:
            print(f"✓ Validation passed - correctly rejected: {e}\n")
        
        # Test 5: Delete profile
        print("Test 5: Delete Profile")
        print("-" * 50)
        
        deleted = await profile_service.delete_profile(profile.id, test_user_id)
        if deleted:
            print(f"✓ Deleted profile: {profile.id}\n")
        else:
            print("✗ Failed to delete profile\n")
        
        # Verify deletion
        check = await profile_service.get_profile(test_user_id)
        if check is None:
            print("✓ Verified profile deletion\n")
        else:
            print("✗ Profile still exists after deletion\n")
        
        print("=" * 50)
        print("✅ All tests completed successfully!")
        print("=" * 50)
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    finally:
        # Cleanup
        await close_mongo_connection()
        print("\n✓ Closed database connection")


if __name__ == "__main__":
    asyncio.run(test_profile_service())
