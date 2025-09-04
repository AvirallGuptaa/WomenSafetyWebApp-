/**
 * Dark mode toggle functionality
 */

document.addEventListener('DOMContentLoaded', function() {
    const themeToggle = document.getElementById('theme-toggle');
    
    if (themeToggle) {
        // Check for theme preference in localStorage
        const currentTheme = localStorage.getItem('theme');
        if (currentTheme === 'dark') {
            document.body.classList.add('dark-theme');
            themeToggle.checked = true;
        }
        
        // Handle theme toggle
        themeToggle.addEventListener('change', function() {
            if (this.checked) {
                document.body.classList.add('dark-theme');
                localStorage.setItem('theme', 'dark');
                updateServerTheme('dark');
            } else {
                document.body.classList.remove('dark-theme');
                localStorage.setItem('theme', 'light');
                updateServerTheme('light');
            }
        });
    }
    
    // Update theme preference on the server
    function updateServerTheme(theme) {
        fetch('/toggle-theme', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCSRFToken()
            },
            body: JSON.stringify({ theme })
        })
        .then(response => response.json())
        .then(data => {
            console.log('Theme preference updated:', data);
        })
        .catch(error => {
            console.error('Error updating theme preference:', error);
        });
    }
    
    // Get CSRF token from meta tag
    function getCSRFToken() {
        return document.querySelector('meta[name="csrf-token"]').getAttribute('content');
    }
});
