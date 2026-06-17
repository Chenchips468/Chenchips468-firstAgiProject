// State Management
let releaseUpdates = []; // Parsed individual updates
let activeFilter = 'all';
let searchQuery = '';

// DOM Elements
const notesGrid = document.getElementById('notes-grid');
const notesSkeleton = document.getElementById('notes-skeleton');
const notesEmpty = document.getElementById('notes-empty');
const searchInput = document.getElementById('search-input');
const searchClearBtn = document.getElementById('search-clear-btn');
const refreshBtn = document.getElementById('refresh-btn');
const spinner = document.getElementById('spinner');
const btnText = refreshBtn.querySelector('.btn-text');
const filterChips = document.getElementById('filter-chips');
const resetFiltersBtn = document.getElementById('reset-filters-btn');

// Metrics Elements
const countAllEl = document.getElementById('count-all');
const countFeaturesEl = document.getElementById('count-features');
const countAnnouncementsEl = document.getElementById('count-announcements');
const countFixesEl = document.getElementById('count-fixes');

// Theme Toggle
const themeToggle = document.getElementById('theme-toggle');
const sunIcon = document.getElementById('sun-icon');
const moonIcon = document.getElementById('moon-icon');

// Modal Elements
const tweetModal = document.getElementById('tweet-modal');
const tweetText = document.getElementById('tweet-text');
const charCount = document.getElementById('char-count');
const closeModalBtn = document.getElementById('close-modal-btn');
const cancelTweetBtn = document.getElementById('cancel-tweet-btn');
const confirmTweetBtn = document.getElementById('confirm-tweet-btn');
const hashtagChips = document.querySelectorAll('.tag-chip');

/* ----------------------------------------------------
   Atom Feed Content Parser (HTML Splitter)
   ---------------------------------------------------- */
function parseEntryContent(contentHtml, dateFormatted, entryId) {
    const parser = new DOMParser();
    const doc = parser.parseFromString(contentHtml, 'text/html');
    const updates = [];
    
    let currentType = 'General';
    let currentNodes = [];
    
    // Convert body children to array for easier processing
    const childNodes = Array.from(doc.body.childNodes);
    
    childNodes.forEach((node) => {
        if (node.nodeType === Node.ELEMENT_NODE && node.tagName === 'H3') {
            // If we already collected nodes, save them as a previous update
            if (currentNodes.length > 0) {
                const tempDiv = document.createElement('div');
                currentNodes.forEach(n => tempDiv.appendChild(n.cloneNode(true)));
                
                updates.push({
                    type: currentType,
                    html: tempDiv.innerHTML,
                    text: tempDiv.textContent.replace(/\s+/g, ' ').trim(),
                    date: dateFormatted,
                    id: `${entryId}-${updates.length}`
                });
            }
            // Start collecting for the new type header
            currentType = node.textContent.trim();
            currentNodes = [];
        } else {
            // Keep collecting elements/text for current header
            currentNodes.push(node);
        }
    });
    
    // Save the final update block
    if (currentNodes.length > 0) {
        const tempDiv = document.createElement('div');
        currentNodes.forEach(n => tempDiv.appendChild(n.cloneNode(true)));
        
        updates.push({
            type: currentType,
            html: tempDiv.innerHTML,
            text: tempDiv.textContent.replace(/\s+/g, ' ').trim(),
            date: dateFormatted,
            id: `${entryId}-${updates.length}`
        });
    }
    
    return updates;
}

/* ----------------------------------------------------
   Core API Fetch & Rendering
   ---------------------------------------------------- */
