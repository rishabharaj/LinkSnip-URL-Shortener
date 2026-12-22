// Theme Switcher Utility (Warm Editorial Paper: Light default / Dark espresso)
const theme = {
    STORAGE_KEY: 'linksnip-theme',

    init() {
        const savedTheme = localStorage.getItem(this.STORAGE_KEY);
        this.setTheme(savedTheme === 'dark' ? 'dark' : 'light', false);
    },

    setTheme(t, persist = true) {
        const next = t === 'dark' ? 'dark' : 'light';
        document.documentElement.setAttribute('data-theme', next);
        if (persist) {
            localStorage.setItem(this.STORAGE_KEY, next);
        }
    },

    toggle() {
        const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
        this.setTheme(isDark ? 'light' : 'dark', true);
    }
};

// Execute immediately to prevent theme flickering on page load
theme.init();
