from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from auth.utils import verify_token
from database.connection import prisma
from shared.exceptions import AuthenticationException

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Get current authenticated user from JWT token"""
    token = credentials.credentials
    user_id = verify_token(token)
    
    if user_id is None:
        raise AuthenticationException("Invalid or expired token")
    
    # Get user from database
    user = await prisma.user.find_unique(where={"id": user_id})
    if user is None:
        raise AuthenticationException("User not found")
    
    return user