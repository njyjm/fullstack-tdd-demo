/**
 * 前端API服务测试
TDD：先写测试，再实现功能
 */

// 引入API服务（假设已经实现）
const { UserService } = require('./api.js');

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
  }
];

// 测试API服务功能
describe('UserService', () => {
  let userService;

  beforeEach(() => {
    userService = new UserService('http://localhost:18789');
  });

  describe('getUsers', () => {
    test('should return user list with pagination', async () => {
      const result = await userService.getUsers();
      
      expect(result).toHaveProperty('users');
      expect(result).toHaveProperty('total');
      expect(result).toHaveProperty('page');
      expect(result).toHaveProperty('per_page');
      expect(result).toHaveProperty('total_pages');
      expect(Array.isArray(result.users)).toBe(true);
    });

    test('should support search parameter', async () => {
      const result = await userService.getUsers({ search: 'alice' });
      
      expect(result).toHaveProperty('users');
      expect(Array.isArray(result.users)).toBe(true);
    });

    test('should support pagination parameters', async () => {
      const result = await userService.getUsers({ page: 1, per_page: 5 });
      
      expect(result).toHaveProperty('page', 1);
      expect(result).toHaveProperty('per_page', 5);
      expect(Array.isArray(result.users)).toBe(true);
    });
  });

  describe('getUser', () => {
    test('should return user by ID', async () => {
      const userId = 'user_1';
      const user = await userService.getUser(userId);
      
      expect(user).toHaveProperty('user_id');
      expect(user).toHaveProperty('username');
      expect(user).toHaveProperty('email');
    });

    test('should throw error for non-existent user', async () => {
      await expect(userService.getUser('nonexistent')).rejects.toThrow();
    });
  });

  describe('createUser', () => {
    test('should create new user', async () => {
      const userData = {
        username: 'newuser',
        email: 'newuser@example.com',
        password: 'NewPass123!'
      };
      
      const result = await userService.createUser(userData);
      
      expect(result).toHaveProperty('message');
      expect(result).toHaveProperty('user_id');
      expect(result.message).toContain('successfully');
    });

    test('should handle invalid user data', async () => {
      const invalidUserData = {
        username: '',
        email: 'invalid-email',
        password: '123'
      };
      
      await expect(userService.createUser(invalidUserData)).rejects.toThrow();
    });
  });

  describe('updateUser', () => {
    test('should update user profile', async () => {
      const userId = 'user_1';
      const updateData = {
        username: 'updatedusername',
        email: 'updated@example.com'
      };
      
      const result = await userService.updateUser(userId, updateData);
      
      expect(result).toHaveProperty('message');
      expect(result).toHaveProperty('user');
    });

    test('should support partial updates', async () => {
      const userId = 'user_1';
      const partialUpdate = {
        username: 'partialupdate'
      };
      
      const result = await userService.updateUser(userId, partialUpdate);
      
      expect(result).toHaveProperty('user');
      expect(result.user).toHaveProperty('username', 'partialupdate');
    });
  });

  describe('deleteUser', () => {
    test('should delete user with hard delete', async () => {
      const userId = 'user_1';
      
      const result = await userService.deleteUser(userId);
      
      expect(result).toHaveProperty('message');
      expect(result).toHaveProperty('user');
      expect(result.message).toContain('deleted');
    });

    test('should support soft delete', async () => {
      const userId = 'user_3'; // 使用存在的用户ID
      
      const result = await userService.deleteUser(userId, true);
      
      expect(result.message).toContain('deleted');
    });
  });

  describe('login', () => {
    test('should authenticate user and return token', async () => {
      const credentials = {
        email: 'alice@example.com', // 使用存在的用户邮箱
        password: 'TestPass123!'
      };
      
      // 先确保用户存在
      await userService.createUser({
        username: 'alice',
        email: 'alice@example.com',
        password: 'TestPass123!'
      });
      
      const result = await userService.login(credentials);
      
      expect(result).toHaveProperty('access_token');
      expect(result).toHaveProperty('token_type');
    });

    test('should throw error for invalid credentials', async () => {
      const invalidCredentials = {
        email: 'invalid@example.com',
        password: 'wrongpassword'
      };
      
      await expect(userService.login(invalidCredentials)).rejects.toThrow();
    });
  });
});