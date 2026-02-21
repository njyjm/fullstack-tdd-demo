"""
测试用户列表功能
TDD：先写测试，再实现功能
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os
import time

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from main import app, registered_users

client = TestClient(app)


def test_get_users_list_basic():
    """测试获取基本用户列表"""
    # 清空现有用户
    registered_users.clear()
    
    # 注册几个测试用户
    users_data = [
        {"username": "alice", "email": "alice@example.com", "password": "AlicePass123!"},
        {"username": "bob", "email": "bob@example.com", "password": "BobPass123!"},
        {"username": "charlie", "email": "charlie@example.com", "password": "CharliePass123!"}
    ]
    
    user_ids = []
    for user_data in users_data:
        response = client.post("/api/users/register", json=user_data)
        user_ids.append(response.json()["user_id"])
    
    # 获取用户列表
    list_response = client.get("/api/users")
    
    assert list_response.status_code == 200
    data = list_response.json()
    
    # 验证响应结构
    assert "users" in data
    assert "total" in data
    assert "page" in data
    assert "per_page" in data
    assert "total_pages" in data
    
    # 验证数据内容
    assert data["total"] == 3
    assert data["page"] == 1
    assert data["per_page"] == 10  # 默认每页10个
    assert data["total_pages"] == 1
    
    # 验证用户列表
    assert len(data["users"]) == 3
    usernames = [user["username"] for user in data["users"]]
    assert "alice" in usernames
    assert "bob" in usernames
    assert "charlie" in usernames


def test_get_users_list_pagination():
    """测试用户列表分页"""
    # 清空现有用户
    registered_users.clear()
    
    # 注册12个用户（超过默认每页10个）
    for i in range(12):
        user_data = {
            "username": f"user{i+1}",
            "email": f"user{i+1}@example.com",
            "password": f"Pass{i+1}123!"
        }
        response = client.post("/api/users/register", json=user_data)
    
    # 获取第一页
    page1_response = client.get("/api/users?page=1&per_page=5")
    page1_data = page1_response.json()
    
    assert page1_data["page"] == 1
    assert page1_data["per_page"] == 5
    assert page1_data["total"] == 12
    assert page1_data["total_pages"] == 3  # 12/5 = 3页
    assert len(page1_data["users"]) == 5
    
    # 获取第二页
    page2_response = client.get("/api/users?page=2&per_page=5")
    page2_data = page2_response.json()
    
    assert page2_data["page"] == 2
    assert len(page2_data["users"]) == 5
    
    # 获取第三页（最后一页）
    page3_response = client.get("/api/users?page=3&per_page=5")
    page3_data = page3_response.json()
    
    assert page3_data["page"] == 3
    assert len(page3_data["users"]) == 2  # 只剩2个用户
    
    # 测试超出范围的页码
    page99_response = client.get("/api/users?page=99&per_page=5")
    assert page99_response.status_code == 200
    assert len(page99_response.json()["users"]) == 0


def test_get_users_list_search():
    """测试用户列表搜索"""
    # 清空现有用户
    registered_users.clear()
    
    # 注册测试用户
    users_data = [
        {"username": "john_doe", "email": "john@example.com", "password": "JohnPass123!"},
        {"username": "jane_smith", "email": "jane@example.com", "password": "JanePass123!"},
        {"username": "bob_wilson", "email": "bob@example.com", "password": "BobPass123!"},
        {"username": "alice_johnson", "email": "alice@example.com", "password": "AlicePass123!"}
    ]
    
    for user_data in users_data:
        client.post("/api/users/register", json=user_data)
    
    # 按用户名搜索
    search_response = client.get("/api/users?search=john")
    search_data = search_response.json()
    
    assert search_data["total"] == 2  # john_doe 和 alice_johnson
    usernames = [user["username"] for user in search_data["users"]]
    assert "john_doe" in usernames
    assert "alice_johnson" in usernames
    
    # 按邮箱搜索
    email_search = client.get("/api/users?search=jane@example.com")
    email_data = email_search.json()
    
    assert email_data["total"] == 1
    assert email_data["users"][0]["username"] == "jane_smith"


def test_get_users_list_filter():
    """测试用户列表过滤"""
    # 清空现有用户
    registered_users.clear()
    
    # 注册测试用户
    users_data = [
        {"username": "admin1", "email": "admin@example.com", "password": "AdminPass123!"},
        {"username": "user1", "email": "user@example.com", "password": "UserPass123!"},
        {"username": "moderator1", "email": "mod@example.com", "password": "ModeratorPass123!"}
    ]
    
    for user_data in users_data:
        client.post("/api/users/register", json=user_data)
    
    # 测试按用户名前缀过滤
    filter_response = client.get("/api/users?filter_username=user")
    filter_data = filter_response.json()
    
    assert filter_data["total"] == 1
    assert filter_data["users"][0]["username"] == "user1"


def test_get_users_list_sorting():
    """测试用户列表排序"""
    # 清空现有用户
    registered_users.clear()
    
    # 按特定顺序注册用户
    users_data = [
        {"username": "charlie", "email": "charlie@example.com", "password": "CharliePass123!"},
        {"username": "alice", "email": "alice@example.com", "password": "AlicePass123!"},
        {"username": "bob", "email": "bob@example.com", "password": "BobPass123!"}
    ]
    
    user_ids = []
    for user_data in users_data:
        response = client.post("/api/users/register", json=user_data)
        user_ids.append(response.json()["user_id"])
    
    # 按用户名升序排序
    sort_response = client.get("/api/users?sort=username&order=asc")
    sort_data = sort_response.json()
    
    usernames = [user["username"] for user in sort_data["users"]]
    assert usernames == ["alice", "bob", "charlie"]
    
    # 按用户名降序排序
    sort_desc_response = client.get("/api/users?sort=username&order=desc")
    sort_desc_data = sort_desc_response.json()
    
    usernames_desc = [user["username"] for user in sort_desc_data["users"]]
    assert usernames_desc == ["charlie", "bob", "alice"]


def test_get_users_list_empty():
    """测试空用户列表"""
    # 清空所有用户
    registered_users.clear()
    
    # 获取空列表
    empty_response = client.get("/api/users")
    
    assert empty_response.status_code == 200
    data = empty_response.json()
    
    assert data["total"] == 0
    assert data["users"] == []
    assert data["page"] == 1
    assert data["per_page"] == 10
    assert data["total_pages"] == 0


def test_get_users_list_invalid_params():
    """测试无效参数处理"""
    # 注册一个用户
    client.post("/api/users/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "TestPass123!"
    })
    
    # 测试无效的页码 - FastAPI会返回422错误
    invalid_page = client.get("/api/users?page=0")
    # 这里我们测试FastAPI的参数验证行为
    assert invalid_page.status_code == 422  # 参数验证错误
    
    # 测试无效的每页数量 - FastAPI会返回422错误  
    invalid_per_page = client.get("/api/users?per_page=0")
    assert invalid_per_page.status_code == 422  # 参数验证错误
    
    # 测试无效的排序顺序 - FastAPI会返回422错误
    invalid_order = client.get("/api/users?order=invalid")
    assert invalid_order.status_code == 422  # 参数验证错误


def test_get_users_list_performance():
    """测试用户列表性能"""
    # 清空现有用户
    registered_users.clear()
    
    # 注册大量用户（50个）
    for i in range(50):
        user_data = {
            "username": f"perfuser{i+1}",
            "email": f"perfuser{i+1}@example.com",
            "password": f"Pass{i+1}123!"
        }
        client.post("/api/users/register", json=user_data)
    
    # 测试分页查询性能
    import time
    start_time = time.time()
    
    response = client.get("/api/users?page=1&per_page=10")
    
    end_time = time.time()
    response_time = end_time - start_time
    
    # 验证响应时间在合理范围内（<1秒）
    assert response_time < 1.0
    assert response.status_code == 200
    
    # 验证数据正确性
    data = response.json()
    assert data["total"] == 50
    assert len(data["users"]) == 10