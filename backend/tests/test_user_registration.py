"""
TDD示例：先写测试，再实现功能
测试用户注册功能
"""

import pytest
import sys
import os
from fastapi.testclient import TestClient

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from main import app

client = TestClient(app)


def test_user_registration_success():
    """测试用户注册成功的情况"""
    response = client.post(
        "/api/users/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "SecurePass123!",
        },
    )
    assert response.status_code == 201
    assert response.json()["message"] == "User registered successfully"
    assert "user_id" in response.json()


def test_user_registration_duplicate_email():
    """测试重复邮箱注册"""
    # 先注册一个用户
    client.post(
        "/api/users/register",
        json={
            "username": "user1",
            "email": "duplicate@example.com",
            "password": "SecurePass123!",
        },
    )

    # 尝试用相同邮箱注册另一个用户
    response = client.post(
        "/api/users/register",
        json={
            "username": "user2",
            "email": "duplicate@example.com",
            "password": "SecurePass123!",
        },
    )
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]


def test_user_registration_weak_password():
    """测试弱密码验证"""
    response = client.post(
        "/api/users/register",
        json={
            "username": "testuser",
            "email": "weakpass@example.com",
            "password": "123",
        },
    )
    # FastAPI返回422 (Unprocessable Entity) 当数据验证失败时
    assert response.status_code == 422
    detail = response.json()["detail"]
    # 检查验证错误消息
    assert any("password" in err.get("loc", []) for err in detail)


def test_user_registration_invalid_email():
    """测试无效邮箱格式"""
    response = client.post(
        "/api/users/register",
        json={
            "username": "testuser",
            "email": "invalid-email",
            "password": "SecurePass123!",
        },
    )
    # FastAPI返回422 (Unprocessable Entity) 当数据验证失败时
    assert response.status_code == 422
    detail = response.json()["detail"]
    # 检查验证错误消息
    assert any("email" in err.get("loc", []) for err in detail)
