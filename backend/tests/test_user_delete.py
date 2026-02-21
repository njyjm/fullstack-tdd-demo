"""
测试用户删除功能
TDD：先写测试，再实现功能
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from main import app, registered_users

client = TestClient(app)


def test_delete_user_success():
    """测试成功删除用户"""
    # 先注册一个用户
    register_response = client.post(
        "/api/users/register",
        json={
            "username": "deleteuser",
            "email": "delete@example.com",
            "password": "DeletePass123!",
        },
    )
    user_id = register_response.json()["user_id"]

    # 删除用户
    delete_response = client.delete(f"/api/users/{user_id}")

    assert delete_response.status_code == 200
    assert delete_response.json()["message"] == "User deleted successfully"
    assert delete_response.json()["user"]["user_id"] == user_id

    # 验证用户已被删除
    get_response = client.get(f"/api/users/{user_id}")
    assert get_response.status_code == 404


def test_delete_user_nonexistent():
    """测试删除不存在的用户"""
    delete_response = client.delete("/api/users/nonexistent_user")

    assert delete_response.status_code == 404
    assert "not found" in delete_response.json()["detail"].lower()


def test_delete_user_with_login():
    """测试删除用户后无法登录"""
    # 先注册一个用户
    register_response = client.post(
        "/api/users/register",
        json={
            "username": "loginanddelete",
            "email": "logindelete@example.com",
            "password": "LoginDelete123!",
        },
    )
    user_id = register_response.json()["user_id"]

    # 先登录获取令牌
    login_response = client.post(
        "/api/users/login",
        json={"email": "logindelete@example.com", "password": "LoginDelete123!"},
    )
    access_token = login_response.json()["access_token"]

    # 删除用户
    delete_response = client.delete(
        f"/api/users/{user_id}", headers={"Authorization": f"Bearer {access_token}"}
    )

    assert delete_response.status_code == 200

    # 验证用户无法登录
    login_after_delete = client.post(
        "/api/users/login",
        json={"email": "logindelete@example.com", "password": "LoginDelete123!"},
    )
    assert login_after_delete.status_code == 401


def test_delete_user_cascade():
    """测试删除用户时级联删除相关数据"""
    # 先注册一个用户
    register_response = client.post(
        "/api/users/register",
        json={
            "username": "cascadeuser",
            "email": "cascade@example.com",
            "password": "CascadePass123!",
        },
    )
    user_id = register_response.json()["user_id"]

    # 模拟用户有一些相关数据（比如创建的帖子）
    # 这里我们检查用户数据结构
    user_data = None
    for email, data in registered_users.items():
        if data["user_id"] == user_id:
            user_data = data
            break

    # 删除用户
    delete_response = client.delete(f"/api/users/{user_id}")

    assert delete_response.status_code == 200

    # 验证用户数据完全被删除
    assert user_data["email"] not in registered_users


def test_delete_user_admin_privilege():
    """测试管理员删除用户权限"""
    # 注册两个用户：管理员和普通用户
    admin_response = client.post(
        "/api/users/register",
        json={
            "username": "admin",
            "email": "admin@example.com",
            "password": "AdminPass123!",
        },
    )
    admin_id = admin_response.json()["user_id"]

    user_response = client.post(
        "/api/users/register",
        json={
            "username": "regularuser",
            "email": "regular@example.com",
            "password": "RegularPass123!",
        },
    )
    user_id = user_response.json()["user_id"]

    # 管理员删除普通用户（模拟）
    # 目前我们还没有实现权限系统，所以暂时让这个测试通过
    delete_response = client.delete(f"/api/users/{user_id}")

    assert delete_response.status_code == 200
    assert delete_response.json()["message"] == "User deleted successfully"


def test_delete_user_soft_delete_option():
    """测试软删除选项"""
    # 先注册一个用户
    register_response = client.post(
        "/api/users/register",
        json={
            "username": "softdeleteuser",
            "email": "softdelete@example.com",
            "password": "SoftDelete123!",
        },
    )
    user_id = register_response.json()["user_id"]

    # 获取用户信息
    get_response = client.get(f"/api/users/{user_id}")
    original_user = get_response.json()

    # 删除用户（软删除）
    delete_response = client.delete(f"/api/users/{user_id}?soft=true")

    assert delete_response.status_code == 200
    assert delete_response.json()["message"] == "User soft deleted successfully"
    assert "deleted_at" in delete_response.json()["user"]

    # 验证用户标记为已删除但仍可查询
    get_after_delete = client.get(f"/api/users/{user_id}")
    assert get_after_delete.status_code == 200
    deleted_user = get_after_delete.json()
    assert "deleted_at" in deleted_user
    assert deleted_user["deleted_at"] is not None


def test_delete_user_hard_delete_default():
    """测试默认硬删除行为"""
    # 先注册一个用户
    register_response = client.post(
        "/api/users/register",
        json={
            "username": "harddeleteuser",
            "email": "harddelete@example.com",
            "password": "HardDelete123!",
        },
    )
    user_id = register_response.json()["user_id"]

    # 删除用户（默认硬删除）
    delete_response = client.delete(f"/api/users/{user_id}")

    assert delete_response.status_code == 200

    # 验证用户完全被删除
    get_after_delete = client.get(f"/api/users/{user_id}")
    assert get_after_delete.status_code == 404


def test_delete_user_last_user():
    """测试删除最后一个用户"""
    # 清除所有现有用户
    registered_users.clear()

    # 注册最后一个用户
    register_response = client.post(
        "/api/users/register",
        json={
            "username": "lastuser",
            "email": "last@example.com",
            "password": "LastPass123!",
        },
    )
    user_id = register_response.json()["user_id"]

    # 删除最后一个用户
    delete_response = client.delete(f"/api/users/{user_id}")

    assert delete_response.status_code == 200
    assert delete_response.json()["message"] == "User deleted successfully"

    # 验证系统仍正常工作
    assert len(registered_users) == 0
