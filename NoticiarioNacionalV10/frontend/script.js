// Configuração da API
const API_BASE_URL = 'http://localhost:5000/api';

// Estado da aplicação
let currentPage = 1;
let currentCategory = 'all';
let currentSearch = '';
let currentSort = 'newest';
let totalPages = 1;

// Elementos DOM
const elements = {
    loading: document.getElementById('loading'),
    newsGrid: document.getElementById('newsGrid'),
    pagination: document.getElementById('pagination'),
    searchInput: document.getElementById('searchInput'),
    searchBtn: document.getElementById('searchBtn'),
    sortSelect: document.getElementById('sortSelect'),
    sectionTitle: document.getElementById('sectionTitle'),
    totalNoticias: document.getElementById('totalNoticias'),
    ultimaAtualizacao: document.getElementById('ultimaAtualizacao'),
    updateBtn: document.getElementById('updateBtn'),
    newsModal: document.getElementById('newsModal'),
    modalContent: document.getElementById('modalContent')
};

// Inicialização
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    loadNews();
    loadStats();
});

// Event Listeners
function initializeEventListeners() {
    // Navegação por categoria
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const category = this.getAttribute('data-category');
            setActiveCategory(this, category);
        });
    });

    // Busca
    elements.searchBtn.addEventListener('click', performSearch);
    elements.searchInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            performSearch();
        }
    });

    // Ordenação
    elements.sortSelect.addEventListener('change', function() {
        currentSort = this.value;
        currentPage = 1;
        loadNews();
    });

    // Botão de atualização
    elements.updateBtn.addEventListener('click', function() {
        this.innerHTML = '<i class="fas fa-sync-alt fa-spin"></i> Atualizando...';
        this.disabled = true;
        runScraper();
    });

    // Modal
    elements.newsModal.addEventListener('click', function(e) {
        if (e.target === this) {
            closeModal();
        }
    });

    document.querySelector('.close').addEventListener('click', closeModal);

    // Esc para fechar modal
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            closeModal();
        }
    });
}

// Funções de navegação
function setActiveCategory(element, category) {
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });
    element.classList.add('active');
    
    currentCategory = category;
    currentPage = 1;
    currentSearch = '';
    elements.searchInput.value = '';
    
    updateSectionTitle(category);
    loadNews();
}

function updateSectionTitle(category) {
    const titles = {
        'all': 'Últimas Notícias',
        'politica': 'Política',
        'economia': 'Economia',
        'mundo': 'Mundo',
        'tecnologia': 'Tecnologia',
        'saude': 'Saúde'
    };
    elements.sectionTitle.textContent = titles[category] || 'Notícias';
}

function performSearch() {
    currentSearch = elements.searchInput.value.trim();
    currentPage = 1;
    currentCategory = 'all';
    
    // Remove active de todas as categorias
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });
    document.querySelector('[data-category="all"]').classList.add('active');
    
    if (currentSearch) {
        elements.sectionTitle.textContent = `Resultados para: "${currentSearch}"`;
    } else {
        elements.sectionTitle.textContent = 'Últimas Notícias';
    }
    
    loadNews();
}