async function loadReleaseNotes(forceRefresh = false) {
    // Show Loading state
    notesGrid.classList.add('hide');
    notesEmpty.classList.add('hide');
    notesSkeleton.classList.remove('hide');
    
    if (forceRefresh) {
        spinner.style.display = 'inline-block';
        btnText.textContent = 'Fetching...';
        refreshBtn.disabled = true;
    }
    
    try {
        const response = await fetch(`/api/release-notes${forceRefresh ? '?refresh=true' : ''}`);
        if (!response.ok) {
            throw new Error(`Server returned status ${response.status}`);
        }
        
        const rawEntries = await response.json();
        
        // Clear old list
        releaseUpdates = [];
        
        // Parse raw entries into individual modular updates
        rawEntries.forEach((entry) => {
            const parsedNotes = parseEntryContent(entry.content, entry.title, entry.id);
            releaseUpdates.push(...parsedNotes);
        });
        
        console.log(`Parsed ${releaseUpdates.length} updates from ${rawEntries.length} daily logs.`);
        
        // Render & Update Stats
        updateMetrics();
        renderUpdates();
        
    } catch (error) {
        console.error('Error fetching release notes:', error);
        notesGrid.innerHTML = `
            <div class="empty-state">
                <p style="color: #ef4444; font-weight: 600;">⚠️ Error fetching release notes: ${error.message}</p>
                <button onclick="loadReleaseNotes(true)" class="btn btn-outline" style="margin-top: 15px;">Retry Fetch</button>
            </div>
        `;
        notesGrid.classList.remove('hide');
        notesSkeleton.classList.add('hide');
    } finally {
        if (forceRefresh) {
            spinner.style.display = 'none';
            btnText.textContent = 'Refresh Feed';
            refreshBtn.disabled = false;
        }
    }
}

function renderUpdates() {
    notesSkeleton.classList.add('hide');
    
    // Filter updates
    const filtered = releaseUpdates.filter(item => {
        // Category filter matching
        const matchesCategory = activeFilter === 'all' || item.type.toLowerCase() === activeFilter.toLowerCase();
        
        // Search query matching
        const matchesSearch = searchQuery === '' || 
            item.type.toLowerCase().includes(searchQuery) ||
            item.text.toLowerCase().includes(searchQuery) ||
            item.date.toLowerCase().includes(searchQuery);
            
        return matchesCategory && matchesSearch;
    });
    
    // Empty state handling
    if (filtered.length === 0) {
        notesGrid.classList.add('hide');
        notesEmpty.classList.remove('hide');
        return;
    }
    
    notesEmpty.classList.add('hide');
    
    // Render Card HTML
    notesGrid.innerHTML = filtered.map(item => {
        const typeClass = getBadgeClass(item.type);
        
        return `
            <article class="note-card" id="${item.id}">
                <div>
                    <div class="card-header">
                        <span class="badge ${typeClass}">${item.type}</span>
                        <span class="card-date">${item.date}</span>
                    </div>
                    
                    <div class="card-body">
                        ${item.html}
                    </div>
                </div>
                
                <div class="card-footer">
                    <button class="btn-tweet" onclick="openTweetComposer('${item.id}')" title="Share update to X / Twitter">
                        <svg class="x-logo-icon" viewBox="0 0 24 24" fill="currentColor">
                            <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/>
                        </svg>
                        Tweet Update
                    </button>
                </div>
            </article>
        `;
    }).join('');
    
    notesGrid.classList.remove('hide');
}

function getBadgeClass(type) {
    const t = type.toLowerCase();
    if (t.includes('feature')) return 'badge-feature';
    if (t.includes('announcement')) return 'badge-announcement';
    if (t.includes('change') || t.includes('modify')) return 'badge-changed';
    if (t.includes('fix')) return 'badge-fixed';
    if (t.includes('deprecat')) return 'badge-deprecated';
    return 'badge-general';
}

function updateMetrics() {
    countAllEl.textContent = releaseUpdates.length;
    
    const features = releaseUpdates.filter(item => item.type.toLowerCase().includes('feature')).length;
    const announcements = releaseUpdates.filter(item => item.type.toLowerCase().includes('announcement')).length;
    const fixes = releaseUpdates.filter(item => 
        item.type.toLowerCase().includes('fix') || 
        item.type.toLowerCase().includes('change')
    ).length;
    
    countFeaturesEl.textContent = features;
    countAnnouncementsEl.textContent = announcements;
    countFixesEl.textContent = fixes;
}

/* ----------------------------------------------------
   Tweet / X Composer Modal Functions
   ---------------------------------------------------- */
window.openTweetComposer = function(updateId) {
    const item = releaseUpdates.find(u => u.id === updateId);
    if (!item) return;
    
    // Format a clean, structured preview tweet
    const maxDescLength = 160;
    let desc = item.text;
    if (desc.length > maxDescLength) {
        desc = desc.substring(0, maxDescLength) + '...';
    }
    
    const tweetTemplate = `📢 BigQuery Update | ${item.date}\n\n💡 [${item.type}]: ${desc}\n\n#GCP #BigQuery`;
    
    tweetText.value = tweetTemplate;
    updateCharCount();
    
    tweetModal.classList.remove('hide');
    document.body.style.overflow = 'hidden'; // Lock scrolling
}

