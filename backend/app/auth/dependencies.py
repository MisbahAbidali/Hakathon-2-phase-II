"""JWT validation dependency for FastAPI endpoints.

Extracts and validates JWT tokens, returning authenticated user ID.
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from app.config import config


security = HTTPBearer()


async def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> str:
    """Extract and validate user ID from JWT token.

    Args:
        credentials: HTTP Authorization credentials with Bearer token.

    Returns:
        str: Authenticated user ID from JWT token.

    Raises:
        HTTPException: 401 if token is missing, expired, or invalid.
    """
    try:
        token = credentials.credentials
        
        # Decode and verify JWT token
        payload = jwt.decode(
            token,
            config.BETTER_AUTH_SECRET,
            algorithms=[config.JWT_ALGORITHM]
        )
        
        # Extract user ID from token (try both 'sub' and 'user_id' claims)
        user_id = payload.get("sub") or payload.get("user_id")
        
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing user claim"
            )
        
        return user_id
    
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired"
        )
    
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
