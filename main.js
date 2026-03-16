document.addEventListener('DOMContentLoaded', () => {
    // Theme Toggle
    const themeToggleBtn = document.getElementById('theme-toggle');
    const currentTheme = localStorage.getItem('theme');
    
    if (currentTheme) {
        document.body.setAttribute('data-theme', currentTheme);
    } else {
        // Check system preference
        if(window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
            document.body.setAttribute('data-theme', 'dark');
        }
    }

    if(themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            if(document.body.getAttribute('data-theme') === 'dark') {
                document.body.removeAttribute('data-theme');
                localStorage.setItem('theme', 'light');
            } else {
                document.body.setAttribute('data-theme', 'dark');
                localStorage.setItem('theme', 'dark');
            }
        });
    }
    
    // Add to cart functionality
    const addToCartBtns = document.querySelectorAll('.add-to-cart-btn');
    addToCartBtns.forEach(btn => {
        btn.addEventListener('click', async (e) => {
            e.preventDefault();
            const productId = btn.getAttribute('data-product-id');
            btn.classList.add('animate-pop');
            
            try {
                const res = await fetch('/api/cart/add', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ product_id: productId })
                });
                
                const data = await res.json();
                
                setTimeout(() => btn.classList.remove('animate-pop'), 300);
                
                if(data.success) {
                    showToast('Success', 'Item added to cart!', 'success');
                    // Optional: update cart counter
                } else {
                    if(data.message === 'Please login first') {
                        window.location.href = '/auth/login';
                    } else {
                        showToast('Error', data.message || 'Failed to add item', 'error');
                    }
                }
            } catch(err) {
                console.error(err);
                showToast('Error', 'Network error', 'error');
            }
        });
    });
});

// Toast System
function showToast(title, message, type='info') {
    let toastContainer = document.getElementById('toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.style.cssText = `
            position: fixed;
            bottom: 20px;
            right: 20px;
            z-index: 9999;
            display: flex;
            flex-direction: column;
            gap: 10px;
        `;
        document.body.appendChild(toastContainer);
    }

    const toast = document.createElement('div');
    toast.className = 'toast';
    
    const bgColor = type === 'success' ? '#388e3c' : (type === 'error' ? '#d32f2f' : '#2874f0');
    
    toast.style.cssText = `
        background: ${bgColor};
        color: white;
        padding: 15px 25px;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        display: flex;
        flex-direction: column;
        min-width: 250px;
    `;
    
    toast.innerHTML = `
        <strong style="font-family: 'Outfit'; font-size: 1.1rem; margin-bottom: 5px;">${title}</strong>
        <span style="font-size: 0.9rem; opacity: 0.9;">${message}</span>
    `;

    toastContainer.appendChild(toast);

    setTimeout(() => {
        toast.classList.add('hiding');
        toast.addEventListener('animationend', () => {
            toast.remove();
        });
    }, 3000);
}
