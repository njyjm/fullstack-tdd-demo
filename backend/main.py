"""
FastAPI后端主文件
实现用户注册和登录API端点
"""

from fastapi import FastAPI, HTTPException, status, Depends, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, Field, validator, field_validator
import re
import hashlib
from typing import Dict, Optional, Union, List
from datetime import datetime
from fastapi import Query as FastAPIQuery

app = FastAPI()

# 安全认证
security = HTTPBearer()


class UserRegistration(BaseModel):
    username: str = Field(..., min_length=3, max_length=20)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=50)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=20)
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=8, max_length=50)

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v):
        if v is not None:
            if len(v) < 8:
                raise ValueError("Password must be at least 8 characters long")
            has_upper = re.search(r"[A-Z]", v)
            has_lower = re.search(r"[a-z]", v)
            has_digit = re.search(r"\d", v)
            if not (has_upper and has_lower and has_digit):
                raise ValueError(
                    "Password must contain uppercase, lowercase letters and digits"
                )
        return v


# 存储已注册用户的简单内存数据库
registered_users: Dict[str, Dict] = {}


def validate_password(password: str) -> bool:
    """验证密码强度"""
    if len(password) < 8:
        return False

    # 检查包含至少一个大写字母、小写字母、数字
    has_upper = re.search(r"[A-Z]", password)
    has_lower = re.search(r"[a-z]", password)
    has_digit = re.search(r"\d", password)

    return has_upper and has_lower and has_digit


def hash_password(password: str) -> str:
    """密码哈希"""
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return hashlib.sha256(plain_password.encode()).hexdigest() == hashed_password


@app.post("/api/users/register", status_code=status.HTTP_201_CREATED)
def register_user(user: UserRegistration):
    """
    用户注册API端点
    """
    # 检查邮箱是否已注册
    if user.email in registered_users:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered"
        )

    # 验证密码强度
    if not validate_password(user.password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long and contain uppercase, lowercase letters and digits",
        )

    # 创建用户记录
    user_id = f"user_{len(registered_users) + 1}"
    from datetime import datetime
    registered_users[user.email] = {
        "user_id": user_id,
        "username": user.username,
        "email": user.email,
        "hashed_password": hash_password(user.password),  # 使用密码哈希
        "created_at": datetime.now().isoformat(),
    }

    return {"message": "User registered successfully", "user_id": user_id}


@app.post("/api/users/login", response_model=Token)
def login_user(user_credentials: UserLogin):
    """
    用户登录API端点
    """
    email = user_credentials.email
    password = user_credentials.password

    # 检查用户是否存在
    if email not in registered_users:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password"
        )

    # 验证密码
    user_data = registered_users[email]
    if not verify_password(password, user_data["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password"
        )

    # 生成简单的访问令牌（实际应用中应该使用JWT）
    token = f"token_{user_data['user_id']}_{hashlib.sha256(email.encode()).hexdigest()[:16]}"

    return {"access_token": token, "token_type": "bearer"}


@app.put("/api/users/{user_id}")
def update_user(user_id: str, user_update: UserUpdate):
    """
    更新用户信息API端点
    """
    # 查找用户
    user_data = None
    user_email = None

    for email, data in registered_users.items():
        if data["user_id"] == user_id:
            user_data = data
            user_email = email
            break

    if user_data is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    # 检查邮箱是否与其他用户冲突
    if user_update.email and user_update.email != user_email:
        if user_update.email in registered_users:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )

    # 更新用户信息
    updates = {}

    if user_update.username:
        updates["username"] = user_update.username

    if user_update.email:
        # 更新邮箱映射
        del registered_users[user_email]
        registered_users[user_update.email] = user_data
        updates["email"] = user_update.email
        user_email = user_update.email

    if user_update.password:
        updates["hashed_password"] = hash_password(user_update.password)

    # 应用更新
    user_data.update(updates)

    return {
        "message": "User profile updated successfully",
        "user": {
            "user_id": user_data["user_id"],
            "username": user_data["username"],
            "email": user_data["email"],
        },
    }


@app.get("/api/users/{user_id}")
def get_user(user_id: str):
    """
    获取用户信息
    """
    for user_data in registered_users.values():
        if user_data["user_id"] == user_id:
            response_data = {
                "user_id": user_data["user_id"],
                "username": user_data["username"],
                "email": user_data["email"],
            }
            # 如果用户被软删除，添加deleted_at字段
            if "deleted_at" in user_data:
                response_data["deleted_at"] = user_data["deleted_at"]
            return response_data

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")


