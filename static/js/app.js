const app = {
    init() {
        this.setMinMaxExpiration();
        this.bindEvents();
    },

    setMinMaxExpiration() {
        const dateInput = document.getElementById('expiration-date');
        if (!dateInput) return;

        const now = new Date();
        const maxDate = new Date();
        maxDate.setDate(now.getDate() + 90);

        const formatForInput = (d) => {
            const pad = (n) => String(n).padStart(2, '0');
            return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
        };

        dateInput.min = formatForInput(now);
        dateInput.max = formatForInput(maxDate);
    },

    openModal(id) {
        const modal = document.getElementById(id);
        if (modal) modal.classList.add('active');
    },

    closeModal(id) {
        const modal = document.getElementById(id);
        if (modal) modal.classList.remove('active');
    },

    toggleAdvanced() {
        const adv = document.getElementById('advanced-options');
        const toggleBtn = document.getElementById('advanced-toggle-btn');
        if (!adv) return;
        const isOpen = adv.classList.toggle('show');
        if (toggleBtn) {
            toggleBtn.classList.toggle('is-open', isOpen);
            toggleBtn.setAttribute('aria-expanded', String(isOpen));
        }
    },

    bindEvents() {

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
                    const longUrl = document.getElementById('long-url').value.trim();
                    const customAlias = document.getElementById('custom-alias').value.trim();
                    const expiresAt = document.getElementById('expiration-date').value;

                    const payload = { original_url: longUrl };
                    if (customAlias) payload.custom_alias = customAlias;
                    if (expiresAt) payload.expires_at = new Date(expiresAt).toISOString();

                    // Make API call. Adjust endpoint as needed.
                    const response = await auth.apiRequest('/api/urls/shorten', {
                        method: 'POST',
                        body: JSON.stringify(payload)
                    });

                    const code = response.custom_alias || response.short_code;
                    this.showResult(`${window.location.origin}/${code}`);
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
        const toggleBtn = document.getElementById('advanced-toggle-btn');
        if (toggleBtn) {
            toggleBtn.classList.remove('is-open');
            toggleBtn.setAttribute('aria-expanded', 'false');
        }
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
