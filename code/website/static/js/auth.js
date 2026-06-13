/**
 * HeartGuard AI — Authentication JavaScript
 * Handles login and signup form submissions
 */

document.addEventListener('DOMContentLoaded', () => {

    // ── Login Form ──────────────────────────────────────────────────────────
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const btn = document.getElementById('loginBtn');
            const errorEl = document.getElementById('loginError');

            const email = document.getElementById('email').value.trim();
            const password = document.getElementById('password').value;

            if (!email || !password) {
                showError(errorEl, 'Please fill in all fields.');
                return;
            }

            btn.disabled = true;
            btn.innerHTML = '<span class="spinner"></span> Signing in...';
            errorEl.style.display = 'none';

            try {
                const { ok, data } = await apiRequest('/api/login', 'POST', { email, password });
                if (ok) {
                    showToast(`Welcome back, ${data.name}!`, 'success');
                    setTimeout(() => window.location.href = '/', 500);
                } else {
                    showError(errorEl, data.error || 'Login failed. Please try again.');
                    btn.disabled = false;
                    btn.textContent = 'Sign In';
                }
            } catch (err) {
                showError(errorEl, 'Connection error. Please try again.');
                btn.disabled = false;
                btn.textContent = 'Sign In';
            }
        });
    }

    // ── Signup Form ─────────────────────────────────────────────────────────
    const signupForm = document.getElementById('signupForm');
    if (signupForm) {
        signupForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const btn = document.getElementById('signupBtn');
            const errorEl = document.getElementById('signupError');

            const name = document.getElementById('name').value.trim();
            const email = document.getElementById('email').value.trim();
            const password = document.getElementById('password').value;
            const confirmPassword = document.getElementById('confirmPassword').value;

            // Validation
            if (!name || !email || !password || !confirmPassword) {
                showError(errorEl, 'Please fill in all fields.');
                return;
            }

            if (password.length < 6) {
                showError(errorEl, 'Password must be at least 6 characters.');
                return;
            }

            if (password !== confirmPassword) {
                showError(errorEl, 'Passwords do not match.');
                return;
            }

            btn.disabled = true;
            btn.innerHTML = '<span class="spinner"></span> Creating account...';
            errorEl.style.display = 'none';

            try {
                const { ok, data } = await apiRequest('/api/signup', 'POST', { name, email, password });
                if (ok) {
                    showToast('Account created successfully!', 'success');
                    setTimeout(() => window.location.href = '/', 500);
                } else {
                    showError(errorEl, data.error || 'Signup failed. Please try again.');
                    btn.disabled = false;
                    btn.textContent = 'Create Account';
                }
            } catch (err) {
                showError(errorEl, 'Connection error. Please try again.');
                btn.disabled = false;
                btn.textContent = 'Create Account';
            }
        });
    }

    function showError(el, message) {
        if (el) {
            el.textContent = message;
            el.style.display = 'block';
        }
    }
});
