/**
 * app.js — Lógica JavaScript do Agregador de Notícias
 * Comunicação com o backend Flask via fetch()
 */

// ── API Helper ──────────────────────────────────────────────────────
async function api(endpoint, options = {}) {
    const defaults = {
        headers: { 'Content-Type': 'application/json' },
        credentials: 'same-origin'
    };
    const config = { ...defaults, ...options };
    if (options.body && typeof options.body === 'object') {
        config.body = JSON.stringify(options.body);
    }
    try {
        const res = await fetch(endpoint, config);
        const data = await res.json();
        return { ok: res.ok, status: res.status, data };
    } catch (err) {
        return { ok: false, status: 0, data: { error: 'Sem ligação ao servidor.' } };
    }
}

// ── Toast Notifications ─────────────────────────────────────────────
function showToast(message, type = 'success') {
    let container = document.querySelector('.toast-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'toast-container';
        document.body.appendChild(container);
    }
    const toast = document.createElement('div');
    const icons = { success: '✓', error: '✕', warning: '⚠' };
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `<span>${icons[type] || ''}</span> ${message}`;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease forwards';
        setTimeout(() => toast.remove(), 300);
    }, 3500);
}

// ── Theme Toggle ────────────────────────────────────────────────────
function initTheme() {
    const saved = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', saved);
    updateThemeIcon(saved);
}

function toggleTheme() {
    const current = document.documentElement.getAttribute('data-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('theme', next);
    updateThemeIcon(next);
}

function updateThemeIcon(theme) {
    const btn = document.getElementById('themeToggle');
    if (btn) btn.textContent = theme === 'dark' ? '☀️' : '🌙';
}

// ── Auth Helpers ────────────────────────────────────────────────────
async function checkAuth() {
    const res = await api('/api/auth/me');
    return res.ok ? res.data : { authenticated: false };
}

async function requireAuth() {
    const auth = await checkAuth();
    if (!auth.authenticated) {
        window.location.href = '/login.html';
        return null;
    }
    return auth.user;
}

function updateNavbar(user) {
    const authLinks = document.getElementById('authLinks');
    if (!authLinks) return;
    if (user) {
        authLinks.innerHTML = `
            <span class="user-name">👤 ${user.full_name.split(' ')[0]}</span>
            <a href="/index.html" class="${isPage('index') ? 'active' : ''}">Notícias</a>
            <a href="/favorites.html" class="${isPage('favorites') ? 'active' : ''}">Favoritos</a>
            <a href="/settings.html" class="${isPage('settings') ? 'active' : ''}">Definições</a>
            <button onclick="handleLogout()" class="btn btn-ghost btn-sm">Sair</button>
        `;
    } else {
        authLinks.innerHTML = `
            <a href="/login.html" class="${isPage('login') ? 'active' : ''}">Entrar</a>
            <a href="/register.html" class="btn btn-primary btn-sm">Registar</a>
        `;
    }
}

function isPage(name) {
    return window.location.pathname.includes(name);
}

async function handleLogout() {
    await api('/api/auth/logout', { method: 'POST' });
    showToast('Sessão terminada.');
    setTimeout(() => window.location.href = '/login.html', 500);
}

// ── Mobile Menu ─────────────────────────────────────────────────────
function toggleMenu() {
    const links = document.querySelector('.navbar-links');
    if (links) links.classList.toggle('open');
}

// ── Login Page ──────────────────────────────────────────────────────
async function initLoginPage() {
    const auth = await checkAuth();
    if (auth.authenticated) {
        window.location.href = '/index.html';
        return;
    }
    updateNavbar(null);

    const form = document.getElementById('loginForm');
    if (!form) return;
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const email = document.getElementById('email').value.trim();
        const password = document.getElementById('password').value;

        if (!email || !password) {
            showToast('Preencha todos os campos.', 'warning');
            return;
        }

        const res = await api('/api/auth/login', {
            method: 'POST',
            body: { email, password }
        });

        if (res.ok) {
            showToast('Login efectuado!');
            setTimeout(() => window.location.href = '/index.html', 500);
        } else {
            showToast(res.data.error || 'Erro no login.', 'error');
        }
    });
}

