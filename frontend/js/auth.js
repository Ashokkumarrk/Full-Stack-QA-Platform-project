// API Base URL
const API_URL = 'http://localhost:8000';

// Authentication utilities
class Auth {
    static setToken(token) {
        localStorage.setItem('token', token);
    }

    static getToken() {
        return localStorage.getItem('token');
    }

    static removeToken() {
        localStorage.removeItem('token');
    }

    static isAuthenticated() {
        return !!this.getToken();
    }

    static async getCurrentUser() {
        const token = this.getToken();
        if (!token) return null;

        try {
            const response = await fetch(`${API_URL}/api/auth/me`, {
                headers: {
                    'Authorization': `Bearer ${token}`
                }
            });

            if (response.ok) {
                return await response.json();
            }
            
            // Token is invalid
            this.removeToken();
            return null;
        } catch (error) {
            console.error('Error fetching current user:', error);
            return null;
        }
    }

    static async login(username, password) {
        const formData = new FormData();
        formData.append('username', username);
        formData.append('password', password);

        const response = await fetch(`${API_URL}/api/auth/login`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Login failed');
        }

        const data = await response.json();
        this.setToken(data.access_token);
        return data;
    }

    static async register(username, email, password, fullName = '') {
        const response = await fetch(`${API_URL}/api/auth/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                username,
                email,
                password,
                full_name: fullName
            })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Registration failed');
        }

        return await response.json();
    }

    static logout() {
        this.removeToken();
        window.location.href = '/login.html';
    }
}

// API request helper
async function apiRequest(url, options = {}) {
    const token = Auth.getToken();
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };

    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(`${API_URL}${url}`, {
        ...options,
        headers
    });

    if (response.status === 401) {
        Auth.logout();
        return;
    }

    if (!response.ok && response.status !== 204) {
        const error = await response.json();
        throw new Error(error.detail || 'Request failed');
    }

    if (response.status === 204) {
        return null;
    }

    return await response.json();
}

// Update navigation based on auth status
async function updateNavigation() {
    const authLinks = document.getElementById('auth-links');
    if (!authLinks) return;

    if (Auth.isAuthenticated()) {
        const user = await Auth.getCurrentUser();
        if (user) {
            authLinks.innerHTML = `
                <a href="/profile.html">Profile</a>
                <a href="/analytics.html">Analytics</a>
                <span class="username">${user.username} (${user.reputation})</span>
                <button onclick="Auth.logout()" class="btn btn-sm btn-outline">Logout</button>
            `;
        }
    } else {
        authLinks.innerHTML = `
            <a href="/login.html">Login</a>
            <a href="/register.html">Register</a>
        `;
    }
}

// Call on page load
document.addEventListener('DOMContentLoaded', updateNavigation);
