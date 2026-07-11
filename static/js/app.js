function getToken() {
    return localStorage.getItem('session_token');
}

function getUsername() {
    return localStorage.getItem('username');
}

function getRole() {
    return localStorage.getItem('role');
}

function setSession(username, role, token) {
    localStorage.setItem('session_token', token);
    localStorage.setItem('username', username);
    localStorage.setItem('role', role);
}

function clearSession() {
    localStorage.removeItem('session_token');
    localStorage.removeItem('username');
    localStorage.removeItem('role');
}

function logout() {
    clearSession();
    window.location.href = '/login/';
}

function requireAuth() {
    if (!getToken()) {
        window.location.href = '/login/';
        return false;
    }
    return true;
}

function requireAdmin() {
    if (!requireAuth()) return false;
    if (getRole() !== 'admin') {
        window.location.href = '/';
        return false;
    }
    return true;
}

function apiFetch(url, options) {
    options = options || {};
    const headers = Object.assign({}, options.headers);
    const token = getToken();
    if (token) headers['Authorization'] = 'Bearer ' + token;
    const csrfMeta = document.querySelector('meta[name="csrf-token"]');
    if (csrfMeta) headers['X-CSRFToken'] = csrfMeta.content;

    return fetch(url, Object.assign({}, options, { headers })).then((response) => {
        if (response.status === 401) {
            clearSession();
            window.location.href = '/login/';
        }
        return response;
    });
}

function apiJson(url, options) {
    return apiFetch(url, options).then((response) =>
        response.json().catch(() => ({})).then((body) => {
            if (!response.ok) {
                throw new Error(body.error || 'Request failed');
            }
            return body;
        })
    );
}

function initNav() {
    const authed = !!getToken();
    const role = getRole();

    document.querySelectorAll('.nav-authed').forEach((el) => {
        el.style.display = authed ? '' : 'none';
    });
    document.querySelectorAll('.nav-guest').forEach((el) => {
        el.style.display = authed ? 'none' : '';
    });
    document.querySelectorAll('.nav-admin-only').forEach((el) => {
        el.style.display = authed && role === 'admin' ? '' : 'none';
    });

    const username = getUsername() || '';

    const usernameEl = document.getElementById('nav-username');
    if (usernameEl) usernameEl.textContent = username;

    const roleEl = document.getElementById('nav-role');
    if (roleEl) roleEl.textContent = role || '';

    const avatarEl = document.getElementById('nav-avatar');
    if (avatarEl) avatarEl.textContent = username.slice(0, 2) || '?';

    const logoutBtn = document.getElementById('logout-btn');
    if (logoutBtn) logoutBtn.addEventListener('click', logout);

    highlightActiveNav();
    initSidebarToggle();
}

function highlightActiveNav() {
    const path = window.location.pathname;
    document.querySelectorAll('.nav-links a').forEach((link) => {
        const href = link.getAttribute('href');
        const isActive = href === '/'
            ? path === '/'
            : path === href || path.startsWith(href);
        link.classList.toggle('active', isActive);
    });
}

function initSidebarToggle() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebar-overlay');
    const menuBtn = document.getElementById('menu-btn');
    if (!sidebar || !menuBtn) return;

    const open = () => {
        sidebar.classList.add('open');
        if (overlay) overlay.classList.add('open');
    };
    const close = () => {
        sidebar.classList.remove('open');
        if (overlay) overlay.classList.remove('open');
    };

    menuBtn.addEventListener('click', open);
    if (overlay) overlay.addEventListener('click', close);
    sidebar.querySelectorAll('a').forEach((link) => link.addEventListener('click', close));
}

document.addEventListener('DOMContentLoaded', initNav);