// ── Register Page ───────────────────────────────────────────────────
async function initRegisterPage() {
    const auth = await checkAuth();
    if (auth.authenticated) {
        window.location.href = '/index.html';
        return;
    }
    updateNavbar(null);

    const form = document.getElementById('registerForm');
    if (!form) return;
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const full_name = document.getElementById('fullName').value.trim();
        const email = document.getElementById('email').value.trim();
        const password = document.getElementById('password').value;
        const confirmPassword = document.getElementById('confirmPassword').value;

        if (!full_name || !email || !password || !confirmPassword) {
            showToast('Preencha todos os campos.', 'warning');
            return;
        }
        if (password !== confirmPassword) {
            showToast('As passwords não coincidem.', 'error');
            return;
        }
        if (password.length < 6) {
            showToast('A password deve ter no mínimo 6 caracteres.', 'warning');
            return;
        }

        const res = await api('/api/auth/register', {
            method: 'POST',
            body: { full_name, email, password }
        });

        if (res.ok) {
            showToast('Conta criada com sucesso!');
            setTimeout(() => window.location.href = '/login.html', 1000);
        } else {
            showToast(res.data.error || 'Erro no registo.', 'error');
        }
    });
}

// ── Onboarding Modal ────────────────────────────────────────────────
async function showOnboarding() {
    const catRes = await api('/api/news/categories');
    if (!catRes.ok) return false;

    const categories = catRes.data.categories;
    let selectedCats = new Set();

    const overlay = document.createElement('div');
    overlay.className = 'onboarding-overlay';
    overlay.id = 'onboardingOverlay';

    let chipsHtml = '';
    categories.forEach(cat => {
        chipsHtml += `<div class="category-chip" data-cat="${cat.name}" onclick="toggleChip(this)">
            <span class="chip-emoji">${cat.emoji}</span>
            <span>${cat.name}</span>
        </div>`;
    });

    overlay.innerHTML = `
        <div class="onboarding-modal">
            <h2>👋 Bem-vindo ao NewsAgg!</h2>
            <p class="modal-subtitle">Seleccione as categorias que mais lhe interessam para personalizar o seu feed de notícias.</p>
            <p class="modal-hint">Escolha pelo menos 1 categoria</p>
            <div class="category-chips">${chipsHtml}</div>
            <div class="onboarding-actions">
                <button class="btn btn-primary" id="onboardingBtn" onclick="saveOnboarding()" disabled>Começar a ler →</button>
            </div>
        </div>
    `;

    document.body.appendChild(overlay);
    return true;
}

function toggleChip(chip) {
    chip.classList.toggle('selected');
    const selected = document.querySelectorAll('.category-chip.selected');
    const btn = document.getElementById('onboardingBtn');
    if (btn) {
        btn.disabled = selected.length === 0;
        btn.textContent = selected.length > 0
            ? `Começar com ${selected.length} categoria${selected.length > 1 ? 's' : ''} →`
            : 'Começar a ler →';
    }
}

async function saveOnboarding() {
    const selected = document.querySelectorAll('.category-chip.selected');
    const categories = Array.from(selected).map(c => c.dataset.cat);

    if (categories.length === 0) {
        showToast('Seleccione pelo menos 1 categoria.', 'warning');
        return;
    }

    const res = await api('/api/preferences', {
        method: 'POST',
        body: { categories }
    });

    if (res.ok) {
        const overlay = document.getElementById('onboardingOverlay');
        if (overlay) {
            overlay.style.animation = 'fadeIn 0.3s ease reverse';
            setTimeout(() => overlay.remove(), 300);
        }
        showToast(`Preferências guardadas! Feed personalizado com ${categories.length} categorias.`);
        await loadNews();
    } else {
        showToast('Erro ao guardar preferências.', 'error');
    }
}

// ── Home Page (News Feed) ───────────────────────────────────────────
let currentCategory = null;
let currentNextPage = null;
let searchTimeout = null;

