/**
 * 简化的前端TDD示例 - 不依赖复杂框架
 * 测试基本的JavaScript函数
 */

// 测试工具函数
function sum(a, b) {
  return a + b;
}

function validateEmail(email) {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
}

function validatePassword(password) {
  return password.length >= 8 && 
         /[A-Z]/.test(password) && 
         /[a-z]/.test(password) && 
         /\d/.test(password);
}

function capitalizeFirstLetter(str) {
  return str.charAt(0).toUpperCase() + str.slice(1);
}

// 测试套件
describe('Math Functions', () => {
  test('sum should correctly add two numbers', () => {
    expect(sum(2, 3)).toBe(5);
    expect(sum(-1, 10)).toBe(9);
    expect(sum(0, 0)).toBe(0);
    expect(sum(1.5, 2.5)).toBe(4);
  });

  test('sum should handle edge cases', () => {
    expect(sum(Infinity, 1)).toBe(Infinity);
    expect(sum(-Infinity, Infinity)).toBeNaN();
  });
});

describe('Email Validation', () => {
  test('should accept valid email addresses', () => {
    expect(validateEmail('test@example.com')).toBe(true);
    expect(validateEmail('user.name+tag@domain.co.uk')).toBe(true);
    expect(validateEmail('a@b.co')).toBe(true);
  });

  test('should reject invalid email addresses', () => {
    expect(validateEmail('invalid-email')).toBe(false);
    expect(validateEmail('@example.com')).toBe(false);
    expect(validateEmail('test@')).toBe(false);
    expect(validateEmail('test.com')).toBe(false);
    expect(validateEmail('')).toBe(false);
    expect(validateEmail('test@.com')).toBe(false);
  });
});

describe('Password Validation', () => {
  test('should accept strong passwords', () => {
    expect(validatePassword('SecurePass123!')).toBe(true);
    expect(validatePassword('MyPassword1')).toBe(true);
    expect(validatePassword('ComplexPass123')).toBe(true);
  });

  test('should reject weak passwords', () => {
    expect(validatePassword('123')).toBe(false);
    expect(validatePassword('password')).toBe(false);
    expect(validatePassword('PASSWORD123')).toBe(false);
    expect(validatePassword('')).toBe(false);
    expect(validatePassword('short')).toBe(false);
  });
});

describe('String Utilities', () => {
  test('capitalizeFirstLetter should work correctly', () => {
    expect(capitalizeFirstLetter('hello')).toBe('Hello');
    expect(capitalizeFirstLetter('world')).toBe('World');
    expect(capitalizeFirstLetter('a')).toBe('A');
    expect(capitalizeFirstLetter('')).toBe('');
  });

  test('should handle various edge cases', () => {
    expect(capitalizeFirstLetter('123abc')).toBe('123abc');
    expect(capitalizeFirstLetter(' already capitalized')).toBe(' already capitalized');
    expect(capitalizeFirstLetter('   space')).toBe('   space');
  });
});

// 模拟用户注册逻辑
function registerUser(userData) {
  const { username, email, password } = userData;
  
  // 验证输入
  if (!username || username.length < 3) {
    throw new Error('Username must be at least 3 characters long');
  }
  
  if (!validateEmail(email)) {
    throw new Error('Invalid email format');
  }
  
  if (!validatePassword(password)) {
    throw new Error('Password must be at least 8 characters long and contain uppercase, lowercase letters and digits');
  }
  
  // 模拟成功注册
  return {
    id: `user_${Date.now()}`,
    username,
    email,
    registeredAt: new Date().toISOString()
  };
}

describe('User Registration', () => {
  test('should register valid user', () => {
    const userData = {
      username: 'testuser',
      email: 'test@example.com',
      password: 'SecurePass123!'
    };
    
    const result = registerUser(userData);
    
    expect(result.id).toMatch(/^user_\d+$/);
    expect(result.username).toBe('testuser');
    expect(result.email).toBe('test@example.com');
    expect(result.registeredAt).toBeDefined();
  });

  test('should reject invalid username', () => {
    expect(() => {
      registerUser({
        username: 'ab',
        email: 'test@example.com',
        password: 'SecurePass123!'
      });
    }).toThrow('Username must be at least 3 characters long');
  });

  test('should reject invalid email', () => {
    expect(() => {
      registerUser({
        username: 'testuser',
        email: 'invalid-email',
        password: 'SecurePass123!'
      });
    }).toThrow('Invalid email format');
  });

  test('should reject weak password', () => {
    expect(() => {
      registerUser({
        username: 'testuser',
        email: 'test@example.com',
        password: '123'
      });
    }).toThrow('Password must be at least 8 characters long and contain uppercase, lowercase letters and digits');
  });
});

// 如果在Node.js环境中运行这些测试
if (typeof module !== 'undefined' && module.exports) {
  module.exports = {
    sum,
    validateEmail,
    validatePassword,
    capitalizeFirstLetter,
    registerUser
  };
}