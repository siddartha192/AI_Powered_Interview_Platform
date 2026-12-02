from fastapi import APIRouter

from app.schemas.user import(
    UserLogin,
    UserRegister,
    UserResponse,
    LoginResponse
)

from app.services.auth_service import(
    register_user,
    login_user
)

from app.utils.security import create_access_token

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=201
)
def register(user : UserRegister):
    return register_user(user)

@router.post(
    "/login",
    response_model=LoginResponse
)
def login(user : UserLogin):
    authenticated_user = login_user(user)

    access_token = create_access_token({
        "sub" : authenticated_user['_id'],
        "role" : authenticated_user["role"]
    })

    return {
        "message": "Login Successfull",
        "access_token": access_token,
        "token_type": "bearer",
        "user": authenticated_user
    }