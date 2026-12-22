// Theme Switcher Utility (follows system preference by default; persists manual toggle)
const theme = {
    STORAGE_KEY: 'linksnip-theme',
    mediaQuery: window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null,

    getSystemTheme() {
        return this.mediaQuery && this.mediaQuery.matches ? 'dark' : 'light';
    },

    getSavedTheme() {
        try {
            const saved = localStorage.getItem(this.STORAGE_KEY);
            return saved === 'dark' || saved === 'light' ? saved : null;
        } catch {
            return null;
        }
    },

    init() {
        const savedTheme = this.getSavedTheme();
        this.setTheme(savedTheme || this.getSystemTheme(), false);

        // Follow live OS theme changes while user has not set a manual override
        if (this.mediaQuery) {
            const handleChange = (e) => {
                if (!this.getSavedTheme()) {
                    this.setTheme(e.matches ? 'dark' : 'light', false);
                }
            };
            if (typeof this.mediaQuery.addEventListener === 'function') {
                this.mediaQuery.addEventListener('change', handleChange);
            } else if (typeof this.mediaQuery.addListener === 'function') {
                this.mediaQuery.addListener(handleChange);
            }
        }
    },

    setTheme(t, persist = true) {
        const next = t === 'dark' ? 'dark' : 'light';
        document.documentElement.setAttribute('data-theme', next);
        if (persist) {
            try {
                localStorage.setItem(this.STORAGE_KEY, next);
            } catch {
                // ignore storage errors in restricted browsing contexts
            }
        }
    },

    toggle() {
        const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
        this.setTheme(isDark ? 'light' : 'dark', true);
    }
};

// Execute immediately to prevent theme flickering on page load
theme.init();
