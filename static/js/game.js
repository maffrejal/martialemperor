// Game initialization and utility functions

// Initialize tooltips
document.addEventListener('DOMContentLoaded', function() {
    // Add tooltips to action buttons
    const buttons = document.querySelectorAll('.action-btn, .battle-btn, .enter-realm-btn');
    buttons.forEach(button => {
        button.addEventListener('mouseenter', function(e) {
            // You can add tooltip functionality here if needed
        });
    });
    
    // Auto-hide old battle logs after 30 seconds
    setInterval(() => {
        const battleLogs = document.querySelectorAll('#battleLogContent p');
        if (battleLogs.length > 10) {
            battleLogs[battleLogs.length - 1].remove();
        }
    }, 30000);
});

// Sound effects (placeholder - implement actual sounds as needed)
function playSound(soundType) {
    // This is a placeholder for sound effects
    console.log(`Playing ${soundType} sound`);
}

// Format large numbers
function formatNumber(num) {
    if (num >= 1000000) {
        return (num / 1000000).toFixed(1) + 'M';
    }
    if (num >= 1000) {
        return (num / 1000).toFixed(1) + 'K';
    }
    return num.toString();
}

// Update displayed numbers with animation
function animateValue(element, start, end, duration) {
    let startTimestamp = null;
    const step = (timestamp) => {
        if (!startTimestamp) startTimestamp = timestamp;
        const progress = Math.min((timestamp - startTimestamp) / duration, 1);
        const value = Math.floor(progress * (end - start) + start);
        element.textContent = formatNumber(value);
        if (progress < 1) {
            window.requestAnimationFrame(step);
        }
    };
    window.requestAnimationFrame(step);
}