import React, { useState, useEffect } from 'react';

// API服务类
class UserService {
  constructor(baseUrl = 'http://localhost:8000') {
    this.baseUrl = baseUrl;
  }

  async getUsers(params = {}) {
    const queryParams = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null) {
        queryParams.append(key, String(value));
      }
    });

    const response = await fetch(`${this.baseUrl}/api/users?${queryParams}`);
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    return response.json();
  }

  async getUser(userId) {
    const response = await fetch(`${this.baseUrl}/api/users/${userId}`);
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    return response.json();
  }

  async createUser(userData) {
    const response = await fetch(`${this.baseUrl}/api/users/register`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(userData),
    });
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    return response.json();
  }

  async updateUser(userId, userData) {
    const response = await fetch(`${this.baseUrl}/api/users/${userId}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(userData),
    });
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    return response.json();
  }

  async deleteUser(userId, soft = false) {
    const response = await fetch(`${this.baseUrl}/api/users/${userId}?soft=${soft}`, {
      method: 'DELETE',
    });
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    return response.json();
  }

  async login(credentials) {
    const response = await fetch(`${this.baseUrl}/api/users/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(credentials),
    });
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    return response.json();
  }
}

// 用户列表组件
function UserList() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [deletingUserId, setDeletingUserId] = useState(null);

  const apiService = new UserService();

  useEffect(() => {
    fetchUsers();
  }, [currentPage]);

  const fetchUsers = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const params = {
        page: currentPage,
        per_page: 10,
        ...(searchTerm && { search: searchTerm })
      };
      
      const response = await apiService.getUsers(params);
      setUsers(response.users);
      setTotalPages(response.total_pages);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (e) => {
    e.preventDefault();
    setCurrentPage(1);
    fetchUsers();
  };

  const handleDelete = async (userId) => {
    if (!window.confirm('确定要删除这个用户吗？')) {
      return;
    }

    try {
      setDeletingUserId(userId);
      await apiService.deleteUser(userId);
      fetchUsers();
    } catch (err) {
      alert(`删除失败: ${err.message}`);
    } finally {
      setDeletingUserId(null);
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString();
  };

  if (loading) {
    return (
      <div className="loading">
        <h2>加载中...</h2>
      </div>
    );
  }

  if (error) {
    return (
      <div className="error">
        <h2>错误</h2>
        <p>{error}</p>
      </div>
    );
  }

  return (
    <div className="user-list">
      <h1>用户管理</h1>
      
      {/* 搜索栏 */}
      <form onSubmit={handleSearch} className="search-form">
        <input
          type="text"
          placeholder="搜索用户..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
        <button type="submit">搜索</button>
      </form>

      {/* 用户列表 */}
      <div className="users-table">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>用户名</th>
              <th>邮箱</th>
              <th>创建时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            {users.map(user => (
              <tr key={user.user_id}>
                <td>{user.user_id}</td>
                <td>{user.username}</td>
                <td>{user.email}</td>
                <td>{formatDate(user.created_at)}</td>
                <td>
                  <button 
                    onClick={() => handleDelete(user.user_id)}
                    disabled={deletingUserId === user.user_id}
                    className="delete-btn"
                  >
                    {deletingUserId === user.user_id ? '删除中...' : '删除'}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* 分页 */}
      <div className="pagination">
        {Array.from({ length: totalPages }, (_, i) => i + 1).map(page => (
          <button
            key={page}
            onClick={() => setCurrentPage(page)}
            className={page === currentPage ? 'active' : ''}
          >
            {page}
          </button>
        ))}
      </div>

      {/* 添加用户按钮 */}
      <div className="add-user">
        <button onClick={() => alert('添加用户功能待开发')}>添加用户</button>
      </div>
    </div>
  );
}

// 应用组件
function App() {
  return (
    <div className="app">
      <UserList />
    </div>
  );
}

export default App;