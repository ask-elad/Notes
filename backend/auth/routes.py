from fastapi import APIRouter, HTTPException, status, Depends
from auth.schemas import UserRegister, UserLogin, UserResponse, Token
from auth.utils import hash_password, verify_password, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from database.connection import prisma
from shared.exceptions import ConflictException, AuthenticationException
from shared.dependencies import get_current_user
from prisma.errors import UniqueViolationError

router = APIRouter()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(user_data: UserRegister):
    """Register a new user"""
    try:
        # Hash the password
        hashed_password = hash_password(user_data.password)
        
        # Create user in database
        user = await prisma.user.create(
            data={
                "username": user_data.username,
                "passwordHash": hashed_password
            }
        )
        
        return UserResponse(
            id=user.id,
            username=user.username,
            created_at=user.createdAt
        )
    
    except UniqueViolationError:
        raise ConflictException("Username already exists")
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user"
        )

@router.post("/login", response_model=Token)
async def login_user(user_credentials: UserLogin):
    """Login user and return JWT token"""
    # Find user by username
    user = await prisma.user.find_unique(
        where={"username": user_credentials.username}
    )
    
    if not user:
        raise AuthenticationException("Invalid username or password")
    
    # Verify password
    if not verify_password(user_credentials.password, user.passwordHash):
        raise AuthenticationException("Invalid username or password")
    
    # Create access token
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return Token(
        access_token=access_token,
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user=Depends(get_current_user)):
    """Get current user information"""
    return UserResponse(
        id=current_user.id,
        username=current_user.username,
        created_at=current_user.createdAt
    )