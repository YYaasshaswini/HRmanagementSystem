// This file can be used for global functions, like navigation toggles or theme switching.

document.addEventListener('DOMContentLoaded', () => {
    console.log('HRMS application loaded.');
    
    // Example: Auto-hide flash messages after 5 seconds
    const flashMessages = document.querySelectorAll('.flash-messages .alert');
    flashMessages.forEach(msg => {
        setTimeout(() => {
            msg.style.opacity = '0';
            msg.style.transition = 'opacity 0.5s';
            setTimeout(() => msg.remove(), 500);
        }, 5000);
    });
});