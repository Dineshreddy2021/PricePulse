// API configuration
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5001/api';

// Get token from localStorage
export function getToken(): string | null {
  if (typeof window === 'undefined') return null;
  return localStorage.getItem('token');
}

// Set token in localStorage
export function setToken(token: string): void {
  if (typeof window === 'undefined') return;
  localStorage.setItem('token', token);
}

// Remove token from localStorage
export function removeToken(): void {
  if (typeof window === 'undefined') return;
  localStorage.removeItem('token');
}

// Get user from localStorage
export function getUser(): any | null {
  if (typeof window === 'undefined') return null;
  const userStr = localStorage.getItem('user');
  return userStr ? JSON.parse(userStr) : null;
}

// Set user in localStorage
export function setUser(user: any): void {
  if (typeof window === 'undefined') return;
  localStorage.setItem('user', JSON.stringify(user));
}

// Remove user from localStorage
export function removeUser(): void {
  if (typeof window === 'undefined') return;
  localStorage.removeItem('user');
}

// Make API request with authentication
async function apiRequest(endpoint: string, options: RequestInit = {}): Promise<any> {
  const token = getToken();
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...options.headers,
  };

  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || 'Request failed');
    }

    return data;
  } catch (error) {
    console.error('API Error:', error);
    throw error;
  }
}

// Auth API calls
export const authAPI = {
  async signup(username: string, email: string, password: string) {
    return await apiRequest('/auth/signup', {
      method: 'POST',
      body: JSON.stringify({ username, email, password }),
    });
  },

  async login(username: string, password: string) {
    return await apiRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    });
  },

  async getCurrentUser() {
    return await apiRequest('/auth/me');
  },
};

// Product API calls
export const productAPI = {
  async search(query: string, location: string = 'India') {
    return await apiRequest('/products/search', {
      method: 'POST',
      body: JSON.stringify({ query, location }),
    });
  },

  async getComparison(query: string, location: string = 'India') {
    const encodedQuery = encodeURIComponent(query);
    return await apiRequest(`/products/comparison/${encodedQuery}?location=${location}`);
  },

  async saveSearch(query: string) {
    return await apiRequest('/products/save', {
      method: 'POST',
      body: JSON.stringify({ query }),
    });
  },

  async getHistory(limit: number = 20) {
    return await apiRequest(`/products/history?limit=${limit}`);
  },

  async getAIInsights(query: string, products: any[]) {
    return await apiRequest('/products/ai-insights', {
      method: 'POST',
      body: JSON.stringify({ query, products }),
    });
  },
};

// Check if user is authenticated
export function isAuthenticated(): boolean {
  return getToken() !== null;
}

// Logout user
export function logout(): void {
  removeToken();
  removeUser();
  if (typeof window !== 'undefined') {
    window.location.href = '/login';
  }
}

