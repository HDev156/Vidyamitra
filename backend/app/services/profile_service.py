"""
Profile Service for Adaptive Interview System

Manages interview profiles including creation, retrieval, and updates.
"""
from typing import Optional
from datetime import datetime
from bson import ObjectId
import logging

from app.models.adaptive_interview import (
    InterviewProfile,
    ProfileCreateRequest,
    SkillLevel
)
from core.database import get_database

logger = logging.getLogger(__name__)


class ProfileService:
    """Service for managing interview profiles"""
    
    def __init__(self):
        self.collection_name = "interview_profiles"
    
    @property
    def collection(self):
        """Get profiles collection"""
        db = get_database()
        if db is None:
            raise RuntimeError("Database not connected")
        return db[self.collection_name]
    
    async def create_profile(
        self,
        user_id: str,
        profile_data: ProfileCreateRequest
    ) -> InterviewProfile:
        """
        Create a new interview profile for a user
        
        Args:
            user_id: User ID
            profile_data: Profile creation data
            
        Returns:
            Created InterviewProfile
            
        Raises:
            ValueError: If validation fails
            RuntimeError: If database operation fails
        """
        try:
            # Check if profile already exists
            existing = await self.get_profile(user_id)
            if existing:
                raise ValueError(f"Profile already exists for user {user_id}")
            
            # Validate skills
            if not profile_data.skills:
                raise ValueError("At least one skill is required")
            
            # Validate interview focus matches skill levels
            self._validate_interview_focus(
                profile_data.interview_focus,
                profile_data.skills
            )
            
            # Create profile document
            now = datetime.utcnow()
            profile_dict = {
                "user_id": user_id,
                "desired_role": profile_data.desired_role,
                "skills": [skill.dict() for skill in profile_data.skills],
                "years_of_experience": profile_data.years_of_experience,
                "interview_focus": profile_data.interview_focus,
                "created_at": now,
                "updated_at": now
            }
            
            # Insert into database
            result = await self.collection.insert_one(profile_dict)
            
            # Retrieve and return created profile
            profile_dict["id"] = str(result.inserted_id)
            profile_dict["_id"] = result.inserted_id
            
            logger.info(f"Created interview profile for user {user_id}")
            
            return InterviewProfile(**profile_dict)
            
        except ValueError as e:
            logger.warning(f"Profile validation failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to create profile: {e}")
            raise RuntimeError(f"Failed to create profile: {e}")
    
    async def get_profile(self, user_id: str) -> Optional[InterviewProfile]:
        """
        Get interview profile for a user
        
        Args:
            user_id: User ID
            
        Returns:
            InterviewProfile if found, None otherwise
        """
        try:
            profile_doc = await self.collection.find_one({"user_id": user_id})
            
            if not profile_doc:
                return None
            
            # Convert ObjectId to string
            profile_doc["id"] = str(profile_doc["_id"])
            
            return InterviewProfile(**profile_doc)
            
        except Exception as e:
            logger.error(f"Failed to get profile for user {user_id}: {e}")
            return None
    
    async def get_profile_by_id(self, profile_id: str) -> Optional[InterviewProfile]:
        """
        Get interview profile by profile ID
        
        Args:
            profile_id: Profile ID
            
        Returns:
            InterviewProfile if found, None otherwise
        """
        try:
            if not ObjectId.is_valid(profile_id):
                return None
            
            profile_doc = await self.collection.find_one({"_id": ObjectId(profile_id)})
            
            if not profile_doc:
                return None
            
            profile_doc["id"] = str(profile_doc["_id"])
            
            return InterviewProfile(**profile_doc)
            
        except Exception as e:
            logger.error(f"Failed to get profile {profile_id}: {e}")
            return None
    
    async def update_profile(
        self,
        profile_id: str,
        user_id: str,
        update_data: dict
    ) -> Optional[InterviewProfile]:
        """
        Update an existing interview profile
        
        Args:
            profile_id: Profile ID
            user_id: User ID (for ownership verification)
            update_data: Fields to update
            
        Returns:
            Updated InterviewProfile if successful, None otherwise
            
        Raises:
            ValueError: If validation fails
            PermissionError: If user doesn't own the profile
        """
        try:
            # Verify profile exists and belongs to user
            existing = await self.get_profile_by_id(profile_id)
            if not existing:
                raise ValueError(f"Profile {profile_id} not found")
            
            if existing.user_id != user_id:
                raise PermissionError("User does not own this profile")
            
            # Validate update data
            if "skills" in update_data:
                if not update_data["skills"]:
                    raise ValueError("At least one skill is required")
                
                # Validate interview focus if provided
                if "interview_focus" in update_data:
                    skills = [SkillLevel(**s) for s in update_data["skills"]]
                    self._validate_interview_focus(
                        update_data["interview_focus"],
                        skills
                    )
            
            # Add updated_at timestamp
            update_data["updated_at"] = datetime.utcnow()
            
            # Update in database
            result = await self.collection.update_one(
                {"_id": ObjectId(profile_id)},
                {"$set": update_data}
            )
            
            if result.modified_count == 0:
                logger.warning(f"No changes made to profile {profile_id}")
            
            # Retrieve and return updated profile
            return await self.get_profile_by_id(profile_id)
            
        except (ValueError, PermissionError) as e:
            logger.warning(f"Profile update failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to update profile {profile_id}: {e}")
            raise RuntimeError(f"Failed to update profile: {e}")
    
    async def delete_profile(self, profile_id: str, user_id: str) -> bool:
        """
        Delete an interview profile
        
        Args:
            profile_id: Profile ID
            user_id: User ID (for ownership verification)
            
        Returns:
            True if deleted, False otherwise
            
        Raises:
            PermissionError: If user doesn't own the profile
        """
        try:
            # Verify ownership
            existing = await self.get_profile_by_id(profile_id)
            if not existing:
                return False
            
            if existing.user_id != user_id:
                raise PermissionError("User does not own this profile")
            
            # Delete from database
            result = await self.collection.delete_one({"_id": ObjectId(profile_id)})
            
            if result.deleted_count > 0:
                logger.info(f"Deleted profile {profile_id}")
                return True
            
            return False
            
        except PermissionError as e:
            logger.warning(f"Profile deletion failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to delete profile {profile_id}: {e}")
            return False
    
    def _validate_interview_focus(
        self,
        interview_focus: list,
        skills: list
    ) -> None:
        """
        Validate that interview focus matches skill levels
        
        Args:
            interview_focus: List of focus areas
            skills: List of SkillLevel objects
            
        Raises:
            ValueError: If validation fails
        """
        valid_focus = ["Conceptual", "Coding", "Problem-solving", "System design"]
        
        for focus in interview_focus:
            if focus not in valid_focus:
                raise ValueError(f"Invalid interview focus: {focus}")
        
        # System design only for advanced users
        if "System design" in interview_focus:
            has_advanced = any(
                s.level == "Advanced" for s in skills
            )
            if not has_advanced:
                raise ValueError(
                    "System design requires at least one Advanced skill"
                )


# Singleton instance
profile_service = ProfileService()