// Funções de carregamento de dados
async function loadNews() {
    showLoading(true);
    
    try {
        const params = new URLSearchParams({
            page: currentPage,
            per_page: 12
        });
        
        if (currentSearch) {
            params.append('search', currentSearch);
        }
        
        const response = await fetch(`${API_BASE_URL}/noticias?${params}`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Filtra por categoria se não for 'all'
        let filteredNews = data.noticias;
        if (currentCategory !== 'all') {
            filteredNews = data.noticias.filter(noticia => 
                noticia.url.includes(`/${currentCategory}/`) ||
                noticia.palavras_chave.toLowerCase().includes(currentCategory) ||
                noticia.titulo.toLowerCase().includes(currentCategory)
            );
        }
        
        // Ordena as notícias
        if (currentSort === 'oldest') {
            filteredNews.sort((a, b) => new Date(a.data_publicacao) - new Date(b.data_publicacao));
        } else {
            filteredNews.sort((a, b) => new Date(b.data_publicacao) - new Date(a.data_publicacao));
        }
        
        totalPages = data.total_pages;
        displayNews(filteredNews);
        displayPagination(data.page, totalPages);
        
    } catch (error) {
        console.error('Erro ao carregar notícias:', error);
        displayError('Erro ao carregar notícias. Verifique se a API está rodando.');
    } finally {
        showLoading(false);
    }
}

async function loadStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/stats`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        elements.totalNoticias.textContent = data.total_noticias || 0;
        elements.ultimaAtualizacao.textContent = new Date().toLocaleString('pt-BR');
        
    } catch (error) {
        console.error('Erro ao carregar estatísticas:', error);
        elements.totalNoticias.textContent = '--';
        elements.ultimaAtualizacao.textContent = '--';
    }
}

async function runScraper() {
    try {
        const response = await fetch(`${API_BASE_URL}/scraper/run`, {
            method: 'POST'
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Aguarda um pouco e recarrega os dados
        setTimeout(() => {
            loadNews();
            loadStats();
            elements.updateBtn.innerHTML = '<i class="fas fa-sync-alt"></i> Atualizar';
            elements.updateBtn.disabled = false;
        }, 3000);
        
    } catch (error) {
        console.error('Erro ao executar scraper:', error);
        elements.updateBtn.innerHTML = '<i class="fas fa-sync-alt"></i> Erro';
        setTimeout(() => {
            elements.updateBtn.innerHTML = '<i class="fas fa-sync-alt"></i> Atualizar';
            elements.updateBtn.disabled = false;
        }, 2000);
    }
}

// Funções de exibição
function displayNews(news) {
    if (!news || news.length === 0) {
        elements.newsGrid.innerHTML = `
            <div class="no-news">
                <i class="fas fa-newspaper" style="font-size: 3rem; color: #666; margin-bottom: 1rem;"></i>
                <h3>Nenhuma notícia encontrada</h3>
                <p>Tente buscar por outros termos ou categorias.</p>
            </div>
        `;
        return;
    }
    
    elements.newsGrid.innerHTML = news.map(noticia => createNewsCard(noticia)).join('');
}

function createNewsCard(noticia) {
    const date = new Date(noticia.data_publicacao);
    const formattedDate = date.toLocaleDateString('pt-BR', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
    
    const excerpt = noticia.texto.length > 150 
        ? noticia.texto.substring(0, 150) + '...' 
        : noticia.texto;
    
    const keywords = noticia.palavras_chave 
        ? noticia.palavras_chave.split(',').slice(0, 3).map(keyword => 
            `<span class="keyword-tag">${keyword.trim()}</span>`
          ).join('')
        : '';
    
    return `
        <article class="news-card" onclick="openNewsModal(${noticia.id})">
            <div class="news-card-header">
                <div class="news-meta">
                    <span class="news-source">${noticia.fonte}</span>
                    <span class="news-date">${formattedDate}</span>
                </div>
                <h3 class="news-title">${noticia.titulo}</h3>
            </div>
            <div class="news-content">
                <p class="news-excerpt">${excerpt}</p>
                <div class="news-keywords">
                    ${keywords}
                </div>
                <a href="#" class="read-more">
                    Ler mais <i class="fas fa-arrow-right"></i>
                </a>
            </div>
        </article>
    `;
}

function displayPagination(currentPage, totalPages) {
    if (totalPages <= 1) {
        elements.pagination.innerHTML = '';
        return;
    }
    
    let paginationHTML = '';
    
    // Botão anterior
    paginationHTML += `
        <button onclick="changePage(${currentPage - 1})" ${currentPage <= 1 ? 'disabled' : ''}>
            <i class="fas fa-chevron-left"></i> Anterior
        </button>
    `;
    
    // Números das páginas
    const startPage = Math.max(1, currentPage - 2);
    const endPage = Math.min(totalPages, currentPage + 2);
    
    if (startPage > 1) {
        paginationHTML += `<button onclick="changePage(1)">1</button>`;
        if (startPage > 2) {
            paginationHTML += `<span>...</span>`;
        }
    }
    
    for (let i = startPage; i <= endPage; i++) {
        paginationHTML += `
            <button onclick="changePage(${i})" ${i === currentPage ? 'class="active"' : ''}>
                ${i}
            </button>
        `;
    }
    
    if (endPage < totalPages) {
        if (endPage < totalPages - 1) {
            paginationHTML += `<span>...</span>`;
        }
        paginationHTML += `<button onclick="changePage(${totalPages})">${totalPages}</button>`;
    }
    
    // Botão próximo
    paginationHTML += `
        <button onclick="changePage(${currentPage + 1})" ${currentPage >= totalPages ? 'disabled' : ''}>
            Próximo <i class="fas fa-chevron-right"></i>
        </button>
    `;
    
    elements.pagination.innerHTML = paginationHTML;
}

function displayError(message) {
    elements.newsGrid.innerHTML = `
        <div class="error-message" style="text-align: center; padding: 3rem; color: #dc2626;">
            <i class="fas fa-exclamation-triangle" style="font-size: 3rem; margin-bottom: 1rem;"></i>
            <h3>Erro</h3>
            <p>${message}</p>
        </div>
    `;
}

// Funções de modal
async function openNewsModal(noticiaId) {
    try {
        const response = await fetch(`${API_BASE_URL}/noticia/${noticiaId}`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const noticia = await response.json();
        
        const date = new Date(noticia.data_publicacao);
        const formattedDate = date.toLocaleDateString('pt-BR', {
            day: '2-digit',
            month: '2-digit',
            year: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
        
        const keywords = noticia.palavras_chave 
            ? noticia.palavras_chave.split(',').map(keyword => 
                `<span class="keyword-tag">${keyword.trim()}</span>`
              ).join('')
            : '';
        
        elements.modalContent.innerHTML = `
            <h2 class="modal-title">${noticia.titulo}</h2>
            <div class="modal-meta">
                <span class="news-source">${noticia.fonte}</span>
                <span class="news-date">${formattedDate}</span>
            </div>
            <div class="modal-text">${noticia.texto}</div>
            <div class="modal-keywords">
                ${keywords}
            </div>
            <a href="${noticia.url}" target="_blank" class="modal-link">
                Ver notícia original <i class="fas fa-external-link-alt"></i>
            </a>
        `;
        
        elements.newsModal.style.display = 'block';
        document.body.style.overflow = 'hidden';
        
    } catch (error) {
        console.error('Erro ao carregar notícia:', error);
        alert('Erro ao carregar a notícia completa.');
    }
}

function closeModal() {
    elements.newsModal.style.display = 'none';
    document.body.style.overflow = 'auto';
}

// Funções de navegação
function changePage(page) {
    if (page >= 1 && page <= totalPages) {
        currentPage = page;
        loadNews();
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
}

// Funções utilitárias
function showLoading(show) {
    elements.loading.style.display = show ? 'flex' : 'none';
    elements.newsGrid.style.display = show ? 'none' : 'grid';
}

// Função para verificar se a API está rodando
async function checkAPIHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        return response.ok;
    } catch (error) {
        return false;
    }
}

// Verificação inicial da API
checkAPIHealth().then(isHealthy => {
    if (!isHealthy) {
        displayError('API não está rodando. Inicie o servidor backend primeiro.');
    }
});

