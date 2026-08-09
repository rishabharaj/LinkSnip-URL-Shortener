const app = {
    init() {
        this.updateNavForAuth();
        this.bindEvents();
    },

    async updateNavForAuth() {
        const authElements = document.querySelectorAll('.auth-only');
        const unauthElements = document.querySelectorAll('.unauth-only');
        const greeting = document.getElementById('nav-greeting');

        if (auth.isLoggedIn()) {
            authElements.forEach(el => el.classList.remove('hidden'));
            unauthElements.forEach(el => el.classList.add('hidden'));
            
            try {
                const user = await auth.getProfile();
                if (greeting && user) {
                    greeting.textContent = `Hello, ${user.username}`;
                }
            } catch (error) {
                console.error("Failed to fetch profile", error);
            }
        } else {
            authElements.forEach(el => el.classList.add('hidden'));
            unauthElements.forEach(el => el.classList.remove('hidden'));
        }
    },

    openModal(id) {
        document.getElementById(id).classList.add('active');
    },

    closeModal(id) {
        document.getElementById(id).classList.remove('active');
    },

    toggleAdvanced() {
        document.getElementById('advanced-options').classList.toggle('show');
    },

    bindEvents() {
        // Login form
        const loginForm = document.getElementById('login-form');
        if (loginForm) {
            loginForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const btn = e.target.querySelector('button[type="submit"]');
                const originalText = btn.textContent;
                btn.innerHTML = '<div class="spinner"></div>';
                btn.disabled = true;

                try {
                    await auth.login(
                        document.getElementById('login-username').value,
                        document.getElementById('login-password').value
                    );
                    auth.showToast('Login successful!');
                    this.closeModal('login-modal');
                    this.updateNavForAuth();
                    e.target.reset();
                    
                    // If on home page, maybe redirect to dashboard
                    if (window.location.pathname === '/' || window.location.pathname === '/index.html') {
                        window.location.href = '/dashboard.html';
                    } else {
                        window.location.reload();
                    }
                } catch (error) {
                    auth.showToast(error.message, 'error');
                } finally {
                    btn.textContent = originalText;
                    btn.disabled = false;
                }
            });
        }

        // Signup form
        const signupForm = document.getElementById('signup-form');
        if (signupForm) {
            signupForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const btn = e.target.querySelector('button[type="submit"]');
                const originalText = btn.textContent;
                btn.innerHTML = '<div class="spinner"></div>';
                btn.disabled = true;

                try {
                    const username = document.getElementById('signup-username').value;
                    const password = document.getElementById('signup-password').value;
                    await auth.signup(
                        username,
                        document.getElementById('signup-email').value,
                        password
                    );
                    
                    // Auto login after signup
                    await auth.login(username, password);
                    
                    auth.showToast('Account created successfully!');
                    this.closeModal('signup-modal');
                    this.updateNavForAuth();
                    e.target.reset();
                    
                    if (window.location.pathname === '/' || window.location.pathname === '/index.html') {
                        window.location.href = '/dashboard.html';
                    }
                } catch (error) {
                    auth.showToast(error.message, 'error');
                } finally {
                    btn.textContent = originalText;
                    btn.disabled = false;
                }
            });
        }

        // Shorten form
        const shortenForm = document.getElementById('shorten-form');
        if (shortenForm) {
            shortenForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                const btn = document.getElementById('shorten-btn');
                const originalContent = btn.innerHTML;
                btn.innerHTML = '<div class="spinner"></div>';
                btn.disabled = true;

                try {
                    const longUrl = document.getElementById('long-url').value;
                    const customAlias = document.getElementById('custom-alias').value;
                    const expiresAt = document.getElementById('expiration-date').value;

                    const payload = { original_url: longUrl };
                    if (customAlias) payload.custom_alias = customAlias;
                    if (expiresAt) payload.expires_at = new Date(expiresAt).toISOString();

                    // Make API call. Adjust endpoint as needed.
                    const response = await auth.apiRequest('/api/urls/shorten', {
                        method: 'POST',
                        body: JSON.stringify(payload)
                    });

                    this.showResult(`${window.location.origin}/${response.short_code}`);
                    auth.showToast('URL shortened successfully!');
                } catch (error) {
                    auth.showToast(error.message, 'error');
                } finally {
                    btn.innerHTML = originalContent;
                    btn.disabled = false;
                }
            });
        }
    },

    showResult(shortUrl) {
        document.getElementById('shorten-form').style.display = 'none';
        const resultSection = document.getElementById('result-section');
        const urlEl = document.getElementById('shortened-url');
        
        urlEl.href = shortUrl;
        urlEl.textContent = shortUrl;
        
        resultSection.classList.add('show');
    },

    resetForm() {
        document.getElementById('shorten-form').reset();
        document.getElementById('shorten-form').style.display = 'block';
        document.getElementById('result-section').classList.remove('show');
        document.getElementById('advanced-options').classList.remove('show');
    },

    async copyResult() {
        const url = document.getElementById('shortened-url').textContent;
        try {
            await navigator.clipboard.writeText(url);
            const btn = document.querySelector('.result-box .btn-secondary');
            const originalText = btn.innerHTML;
            btn.innerHTML = '✅ Copied!';
            setTimeout(() => {
                btn.innerHTML = originalText;
            }, 2000);
        } catch (err) {
            auth.showToast('Failed to copy', 'error');
        }
    },

    async showQR() {
        const url = document.getElementById('shortened-url').textContent;
        // Basic QR implementation using an open API for simplicity, 
        // ideally fetch from backend if backend generates it.
        const qrContainer = document.getElementById('qr-container');
        qrContainer.innerHTML = `<img src="https://api.qrserver.com/v1/create-qr-code/?size=250x250&data=${encodeURIComponent(url)}" alt="QR Code" id="current-qr">`;
        this.openModal('qr-modal');
    },

    downloadQR() {
        const img = document.getElementById('current-qr');
        if (!img) return;
        
        fetch(img.src)
            .then(resp => resp.blob())
            .then(blob => {
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.style.display = 'none';
                a.href = url;
                a.download = 'linksnip-qr.png';
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
                document.body.removeChild(a);
            })
            .catch(() => auth.showToast('Failed to download QR', 'error'));
    }
};

document.addEventListener('DOMContentLoaded', () => {
    app.init();
});