async function initHomePage() {
    const auth = await checkAuth();
    updateNavbar(auth.authenticated ? auth.user : null);

    await loadCategories();

    // Check onboarding for authenticated users
    if (auth.authenticated) {
        const prefRes = await api('/api/preferences');
        if (prefRes.ok && prefRes.data.preferences.length === 0) {
            await showOnboarding();
            return; // Don't load news yet, onboarding will trigger it
        }
    }

    await loadNews();
}

function handleSearch(input) {
    clearTimeout(searchTimeout);
    searchTimeout = setTimeout(() => {
        const query = input.value.trim();
        if (query.length >= 2) {
            currentNextPage = null;
            loadNews(false, query);
        } else if (query.length === 0) {
            currentNextPage = null;
            loadNews();
        }
    }, 500);
}

async function loadCategories() {
    const res = await api('/api/news/categories');
    if (!res.ok) return;

    const bar = document.getElementById('filterBar');
    if (!bar) return;

    let html = '<span class="filter-label">Categorias:</span>';
    html += `<button class="filter-btn active" onclick="filterNews(null, this)">Todas</button>`;
    res.data.categories.forEach(cat => {
        html += `<button class="filter-btn" onclick="filterNews('${cat.name}', this)">${cat.emoji} ${cat.name}</button>`;
    });
    bar.innerHTML = html;
}

async function filterNews(category, btn) {
    currentCategory = category;
    currentNextPage = null;

    // Clear search
    const searchInput = document.getElementById('searchInput');
    if (searchInput) searchInput.value = '';

    // Update active button
    document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
    if (btn) btn.classList.add('active');

    await loadNews();
}

async function loadNews(append = false, searchQuery = null) {
    const grid = document.getElementById('newsGrid');
    if (!grid) return;

    if (!append) {
        grid.innerHTML = '<div class="spinner-container"><div class="spinner"></div><p>A carregar notícias...</p></div>';
    }

    let url = '/api/news';
    const params = new URLSearchParams();
    if (currentCategory) params.set('category', currentCategory);
    if (currentNextPage && append) params.set('page', currentNextPage);
    if (searchQuery) params.set('q', searchQuery);
    if (params.toString()) url += '?' + params.toString();

    const res = await api(url);

    if (!append) grid.innerHTML = '';

    if (!res.ok || res.data.error && (!res.data.articles || res.data.articles.length === 0)) {
        grid.innerHTML = `<div class="empty-state"><div class="empty-icon">📡</div><h3>${res.data.error || 'Erro ao carregar notícias'}</h3><p>Tente novamente mais tarde.</p></div>`;
        updatePagination(null);
        updateFeedInfo(res.data);
        return;
    }

    const articles = res.data.articles || [];
    if (articles.length === 0) {
        grid.innerHTML = '<div class="empty-state"><div class="empty-icon">📰</div><h3>Nenhuma notícia encontrada</h3><p>Tente outra categoria ou pesquisa.</p></div>';
        updatePagination(null);
        updateFeedInfo(res.data);
        return;
    }

    // Batch sentiment analysis (1 request instead of N)
    const batchRes = await api('/api/ai/sentiment/batch', {
        method: 'POST',
        body: { articles: articles.map(a => ({ title: a.title, description: a.description })) }
    });
    const sentiments = batchRes.ok ? batchRes.data.sentiments : articles.map(() => ({ label: 'Neutra', emoji: '🟡' }));

    articles.forEach((article, i) => {
        grid.innerHTML += renderCard(article, sentiments[i]);
    });

    currentNextPage = res.data.nextPage;
    updatePagination(currentNextPage);
    updateFeedInfo(res.data, articles.length);
}

function updateFeedInfo(data, count) {
    const header = document.querySelector('.page-header p');
    if (!header) return;

    if (data.personalized) {
        header.innerHTML = `Feed personalizado com base nas suas preferências <span class="feed-badge">✨ Personalizado</span>`;
    } else if (data.search) {
        header.innerHTML = `Resultados da pesquisa${count ? ` — ${count} artigos encontrados` : ''}`;
    } else {
        header.innerHTML = `Notícias actualizadas com análise de sentimento inteligente${count ? ` — ${count} artigos` : ''}`;
    }
}

