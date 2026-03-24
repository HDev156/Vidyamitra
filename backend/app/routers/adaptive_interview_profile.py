"""
API Router for Adaptive Interview Profile Management
"""
from fastapi import APIRouter, HTTPException, Depends, status
from typing import Dict, Any
import logging

from app.models.adaptive_interview import (
    InterviewProfile,
    ProfileCreateRequest
)
from app.services.profile_service import profile_service
from app.services.auth_service_mongo import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/adaptive-interview/profile",
    tags=["Adaptive Interview - Profile"]
)


@router.post("", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
async def create_profile(
    profile_data: ProfileCreateRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Create or update interview profile for the current user
    
    - **desired_role**: Target job role (e.g., "Software Engineer")
    - **skills**: List of skills with proficiency levels
    - **years_of_experience**: Total years of experience (0-50)
    - **interview_focus**: Areas to focus on (Conceptual, Coding, Problem-solving, System design)
    
    Note: System design is only available for users with at least one Advanced skill
    """
    try:
        user_id = current_user["id"]
        
        # Check if profile already exists
        existing_profile = await profile_service.get_profile(user_id)
        
        if existing_profile:
            # Update existing profile
            update_data = profile_data.dict()
            updated_profile = await profile_service.update_profile(
                profile_id=existing_profile.id,
                user_id=user_id,
                update_data=update_data
            )
            
            return {
                "profile_id": updated_profile.id,
                "message": "Profile updated successfully",
                "profile": updated_profile.dict()
            }
        else:
            # Create new profile
            new_profile = await profile_service.create_profile(
                user_id=user_id,
                profile_data=profile_data
            )
            
            return {
                "profile_id": new_profile.id,
                "message": "Profile created successfully",
                "profile": new_profile.dict()
            }
    
    except ValueError as e:
        logger.warning(f"Profile validation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to create/update profile: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create/update profile"
        )


@router.get("/me", response_model=InterviewProfile)
async def get_my_profile(
    current_user: dict = Depends(get_current_user)
):
    """
    Get interview profile for the current user
    """
    try:
        user_id = current_user["id"]
        profile = await profile_service.get_profile(user_id)
        
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found. Please create a profile first."
            )
        
        return profile
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get profile: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve profile"
        )


@router.get("/{user_id}", response_model=InterviewProfile)
async def get_user_profile(
    user_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get interview profile for a specific user
    
    Note: Users can only access their own profiles
    """
    try:
        # Verify user can only access their own profile
        if current_user["id"] != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only access your own profile"
            )
        
        profile = await profile_service.get_profile(user_id)
        
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found"
            )
        
        return profile
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get profile for user {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve profile"
        )


@router.put("/{profile_id}", response_model=InterviewProfile)
async def update_profile(
    profile_id: str,
    update_data: ProfileCreateRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Update an existing interview profile
    
    All fields from ProfileCreateRequest can be updated
    """
    try:
        user_id = current_user["id"]
        
        updated_profile = await profile_service.update_profile(
            profile_id=profile_id,
            user_id=user_id,
            update_data=update_data.dict()
        )
        
        if not updated_profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found"
            )
        
        return updated_profile
    
    except ValueError as e:
        logger.warning(f"Profile update validation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except PermissionError as e:
        logger.warning(f"Profile update permission denied: {e}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update profile {profile_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update profile"
        )


@router.delete("/{profile_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_profile(
    profile_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Delete an interview profile
    
    Note: This will also invalidate any active interview sessions
    """
    try:
        user_id = current_user["id"]
        
        deleted = await profile_service.delete_profile(
            profile_id=profile_id,
            user_id=user_id
        )
        
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found"
            )
        
        return None
    
    except PermissionError as e:
        logger.warning(f"Profile deletion permission denied: {e}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete profile {profile_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete profile"
        )
