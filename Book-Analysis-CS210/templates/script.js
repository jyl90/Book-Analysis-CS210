// Format numbers with commas
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

// Show notification
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            ${message}
            <button class="notification-close">&times;</button>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    notification.querySelector('.notification-close').addEventListener('click', () => {
        notification.remove();
    });
    
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
    
    if (!document.querySelector('#notification-styles')) {
        const style = document.createElement('style');
        style.id = 'notification-styles';
        style.textContent = `
            .notification {
                position: fixed;
                top: 20px;
                right: 20px;
                z-index: 1000;
                min-width: 300px;
                max-width: 500px;
                background: white;
                border-radius: 5px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.2);
                border: 1px solid #ddd;
            }
            .notification-content {
                padding: 15px;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }
            .notification-close {
                background: none;
                border: none;
                font-size: 20px;
                cursor: pointer;
                color: #666;
                padding: 0;
                margin-left: 10px;
            }
        `;
        document.head.appendChild(style);
    }
}

// Validate form inputs
function validateForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return true;
    
    const inputs = form.querySelectorAll('input[required], select[required], textarea[required]');
    let isValid = true;
    
    inputs.forEach(input => {
        if (!input.value.trim()) {
            input.style.borderColor = '#e74c3c';
            isValid = false;
        } 
        else {
            input.style.borderColor = '';
        }
    });
    
    return isValid;
}

// Update dashboard stats
async function updateDashboardStats() {
    try {
        const response = await fetch('/stats');
        const data = await response.json();
        
        const statCards = document.querySelectorAll('.stat-card .number');
        if (statCards.length >= 3) {
            statCards[0].textContent = formatNumber(data.total);
            statCards[1].textContent = data.avg_rating + ' ★';
            statCards[2].textContent = data.categories;
        }
        
        return data;
    } 
    catch (error) {
        console.error('Error updating stats:', error);
        return null;
    }
}

// Initialize page
document.addEventListener('DOMContentLoaded', function() {
    console.log('Book Analysis System loaded');
    
    // Update stats on dashboard
    if (window.location.pathname === '/') {
        updateDashboardStats();
        setInterval(updateDashboardStats, 30000);
    }
    
    // Add form validation
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!validateForm(this.id)) {
                e.preventDefault();
                showNotification('Please fill in all required fields', 'error');
            }
        });
    });
});