function renderCard(article, sentiment) {
    const sentimentClass = sentiment.label === 'Positiva' ? 'sentiment-positive' :
                           sentiment.label === 'Negativa' ? 'sentiment-negative' : 'sentiment-neutral';

    const image = article.image_url
        ? `<img class="card-image" src="${article.image_url}" alt="${article.title}" onerror="this.parentElement.innerHTML='<div class=\\'card-image-placeholder\\'>📰</div>'+this.parentElement.innerHTML.split('</img>')[1]; this.remove();">`
        : '<div class="card-image-placeholder">📰</div>';

    const date = article.published_at ? new Date(article.published_at).toLocaleDateString('pt-PT', { day: 'numeric', month: 'short', year: 'numeric' }) : '';

    return `
    <article class="card">
        ${image}
        <div class="card-body">
            <div class="card-meta">
                <span class="card-source">${article.source_name || article.source || 'Fonte desconhecida'}</span>
                <span>${date}</span>
            </div>
            <h3 class="card-title"><a href="${article.url}" target="_blank" rel="noopener">${article.title}</a></h3>
            <p class="card-description">${article.description || ''}</p>
            <div class="card-footer">
                <div style="display:flex; align-items:center; gap:0.5rem;">
                    <span class="sentiment-badge ${sentimentClass}">${sentiment.emoji} ${sentiment.label}</span>
                    ${article.category ? `<span class="category-badge">${article.category}</span>` : ''}
                </div>
                <button class="btn-fav" onclick="toggleFavorite(this, ${JSON.stringify(article).replace(/"/g, '&quot;')})" title="Adicionar aos favoritos">🤍</button>
            </div>
        </div>
    </article>`;
}

function updatePagination(nextPage) {
    const pag = document.getElementById('pagination');
    if (!pag) return;
    if (nextPage) {
        pag.innerHTML = '<button class="btn btn-outline" onclick="loadMore()">Carregar mais notícias</button>';
    } else {
        pag.innerHTML = '';
    }
}

async function loadMore() {
    await loadNews(true);
}

async function toggleFavorite(btn, article) {
    const auth = await checkAuth();
    if (!auth.authenticated) {
        showToast('Faça login para favoritar artigos.', 'warning');
        window.location.href = '/login.html';
        return;
    }

    const res = await api('/api/favorites', {
        method: 'POST',
        body: {
            url: article.url,
            title: article.title,
            description: article.description || '',
            source: article.source || '',
            published_at: article.published_at || '',
            image_url: article.image_url || null
        }
    });

    if (res.ok) {
        btn.textContent = '❤️';
        btn.classList.add('active');
        showToast('Artigo adicionado aos favoritos!');
    } else if (res.status === 409) {
        showToast('Este artigo já está nos favoritos.', 'warning');
    } else {
        showToast(res.data.error || 'Erro ao favoritar.', 'error');
    }
}

// ── Favorites Page ──────────────────────────────────────────────────
async function initFavoritesPage() {
    const user = await requireAuth();
    if (!user) return;
    updateNavbar(user);

    const grid = document.getElementById('favGrid');
    if (!grid) return;

    grid.innerHTML = '<div class="spinner-container"><div class="spinner"></div><p>A carregar favoritos...</p></div>';

    const res = await api('/api/favorites');
    grid.innerHTML = '';

    if (!res.ok) {
        grid.innerHTML = '<div class="empty-state"><div class="empty-icon">⚠️</div><h3>Erro ao carregar favoritos</h3></div>';
        return;
    }

    const favs = res.data.favorites || [];
    if (favs.length === 0) {
        grid.innerHTML = '<div class="empty-state"><div class="empty-icon">📌</div><h3>Nenhum favorito guardado</h3><p>Explore as notícias e guarde os artigos que gostar.</p></div>';
        return;
    }

    // Batch sentiment for favorites
    const batchRes = await api('/api/ai/sentiment/batch', {
        method: 'POST',
        body: { articles: favs.map(f => ({ title: f.title, description: f.description })) }
    });
    const sentiments = batchRes.ok ? batchRes.data.sentiments : favs.map(() => ({ label: 'Neutra', emoji: '🟡' }));

    favs.forEach((fav, i) => {
        grid.innerHTML += renderFavoriteCard(fav, sentiments[i]);
    });
}

