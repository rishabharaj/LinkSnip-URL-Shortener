const dashboard = {
    links: [],

    async init() {
        if (!auth.isLoggedIn()) {
            window.location.href = '/';
            return;
        }

        this.bindEvents();
        await this.loadData();
    },

    bindEvents() {
        const searchInput = document.getElementById('search-input');
        if (searchInput) {
            searchInput.addEventListener('input', (e) => {
                this.renderTable(e.target.value);
            });
        }

        const editForm = document.getElementById('edit-form');
        if (editForm) {
            editForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                await this.saveEdit();
            });
        }
    },

    async loadData() {
        try {
            const data = await auth.apiRequest('/api/urls/');
            this.links = data || [];
            this.updateStats();
            this.renderTable();
        } catch (error) {
            auth.showToast('Failed to load links', 'error');
            document.getElementById('links-tbody').innerHTML = `
                <tr><td colspan="6" style="text-align: center; color: var(--error);">Error loading data</td></tr>
            `;
        }
    },

    escapeHtml(str) {
        const div = document.createElement('div');
        div.textContent = str == null ? '' : String(str);
        return div.innerHTML;
    },

    updateStats() {
        const totalLinks = this.links.length;
        const totalClicks = this.links.reduce((sum, link) => sum + (link.total_clicks || 0), 0);
        const activeLinks = this.links.filter(link => link.is_active).length;

        document.getElementById('stat-total-links').textContent = totalLinks;
        document.getElementById('stat-total-clicks').textContent = totalClicks;
        document.getElementById('stat-active-links').textContent = activeLinks;
    },

    renderTable(searchQuery = '') {
        const tbody = document.getElementById('links-tbody');
        const emptyState = document.getElementById('empty-state');
        const table = document.getElementById('links-table');

        let filteredLinks = this.links;
        if (searchQuery) {
            const lowerQuery = searchQuery.toLowerCase();
            filteredLinks = this.links.filter(link => 
                (link.custom_alias || link.short_code).toLowerCase().includes(lowerQuery) || 
                (link.original_url || '').toLowerCase().includes(lowerQuery)
            );
        }

        if (filteredLinks.length === 0) {
            table.classList.add('hidden');
            emptyState.classList.remove('hidden');
            return;
        }

        table.classList.remove('hidden');
        emptyState.classList.add('hidden');

        tbody.innerHTML = '';
        
        filteredLinks.forEach(link => {
            const code = link.custom_alias || link.short_code;
            const shortUrl = `${window.location.origin}/${code}`;
            const safeOriginalUrl = this.escapeHtml(link.original_url);
            const safeShortUrl = this.escapeHtml(shortUrl);
            const safeCode = this.escapeHtml(code);
            const date = new Date(link.created_at).toLocaleDateString();
            const statusClass = link.is_active ? 'badge-active' : 'badge-expired';
            const statusText = link.is_active ? 'Active' : 'Inactive';
            
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td><a href="${safeShortUrl}" target="_blank" style="font-weight: 600;">/${safeCode}</a></td>
                <td><span class="truncate" title="${safeOriginalUrl}">${safeOriginalUrl}</span></td>
                <td>${link.total_clicks || 0}</td>
                <td>${date}</td>
                <td><span class="badge ${statusClass}">${statusText}</span></td>
                <td class="action-btns">
                    <button class="btn btn-ghost btn-icon" onclick="dashboard.copyUrl('${safeShortUrl}')" title="Copy">📋</button>
                    <button class="btn btn-ghost btn-icon" onclick="dashboard.showQR('${safeShortUrl}')" title="QR Code">📱</button>
                    <button class="btn btn-ghost btn-icon" onclick="dashboard.showAnalytics('${safeCode}', '${safeShortUrl}')" title="Analytics">📊</button>
                    <button class="btn btn-ghost btn-icon" onclick="dashboard.openEdit('${safeCode}')" title="Edit">✏️</button>
                    <button class="btn btn-ghost btn-icon" style="color: var(--error);" onclick="dashboard.deleteLink('${safeCode}')" title="Delete">🗑️</button>
                </td>
            `;
            tbody.appendChild(tr);
        });
    },

    async copyUrl(url) {
        try {
            await navigator.clipboard.writeText(url);
            auth.showToast('URL copied to clipboard');
        } catch (err) {
            auth.showToast('Failed to copy', 'error');
        }
    },

    showQR(url) {
        const qrContainer = document.getElementById('qr-container');
        qrContainer.innerHTML = `<img src="https://api.qrserver.com/v1/create-qr-code/?size=250x250&data=${encodeURIComponent(url)}" alt="QR Code" id="current-dash-qr">`;
        app.openModal('qr-modal');
    },

    downloadQR() {
        const img = document.getElementById('current-dash-qr');
        if (!img) return;
        
        fetch(img.src)
            .then(resp => resp.blob())
            .then(blob => {
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.style.display = 'none';
                a.href = url;
                a.download = 'qr-code.png';
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
                document.body.removeChild(a);
            })
            .catch(() => auth.showToast('Failed to download', 'error'));
    },

    openEdit(shortCode) {
        const link = this.links.find(l => (l.custom_alias || l.short_code) === shortCode || l.short_code === shortCode);
        if (!link) return;

        document.getElementById('edit-id').value = link.custom_alias || link.short_code;
        document.getElementById('edit-alias').value = link.custom_alias || link.short_code;
        
        if (link.expires_at) {
            const rawExp = link.expires_at.endsWith('Z') || /[+-]\d{2}:\d{2}$/.test(link.expires_at)
                ? link.expires_at
                : `${link.expires_at}Z`;
            const date = new Date(rawExp);
            // Format for datetime-local input: YYYY-MM-DDThh:mm
            date.setMinutes(date.getMinutes() - date.getTimezoneOffset());
            document.getElementById('edit-expiration').value = date.toISOString().slice(0, 16);
        } else {
            document.getElementById('edit-expiration').value = '';
        }
        
        document.getElementById('edit-active').checked = link.is_active;

        app.openModal('edit-modal');
    },

    async saveEdit() {
        const shortCode = document.getElementById('edit-id').value;
        const customAlias = document.getElementById('edit-alias').value.trim();
        const expiresAt = document.getElementById('edit-expiration').value;
        const isActive = document.getElementById('edit-active').checked;

        const payload = {
            is_active: isActive
        };
        if (customAlias && customAlias !== shortCode) {
            payload.custom_alias = customAlias;
        }
        if (expiresAt) {
            payload.expires_at = new Date(expiresAt).toISOString();
        }

        try {
            await auth.apiRequest(`/api/urls/${encodeURIComponent(shortCode)}`, {
                method: 'PATCH',
                body: JSON.stringify(payload)
            });
            auth.showToast('Link updated successfully');
            app.closeModal('edit-modal');
            await this.loadData();
        } catch (error) {
            auth.showToast(error.message, 'error');
        }
    },

    async deleteLink(shortCode) {
        if (!confirm('Are you sure you want to delete this link?')) return;

        try {
            await auth.apiRequest(`/api/urls/${encodeURIComponent(shortCode)}`, {
                method: 'DELETE'
            });
            auth.showToast('Link deleted');
            await this.loadData();
        } catch (error) {
            auth.showToast(error.message, 'error');
        }
    },

    async showAnalytics(shortCode, url) {
        document.getElementById('analytics-url').textContent = url;
        const chartContainer = document.getElementById('clicks-chart');
        chartContainer.innerHTML = '<div class="spinner" style="margin: auto;"></div>';
        app.openModal('analytics-modal');

        try {
            const data = await auth.apiRequest(`/api/urls/${encodeURIComponent(shortCode)}/stats`);
            const clicksByDate = (data && data.clicks_by_date) || {};

            const chartData = Array.from({length: 7}, (_, i) => {
                const d = new Date();
                d.setUTCDate(d.getUTCDate() - (6 - i));
                const isoKey = d.toISOString().slice(0, 10);
                return {
                    date: d.toLocaleDateString(undefined, {weekday: 'short'}),
                    clicks: clicksByDate[isoKey] || 0
                };
            });

            const maxClicks = Math.max(...chartData.map(d => d.clicks), 1);
            
            chartContainer.innerHTML = '';
            
            chartData.forEach(item => {
                const heightPercent = (item.clicks / maxClicks) * 100;
                
                const group = document.createElement('div');
                group.className = 'chart-bar-group';
                
                group.innerHTML = `
                    <div style="font-size: 0.75rem; font-weight: bold; margin-bottom: 4px;">${item.clicks}</div>
                    <div class="chart-bar" style="height: ${heightPercent}%;"></div>
                    <div class="chart-label">${item.date}</div>
                `;
                
                chartContainer.appendChild(group);
                
                setTimeout(() => {
                    const bar = group.querySelector('.chart-bar');
                    if (bar) bar.style.height = `${heightPercent}%`;
                }, 50);
            });

        } catch (error) {
            chartContainer.innerHTML = `<p style="color: var(--error);">Failed to load analytics</p>`;
        }
    }
};

document.addEventListener('DOMContentLoaded', () => {
    dashboard.init();
});
