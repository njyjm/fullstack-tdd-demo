"""
测试用户信息更新功能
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


def test_update_user_profile_success():
    """测试成功更新用户资料"""
    # 先注册一个用户
    register_response = client.post(
        "/api/users/register",
        json={
            "username": "originaluser",
            "email": "update@example.com",
            "password": "OriginalPass123!",
        },
    )
    user_id = register_response.json()["user_id"]

    # 更新用户资料
    update_response = client.put(
        f"/api/users/{user_id}",
        json={"username": "updateduser", "email": "updated@example.com"},
    )

    assert update_response.status_code == 200
    assert update_response.json()["message"] == "User profile updated successfully"
    assert update_response.json()["user"]["username"] == "updateduser"
    assert update_response.json()["user"]["email"] == "updated@example.com"


def test_update_user_profile_partial():
    """测试部分更新用户资料"""
    # 先注册一个用户
    register_response = client.post(
        "/api/users/register",
        json={
            "username": "partialuser",
            "email": "partial@example.com",
            "password": "PartialPass123!",
        },
    )
    user_id = register_response.json()["user_id"]

    # 只更新用户名，不更新邮箱
    update_response = client.put(
        f"/api/users/{user_id}", json={"username": "newpartialuser"}
    )

    assert update_response.status_code == 200
    assert update_response.json()["message"] == "User profile updated successfully"
    assert update_response.json()["user"]["username"] == "newpartialuser"
    # 邮箱应该保持不变
    assert update_response.json()["user"]["email"] == "partial@example.com"


def test_update_user_nonexistent():
    """测试更新不存在的用户"""
    update_response = client.put(
        "/api/users/nonexistent_user", json={"username": "newuser"}
    )

    assert update_response.status_code == 404
    assert "not found" in update_response.json()["detail"].lower()


def test_update_user_invalid_username():
    """测试更新无效用户名"""
    # 先注册一个用户
    register_response = client.post(
        "/api/users/register",
        json={
            "username": "validuser",
            "email": "valid@example.com",
            "password": "ValidPass123!",
        },
    )
    user_id = register_response.json()["user_id"]

    # 尝试使用无效用户名更新
    update_response = client.put(f"/api/users/{user_id}", json={"username": "ab"})  # 太短

    assert update_response.status_code == 422


def test_update_user_invalid_email():
    """测试更新无效邮箱"""
    # 先注册一个用户
    register_response = client.post(
        "/api/users/register",
        json={
            "username": "emailuser",
            "email": "email@example.com",
            "password": "EmailPass123!",
        },
    )
    user_id = register_response.json()["user_id"]

    # 尝试使用无效邮箱更新
    update_response = client.put(
        f"/api/users/{user_id}", json={"email": "invalid-email"}
    )

    assert update_response.status_code == 422


def test_update_user_duplicate_email():
    """测试更新为已存在的邮箱"""
    # 注册两个用户
    client.post(
        "/api/users/register",
        json={
            "username": "user1",
            "email": "original1@example.com",
            "password": "Pass123!",
        },
    )

    client.post(
        "/api/users/register",
        json={
            "username": "user2",
            "email": "original2@example.com",
            "password": "Pass123!",
        },
    )

    # 获取第二个用户的ID
    # 直接使用已知的邮箱查找用户（因为我们没有用户列表API）
    for user_data in registered_users.values():
        if user_data["email"] == "original2@example.com":
            user2_id = user_data["user_id"]
            break

    # 尝试将第二个用户的邮箱更新为第一个用户的邮箱
    update_response = client.put(
        f"/api/users/{user2_id}", json={"email": "original1@example.com"}
    )

    assert update_response.status_code == 400
    assert "already registered" in update_response.json()["detail"].lower()


def test_update_user_password():
    """测试更新用户密码"""
    # 先注册一个用户
    register_response = client.post(
        "/api/users/register",
        json={
            "username": "passworduser",
            "email": "password@example.com",
            "password": "OldPass123!",
        },
    )
    user_id = register_response.json()["user_id"]

    # 更新密码
    update_response = client.put(
        f"/api/users/{user_id}", json={"password": "NewPass123!"}
    )

    assert update_response.status_code == 200
    assert update_response.json()["message"] == "User profile updated successfully"

    # 验证新密码可以用于登录
    login_response = client.post(
        "/api/users/login",
        json={"email": "password@example.com", "password": "NewPass123!"},
    )

    assert login_response.status_code == 200
    assert "access_token" in login_response.json()


def test_update_user_weak_password():
    """测试更新弱密码"""
    # 先注册一个用户
    register_response = client.post(
        "/api/users/register",
        json={
            "username": "weakpassuser",
            "email": "weakpass@example.com",
            "password": "StrongPass123!",
        },
    )
    user_id = register_response.json()["user_id"]

    # 尝试更新为弱密码
    update_response = client.put(f"/api/users/{user_id}", json={"password": "123"})

    assert update_response.status_code == 422
