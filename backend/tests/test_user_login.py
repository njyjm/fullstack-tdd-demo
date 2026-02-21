"""
测试用户登录功能
TDD：先写测试，再实现功能
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os
import json

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from main import app, registered_users

client = TestClient(app)


def test_user_login_success():
    """测试用户登录成功的情况"""
    # 先注册一个用户
    client.post(
        "/api/users/register",
        json={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "LoginPass123!",
        },
    )

    # 测试登录
    response = client.post(
        "/api/users/login",
        json={"email": "login@example.com", "password": "LoginPass123!"},
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "token_type" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_user_login_invalid_email():
    """测试无效邮箱登录"""
    response = client.post(
        "/api/users/login",
        json={"email": "nonexistent@example.com", "password": "AnyPass123!"},
    )

    assert response.status_code == 401
    assert "invalid" in response.json()["detail"].lower()


def test_user_login_wrong_password():
    """测试错误密码登录"""
    # 先注册一个用户
    client.post(
        "/api/users/register",
        json={
            "username": "wrongpassuser",
            "email": "wrongpass@example.com",
            "password": "CorrectPass123!",
        },
    )

    # 用错误密码登录
    response = client.post(
        "/api/users/login",
        json={"email": "wrongpass@example.com", "password": "WrongPass123!"},
    )

    assert response.status_code == 401
    assert "invalid" in response.json()["detail"].lower()


def test_user_login_missing_credentials():
    """测试缺少凭据登录"""
    # 测试缺少邮箱
    response = client.post("/api/users/login", json={"password": "AnyPass123!"})

    assert response.status_code == 422

    # 测试缺少密码
    response = client.post("/api/users/login", json={"email": "test@example.com"})

    assert response.status_code == 422


def test_user_login_weak_password_for_registration():
    """测试用弱密码注册的用户不能登录"""
    # 先用弱密码注册一个用户（模拟现有数据）
    registered_users["weak@example.com"] = {
        "user_id": "user_123",
        "username": "weakuser",
        "email": "weak@example.com",
        "hashed_password": "hashed_123",  # 弱密码的哈希
    }

    # 尝试用弱密码登录
    response = client.post(
        "/api/users/login", json={"email": "weak@example.com", "password": "123"}
    )

    assert response.status_code == 401
    assert "invalid" in response.json()["detail"].lower()