function closeTweetComposer() {
    tweetModal.classList.add('hide');
    document.body.style.overflow = ''; // Unlock scrolling
}

function updateCharCount() {
    const len = tweetText.value.length;
    charCount.textContent = `${len} / 280`;
    
    charCount.className = 'char-counter';
    if (len >= 250 && len <= 280) {
        charCount.classList.add('limit-warning');
    } else if (len > 280) {
        charCount.classList.add('limit-error');
    }
}

// Append Hashtag helper
hashtagChips.forEach(chip => {
    chip.addEventListener('click', () => {
        const tag = chip.getAttribute('data-tag');
        if (!tweetText.value.includes(tag)) {
            tweetText.value = tweetText.value.trim() + ' ' + tag;
            updateCharCount();
            tweetText.focus();
        }
    });
});

/* ----------------------------------------------------
   Event Listeners
   ---------------------------------------------------- */

// Search input listener
searchInput.addEventListener('input', (e) => {
    searchQuery = e.target.value.toLowerCase().trim();
    if (searchQuery.length > 0) {
        searchClearBtn.classList.remove('hide');
    } else {
        searchClearBtn.classList.add('hide');
    }
    renderUpdates();
});

// Clear Search box
searchClearBtn.addEventListener('click', () => {
    searchInput.value = '';
    searchQuery = '';
    searchClearBtn.classList.add('hide');
    renderUpdates();
    searchInput.focus();
});

// Category filtering click handler
filterChips.addEventListener('click', (e) => {
    if (e.target.classList.contains('chip')) {
        // Toggle active chip style
        filterChips.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
        e.target.classList.add('active');
        
        activeFilter = e.target.getAttribute('data-filter');
        renderUpdates();
    }
});

// Refresh button listener
refreshBtn.addEventListener('click', () => {
    loadReleaseNotes(true);
});

// Reset search and filters from empty state
resetFiltersBtn.addEventListener('click', () => {
    searchInput.value = '';
    searchQuery = '';
    searchClearBtn.classList.add('hide');
    
    filterChips.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
    filterChips.querySelector('[data-filter="all"]').classList.add('active');
    activeFilter = 'all';
    
    renderUpdates();
});

// Theme Switcher Toggle listener
themeToggle.addEventListener('click', () => {
    const isDark = document.body.classList.contains('dark-theme');
    if (isDark) {
        document.body.classList.replace('dark-theme', 'light-theme');
        sunIcon.classList.remove('hide');
        moonIcon.classList.add('hide');
        localStorage.setItem('theme', 'light');
    } else {
        document.body.classList.replace('light-theme', 'dark-theme');
        moonIcon.classList.remove('hide');
        sunIcon.classList.add('hide');
        localStorage.setItem('theme', 'dark');
    }
});

// Modal close actions
closeModalBtn.addEventListener('click', closeTweetComposer);
cancelTweetBtn.addEventListener('click', closeTweetComposer);
tweetModal.addEventListener('click', (e) => {
    if (e.target === tweetModal) closeTweetComposer();
});

// Live counting character lengths
tweetText.addEventListener('input', updateCharCount);

// Launch Twitter Web Intent on confirm
confirmTweetBtn.addEventListener('click', () => {
    const text = tweetText.value;
    if (text.length > 280) {
        alert("Oops! Your tweet exceeds the 280-character limit.");
        return;
    }
    const encodedText = encodeURIComponent(text);
    const twitterUrl = `https://twitter.com/intent/tweet?text=${encodedText}`;
    window.open(twitterUrl, '_blank');
    closeTweetComposer();
});

// Load stored theme on load
function loadStoredTheme() {
    const savedTheme = localStorage.getItem('theme') || 'dark';
    if (savedTheme === 'light') {
        document.body.classList.replace('dark-theme', 'light-theme');
        sunIcon.classList.remove('hide');
        moonIcon.classList.add('hide');
    } else {
        document.body.classList.add('dark-theme');
        moonIcon.classList.remove('hide');
        sunIcon.classList.add('hide');
    }
}

// Initial Load execution
loadStoredTheme();
loadReleaseNotes(false);
