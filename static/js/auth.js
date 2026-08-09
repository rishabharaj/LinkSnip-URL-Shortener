const auth = {
    TOKEN_KEY: 'url_shortener_token',

    getToken() {
        return localStorage.getItem(this.TOKEN_KEY);
    },

    setToken(token) {
        localStorage.setItem(this.TOKEN_KEY, token);
    },

    removeToken() {
        localStorage.removeItem(this.TOKEN_KEY);
    },

    isLoggedIn() {
        return !!this.getToken();
    },

    async apiRequest(endpoint, options = {}) {
        const headers = {
            ...(options.headers || {})
        };

        if (this.isLoggedIn()) {
            headers['Authorization'] = `Bearer ${this.getToken()}`;
        }

        // Only set Content-Type to application/json if it's not a FormData object
        if (!(options.body instanceof FormData) && !headers['Content-Type'] && options.body) {
            headers['Content-Type'] = 'application/json';
        }

        const config = {
            ...options,
            headers
        };

        try {
            const response = await fetch(endpoint, config);
            
            // Check if it's a 401 Unauthorized
            if (response.status === 401 && endpoint !== '/api/auth/login') {
                this.logout();
                throw new Error('Session expired. Please log in again.');
            }

            const isJson = response.headers.get('content-type')?.includes('application/json');
            const data = isJson ? await response.json() : null;

            if (!response.ok) {
                throw new Error((data && data.detail) ? (typeof data.detail === 'string' ? data.detail : data.detail[0]?.msg) : 'Request failed');
            }

            return data || response;
        } catch (error) {
            console.error('API Request Error:', error);
            throw error;
        }
    },

    async signup(username, email, password) {
        return this.apiRequest('/api/auth/signup', {
            method: 'POST',
            body: JSON.stringify({ username, email, password })
        });
    },

    async login(username, password) {
        const formData = new FormData();
        formData.append('username', username);
        formData.append('password', password);

        const data = await this.apiRequest('/api/auth/login', {
            method: 'POST',
            body: formData
        });

        if (data && data.access_token) {
            this.setToken(data.access_token);
        }
        return data;
    },

    async getProfile() {
        return this.apiRequest('/api/auth/me');
    },

    logout() {
        this.removeToken();
        window.location.href = '/';
    },

    showToast(message, type = 'success') {
        const container = document.getElementById('toast-container');
        if (!container) return;

        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        
        let icon = '✅';
        if (type === 'error') icon = '❌';
        if (type === 'warning') icon = '⚠️';
        
        toast.innerHTML = `
            <span>${icon}</span>
            <span>${message}</span>
        `;
        
        container.appendChild(toast);
        
        // Trigger reflow to enable animation
        toast.offsetHeight;
        toast.classList.add('show');
        
        setTimeout(() => {
            toast.classList.remove('show');
            setTimeout(() => {
                toast.remove();
            }, 300); // match css transition
        }, 3000);
    }
};