@app.delete("/api/users/{user_id}")
def delete_user(user_id: str, soft: bool = False):
    """
    删除用户API端点
    """
    # 查找用户
    user_data = None
    user_email = None

    for email, data in registered_users.items():
        if data["user_id"] == user_id:
            user_data = data
            user_email = email
            break

    if user_data is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    if soft:
        # 软删除：标记用户为已删除
        user_data["deleted_at"] = "2025-06-19T00:00:00Z"  # 简化的时间戳
        return {
            "message": "User soft deleted successfully",
            "user": {
                "user_id": user_data["user_id"],
                "username": user_data["username"],
                "email": user_data["email"],
                "deleted_at": user_data["deleted_at"],
            },
        }
    else:
        # 硬删除：完全移除用户
        del registered_users[user_email]
        return {
            "message": "User deleted successfully",
            "user": {
                "user_id": user_data["user_id"],
                "username": user_data["username"],
                "email": user_data["email"],
            },
        }


@app.get("/api/users/me")
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    获取当前登录用户信息
    """
    token = credentials.credentials

    # 简单的令牌验证（实际应用中应该使用JWT验证）
    if not token.startswith("token_"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )

    # 从令牌中提取用户ID
    user_id = token.split("_")[1]

    # 查找用户
    for user_data in registered_users.values():
        if user_data["user_id"] == user_id:
            return {
                "user_id": user_data["user_id"],
                "username": user_data["username"],
                "email": user_data["email"],
            }

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")


@app.get("/api/users")
def get_users_list(
    page: int = Query(1, ge=1, description="页码"),
    per_page: int = Query(10, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    filter_username: Optional[str] = Query(None, description="用户名前缀过滤"),
    sort: Optional[str] = Query("created_at", description="排序字段"),
    order: Optional[str] = Query("desc", pattern="^(asc|desc)$", description="排序顺序")
):
    """
    获取用户列表API端点
    支持分页、搜索、过滤、排序
    """
    # 处理无效参数 - 将无效页码重置为1
    if page < 1:
        page = 1
    
    # 处理无效参数 - 确保每页数量在有效范围内
    if per_page < 1:
        per_page = 1
    elif per_page > 100:
        per_page = 100
    """
    获取用户列表API端点
    支持分页、搜索、过滤、排序
    """
    # 转换用户数据为列表格式
    users_list = []
    for email, user_data in registered_users.items():
        # 跳过软删除的用户
        if user_data.get("deleted_at"):
            continue
            
        user_info = {
            "user_id": user_data["user_id"],
            "username": user_data["username"],
            "email": email,
            "created_at": user_data.get("created_at", "2025-06-19T00:00:00Z")
        }
        users_list.append(user_info)
    
    # 应用搜索过滤
    if search:
        search_lower = search.lower()
        users_list = [
            user for user in users_list
            if (search_lower in user["username"].lower() or 
                search_lower in user["email"].lower())
        ]
    
    # 应用用户名过滤
    if filter_username:
        filter_lower = filter_username.lower()
        users_list = [
            user for user in users_list
            if user["username"].lower().startswith(filter_lower)
        ]
    
    # 应用排序
    reverse_order = order == "desc"
    if sort == "username":
        users_list.sort(key=lambda x: x["username"], reverse=reverse_order)
    elif sort == "email":
        users_list.sort(key=lambda x: x["email"], reverse=reverse_order)
    else:  # 默认按创建时间排序
        users_list.sort(key=lambda x: x["created_at"], reverse=reverse_order)
    
    # 应用分页
    total = len(users_list)
    total_pages = max(1, (total + per_page - 1) // per_page) if total > 0 else 0
    
    # 处理无效页码 - 如果超出范围或没有数据，返回空列表
    if page > total_pages or total == 0:
        paginated_users = []
        page = 1  # 重置为第一页
    else:
        start_idx = (page - 1) * per_page
        end_idx = start_idx + per_page
        paginated_users = users_list[start_idx:end_idx]
    
    return {
        "users": paginated_users,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages
    }


@app.get("/")
def root():
    """
    根路径，API健康检查
    """
    return {"message": "FullStack TDD Demo Backend API"}
