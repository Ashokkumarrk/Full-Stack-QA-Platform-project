// Utility functions

function formatDate(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diffTime = Math.abs(now - date);
    const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24));

    if (diffDays === 0) {
        const diffHours = Math.floor(diffTime / (1000 * 60 * 60));
        if (diffHours === 0) {
            const diffMinutes = Math.floor(diffTime / (1000 * 60));
            return `${diffMinutes} minute${diffMinutes !== 1 ? 's' : ''} ago`;
        }
        return `${diffHours} hour${diffHours !== 1 ? 's' : ''} ago`;
    } else if (diffDays === 1) {
        return 'yesterday';
    } else if (diffDays < 7) {
        return `${diffDays} days ago`;
    } else {
        return date.toLocaleDateString();
    }
}

function getInitials(name) {
    if (!name) return '?';
    return name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2);
}

function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.textContent = message;

    const container = document.querySelector('.container');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);

        setTimeout(() => {
            alertDiv.remove();
        }, 5000);
    }
}

function showLoading(element) {
    element.innerHTML = '<div class="loading">Loading...</div>';
}

function showEmpty(element, message) {
    element.innerHTML = `<div class="empty-state">${message}</div>`;
}

// Markdown-like text formatting (simple version)
function formatText(text) {
    if (!text) return '';
    
    // Convert newlines to paragraphs
    return text.split('\n\n').map(para => {
        // Convert inline code
        para = para.replace(/`([^`]+)`/g, '<code>$1</code>');
        
        // Convert bold
        para = para.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
        
        // Convert italic
        para = para.replace(/\*([^*]+)\*/g, '<em>$1</em>');
        
        return `<p>${para}</p>`;
    }).join('');
}

// Protect routes that require authentication
function requireAuth() {
    if (!Auth.isAuthenticated()) {
        window.location.href = '/login.html';
    }
}

// Search functionality
function setupSearch() {
    const searchForm = document.getElementById('search-form');
    if (searchForm) {
        searchForm.addEventListener('submit', (e) => {
            e.preventDefault();
            const query = document.getElementById('search-input').value;
            window.location.href = `/index.html?search=${encodeURIComponent(query)}`;
        });
    }
}

document.addEventListener('DOMContentLoaded', setupSearch);
