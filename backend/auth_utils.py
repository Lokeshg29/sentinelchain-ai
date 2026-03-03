"""
Role-based access control utilities
"""
from fastapi import HTTPException, Header
from typing import Optional, List
from functools import wraps

# Role permission matrix
ROLE_PERMISSIONS = {
    "create_shipment": ["supplier"],
    "accept_shipment": ["distributor"],
    "reject_shipment": ["distributor"],
    "update_status": ["carrier"],
    "report_incident": ["carrier", "supplier"],
    "view_all_shipments": ["admin"],
    "view_blockchain": ["admin", "auditor"],
    "manage_actors": ["admin"]
}


def check_permission(operation: str, user_role: str) -> bool:
    """
    Check if a role has permission for an operation
    """
    allowed_roles = ROLE_PERMISSIONS.get(operation, [])
    return user_role in allowed_roles


def get_user_role(x_user_role: Optional[str] = Header(None)) -> str:
    """
    Extract user role from header
    For demo purposes, we accept role from header
    In production, this would come from JWT token
    """
    if not x_user_role:
        return "guest"
    return x_user_role.lower()


def require_role(allowed_roles: List[str]):
    """
    Decorator to require specific roles for an endpoint
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, x_user_role: Optional[str] = Header(None), **kwargs):
            user_role = get_user_role(x_user_role)
            
            if user_role not in allowed_roles:
                raise HTTPException(
                    status_code=403,
                    detail=f"Access denied. Required roles: {', '.join(allowed_roles)}"
                )
            
            return await func(*args, x_user_role=x_user_role, **kwargs)
        return wrapper
    return decorator


def require_permission(operation: str):
    """
    Decorator to require permission for an operation
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, x_user_role: Optional[str] = Header(None), **kwargs):
            user_role = get_user_role(x_user_role)
            
            if not check_permission(operation, user_role):
                allowed_roles = ROLE_PERMISSIONS.get(operation, [])
                raise HTTPException(
                    status_code=403,
                    detail=f"Access denied. Operation '{operation}' requires one of: {', '.join(allowed_roles)}"
                )
            
            return await func(*args, x_user_role=x_user_role, **kwargs)
        return wrapper
    return decorator
