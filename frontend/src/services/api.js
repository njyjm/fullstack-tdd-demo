/**
 * 前端API服务
TDD：先实现模拟服务，让测试通过
 */

// 模拟用户数据
const mockUsers = [
  {
    user_id: 'user_1',
    username: 'alice',
    email: 'alice@example.com',
    created_at: '2026-02-19T09:47:27.233197'
  },
  {
    user_id: 'user_2',
    username: 'bob',
    email: 'bob@example.com',
    created_at: '2026-02-19T09:47:27.233197'
  },
  {
    user_id: 'user_3',
    username: 'charlie',
    email: 'charlie@example.com',
    created_at: '2026-02-19T09:47:27.233197'
  }
];

// 模拟延迟
const delay = (ms) => new Promise(resolve => setTimeout(resolve, ms));

// API服务类
class UserService {
  constructor(baseUrl = 'http://localhost:18789') {
    this.baseUrl = baseUrl;
  }

  // 获取用户列表
  async getUsers(params = {}) {
    await delay(100); // 模拟网络延迟
    
    let filteredUsers = [...mockUsers];
    
    // 应用搜索过滤
    if (params.search) {
      const searchLower = params.search.toLowerCase();
      filteredUsers = filteredUsers.filter(user => 
        user.username.toLowerCase().includes(searchLower) ||
        user.email.toLowerCase().includes(searchLower)
      );
    }
    
    // 应用用户名过滤
    if (params.filter_username) {
      const filterLower = params.filter_username.toLowerCase();
      filteredUsers = filteredUsers.filter(user => 
        user.username.toLowerCase().startsWith(filterLower)
      );
    }
    
    // 应用排序
    const sortField = params.sort || 'created_at';
    const sortOrder = params.order || 'desc';
    filteredUsers.sort((a, b) => {
      const aValue = a[sortField];
      const bValue = b[sortField];
      const order = sortOrder === 'asc' ? 1 : -1;
      return aValue > bValue ? order : -order;
    });
    
    // 应用分页
    const page = params.page || 1;
    const perPage = params.per_page || 10;
    const total = filteredUsers.length;
    const totalPages = Math.ceil(total / perPage);
    const startIndex = (page - 1) * perPage;
    const endIndex = startIndex + perPage;
    const paginatedUsers = filteredUsers.slice(startIndex, endIndex);
    
    return {
      users: paginatedUsers,
      total,
      page,
      per_page: perPage,
      total_pages: totalPages
    };
  }

  // 获取单个用户
  async getUser(userId) {
    await delay(100);
    
    const user = mockUsers.find(u => u.user_id === userId);
    if (!user) {
      throw new Error('User not found');
    }
    
    return user;
  }

  // 创建用户
  async createUser(userData) {
    await delay(100);
    
    // 验证必填字段
    if (!userData.username || !userData.email || !userData.password) {
      throw new Error('Missing required fields');
    }
    
    // 验证邮箱格式
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(userData.email)) {
      throw new Error('Invalid email format');
    }
    
    // 验证密码强度
    if (userData.password.length < 8) {
      throw new Error('Password must be at least 8 characters long');
    }
    
    // 检查用户名是否已存在
    if (mockUsers.some(u => u.username === userData.username)) {
      throw new Error('Username already exists');
    }
    
    // 检查邮箱是否已存在
    if (mockUsers.some(u => u.email === userData.email)) {
      throw new Error('Email already registered');
    }
    
    // 创建新用户
    const newUser = {
      user_id: `user_${Date.now()}`,
      username: userData.username,
      email: userData.email,
      created_at: new Date().toISOString()
    };
    
    mockUsers.push(newUser);
    
    return {
      message: 'User registered successfully',
      user_id: newUser.user_id
    };
  }

  // 更新用户
  async updateUser(userId, userData) {
    await delay(100);
    
    const userIndex = mockUsers.findIndex(u => u.user_id === userId);
    if (userIndex === -1) {
      throw new Error('User not found');
    }
    
    const user = mockUsers[userIndex];
    
    // 验证邮箱格式（如果提供）
    if (userData.email) {
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
      if (!emailRegex.test(userData.email)) {
        throw new Error('Invalid email format');
      }
      
      // 检查邮箱是否已被其他用户使用
      if (mockUsers.some(u => u.email === userData.email && u.user_id !== userId)) {
        throw new Error('Email already registered');
      }
    }
    
    // 验证密码强度（如果提供）
    if (userData.password) {
      if (userData.password.length < 8) {
        throw new Error('Password must be at least 8 characters long');
      }
    }
    
    // 更新用户数据
    const updatedUser = {
      ...user,
      ...userData
    };
    
    mockUsers[userIndex] = updatedUser;
    
    return {
      message: 'User profile updated successfully',
      user: {
        user_id: updatedUser.user_id,
        username: updatedUser.username,
        email: updatedUser.email
      }
    };
  }

  // 删除用户
  async deleteUser(userId, soft = false) {
    await delay(100);
    
    const userIndex = mockUsers.findIndex(u => u.user_id === userId);
    if (userIndex === -1) {
      throw new Error('User not found');
    }
    
    const user = mockUsers[userIndex];
    
    if (soft) {
      // 软删除 - 标记为删除但保留数据
      user.deleted_at = new Date().toISOString();
      return {
        message: 'User soft deleted successfully',
        user: {
          user_id: user.user_id,
          username: user.username,
          email: user.email
        }
      };
    } else {
      // 硬删除 - 从数组中移除
      mockUsers.splice(userIndex, 1);
      return {
        message: 'User deleted successfully',
        user: {
          user_id: user.user_id,
          username: user.username,
          email: user.email
        }
      };
    }
  }

  // 用户登录
  async login(credentials) {
    await delay(100);
    
    if (!credentials.email || !credentials.password) {
      throw new Error('Email and password are required');
    }
    
    // 模拟用户验证
    const user = mockUsers.find(u => u.email === credentials.email);
    if (!user) {
      throw new Error('Invalid email or password');
    }
    
    // 在实际应用中，这里应该验证密码
    // 这里我们假设密码正确
    
    return {
      access_token: `token_${user.user_id}_${Date.now()}`,
      token_type: 'bearer'
    };
  }
}

// 导出服务类
module.exports = { UserService };