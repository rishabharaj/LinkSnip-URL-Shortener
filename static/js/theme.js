// Theme Switcher Utility (Dark / Light Mode)
const theme = {
    init() {
        const savedTheme = localStorage.getItem('app-theme') || 'dark';
        this.setTheme(savedTheme);
    },

    setTheme(t) {
        if (t === 'light') {
            document.documentElement.setAttribute('data-theme', 'light');
        } else {
            document.documentElement.removeAttribute('data-theme');
        }
        localStorage.setItem('app-theme', t);
    },

    toggle() {
        const isLight = document.documentElement.getAttribute('data-theme') === 'light';
        const nextTheme = isLight ? 'dark' : 'light';
        this.setTheme(nextTheme);
    }
};

// Execute immediately to prevent theme flickering on page load
theme.init();