function renderFavoriteCard(fav, sentiment) {
    const sentimentClass = sentiment.label === 'Positiva' ? 'sentiment-positive' :
                           sentiment.label === 'Negativa' ? 'sentiment-negative' : 'sentiment-neutral';

    const image = fav.image_url
        ? `<img class="card-image" src="${fav.image_url}" alt="${fav.title}" onerror="this.outerHTML='<div class=\\'card-image-placeholder\\'>📰</div>'">`
        : '<div class="card-image-placeholder">📰</div>';

    const date = fav.published_at ? new Date(fav.published_at).toLocaleDateString('pt-PT', { day: 'numeric', month: 'short', year: 'numeric' }) : '';

    return `
    <article class="card">
        ${image}
        <div class="card-body">
            <div class="card-meta">
                <span class="card-source">${fav.source || 'Fonte desconhecida'}</span>
                <span>${date}</span>
            </div>
            <h3 class="card-title"><a href="${fav.url}" target="_blank" rel="noopener">${fav.title}</a></h3>
            <p class="card-description">${fav.description || ''}</p>
            <div class="card-footer">
                <span class="sentiment-badge ${sentimentClass}">${sentiment.emoji} ${sentiment.label}</span>
                <button class="btn btn-danger btn-sm" onclick="removeFavorite(${fav.id}, this)">Remover</button>
            </div>
        </div>
    </article>`;
}

async function removeFavorite(id, btn) {
    const res = await api(`/api/favorites/${id}`, { method: 'DELETE' });
    if (res.ok) {
        const card = btn.closest('.card');
        card.style.opacity = '0';
        card.style.transform = 'scale(0.9)';
        setTimeout(() => card.remove(), 200);
        showToast('Artigo removido dos favoritos.');

        setTimeout(() => {
            const grid = document.getElementById('favGrid');
            if (grid && grid.children.length === 0) {
                grid.innerHTML = '<div class="empty-state"><div class="empty-icon">📌</div><h3>Nenhum favorito guardado</h3><p>Explore as notícias e guarde os artigos que gostar.</p></div>';
            }
        }, 250);
    } else {
        showToast(res.data.error || 'Erro ao remover.', 'error');
    }
}

// ── Settings Page ───────────────────────────────────────────────────
async function initSettingsPage() {
    const user = await requireAuth();
    if (!user) return;
    updateNavbar(user);

    const catRes = await api('/api/news/categories');
    const prefRes = await api('/api/preferences');

    const categories = catRes.ok ? catRes.data.categories : [];
    const userPrefs = prefRes.ok ? prefRes.data.preferences.map(p => p.category) : [];

    const grid = document.getElementById('settingsGrid');
    if (!grid) return;

    grid.innerHTML = '';
    categories.forEach(cat => {
        const checked = userPrefs.includes(cat.name);
        grid.innerHTML += `
        <label class="settings-item ${checked ? 'selected' : ''}">
            <input type="checkbox" value="${cat.name}" ${checked ? 'checked' : ''} onchange="toggleSettingsItem(this)">
            <span>${cat.emoji} ${cat.name}</span>
        </label>`;
    });
}

function toggleSettingsItem(checkbox) {
    const item = checkbox.closest('.settings-item');
    item.classList.toggle('selected', checkbox.checked);
}

async function saveSettings() {
    const checkboxes = document.querySelectorAll('#settingsGrid input[type="checkbox"]:checked');
    const categories = Array.from(checkboxes).map(cb => cb.value);

    const res = await api('/api/preferences', {
        method: 'POST',
        body: { categories }
    });

    if (res.ok) {
        showToast('Preferências guardadas! O seu feed será personalizado.');
    } else {
        showToast(res.data.error || 'Erro ao guardar preferências.', 'error');
    }
}

// ── Init ────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    initTheme();
});
