/**
 * Google Maps Business Extractor — Frontend Logic
 */

// ── State ──
let currentBusinesses = [];
let currentKeyword = "";
let currentLocation = "";
let currentPage = 1;
const pageSize = 50;

// ── DOM Elements ──
const searchForm = document.getElementById("searchForm");
const keywordInput = document.getElementById("keyword");
const locationInput = document.getElementById("location");
const searchBtn = document.getElementById("searchBtn");
const searchBtnText = document.getElementById("searchBtnText");

const resultsSection = document.getElementById("resultsSection");
const resultsBody = document.getElementById("resultsBody");
const totalBadge = document.getElementById("totalBadge");
const filterInput = document.getElementById("filterInput");
const emptyState = document.getElementById("emptyState");
const tableWrapper = document.getElementById("tableWrapper");
const paginationWrapper = document.getElementById("paginationWrapper");

const loadingOverlay = document.getElementById("loadingOverlay");
const loadingText = document.getElementById("loadingText");
const progressBar = document.getElementById("progressBar");
const progressText = document.getElementById("progressText");

const btnCSV = document.getElementById("btnCSV");
const btnExcel = document.getElementById("btnExcel");
const btnSheet = document.getElementById("btnSheet");
const btnClear = document.getElementById("btnClear");

const sheetModal = document.getElementById("sheetModal");
const sheetEmailInput = document.getElementById("sheetEmail");
const sheetSaveBtn = document.getElementById("sheetSaveBtn");
const sheetCancelBtn = document.getElementById("sheetCancelBtn");
const demoBanner = document.getElementById("demoBanner");
const modeLiveBtn = document.getElementById("modeLiveBtn");
const modeDemoBtn = document.getElementById("modeDemoBtn");
let searchMode = "live"; // default to live mode

// Mode selector listeners
modeLiveBtn.addEventListener("click", () => {
    searchMode = "live";
    modeLiveBtn.className = "px-4 py-1.5 text-xs font-bold rounded-lg transition-all bg-indigo-600 text-white shadow-md shadow-indigo-500/10";
    modeDemoBtn.className = "px-4 py-1.5 text-xs font-bold rounded-lg transition-all bg-slate-900 hover:bg-slate-800 text-slate-400";
    demoBanner.classList.add("hidden");
    showNotification("Switched to Live API Mode. Searches will use your .env key.", "info");
});

modeDemoBtn.addEventListener("click", () => {
    searchMode = "demo";
    modeDemoBtn.className = "px-4 py-1.5 text-xs font-bold rounded-lg transition-all bg-indigo-600 text-white shadow-md shadow-indigo-500/10";
    modeLiveBtn.className = "px-4 py-1.5 text-xs font-bold rounded-lg transition-all bg-slate-900 hover:bg-slate-800 text-slate-400";
    demoBanner.classList.remove("hidden");
    showNotification("Switched to Demo / Mock Mode. Searches will generate simulated data.", "info");
});


// ── Notifications ──
function showNotification(message, type = "info") {
    const existing = document.querySelectorAll(".notification");
    existing.forEach(n => n.remove());

    const div = document.createElement("div");
    div.className = `notification ${type}`;
    div.textContent = message;
    document.body.appendChild(div);

    requestAnimationFrame(() => {
        div.classList.add("show");
    });

    setTimeout(() => {
        div.classList.remove("show");
        setTimeout(() => div.remove(), 400);
    }, 4000);
}


// ── Loading State ──
function showLoading(text = "Searching...") {
    loadingOverlay.classList.remove("hidden");
    loadingText.textContent = text;
    progressBar.style.width = "0%";
    progressText.textContent = "";
    searchBtn.disabled = true;
    searchBtn.classList.add("opacity-60", "cursor-not-allowed");
}

function updateProgress(current, total) {
    const pct = Math.round((current / total) * 100);
    progressBar.style.width = pct + "%";
    progressText.textContent = `Processing ${current} of ${total} businesses...`;
    loadingText.textContent = `Optimizing data...`;
}

function hideLoading() {
    loadingOverlay.classList.add("hidden");
    searchBtn.disabled = false;
    searchBtn.classList.remove("opacity-60", "cursor-not-allowed");
}


// ── Rating Color ──
function ratingClass(rating) {
    if (rating === "N/A" || rating === null || rating === undefined) return "";
    const r = parseFloat(rating);
    if (r >= 4.5) return "rating-high";
    if (r >= 3.5) return "rating-mid";
    return "rating-low";
}


// ── Render Table ──
function renderTable(businesses, page = 1) {
    resultsBody.innerHTML = "";
    currentPage = page;

    if (!businesses || businesses.length === 0) {
        emptyState.classList.remove("hidden");
        tableWrapper.classList.add("hidden");
        paginationWrapper.classList.add("hidden");
        totalBadge.textContent = "0 results";
        toggleActionButtons(false);
        return;
    }

    emptyState.classList.add("hidden");
    tableWrapper.classList.remove("hidden");
    totalBadge.textContent = `${businesses.length} results`;
    toggleActionButtons(true);

    const start = (page - 1) * pageSize;
    const end = start + pageSize;
    const pageData = businesses.slice(start, end);

    pageData.forEach((biz) => {
        const tr = document.createElement("tr");
        tr.className = "border-b border-indigo-900/30 hover:bg-indigo-950/40";

        const website = biz.website && biz.website !== "N/A"
            ? `<a href="${biz.website}" target="_blank" class="text-indigo-400 hover:text-indigo-300 underline truncate block max-w-[180px]" title="${biz.website}">${new URL(biz.website).hostname}</a>`
            : '<span class="text-slate-500">N/A</span>';

        const mapsLink = `<a href="${biz.google_maps_link}" target="_blank" class="text-indigo-400 hover:text-indigo-300 underline">View</a>`;

        tr.innerHTML = `
            <td class="px-4 py-3 text-slate-400 text-center">${biz.sr_no}</td>
            <td class="px-4 py-3 font-medium text-white whitespace-nowrap">${escapeHtml(biz.business_name)}</td>
            <td class="px-4 py-3 text-slate-300 max-w-[250px] truncate" title="${escapeHtml(biz.address)}">${escapeHtml(biz.address)}</td>
            <td class="px-4 py-3 text-slate-300 whitespace-nowrap">${escapeHtml(biz.phone)}</td>
            <td class="px-4 py-3">${website}</td>
            <td class="px-4 py-3 text-center ${ratingClass(biz.rating)}">${biz.rating}</td>
            <td class="px-4 py-3 text-center text-slate-300">${biz.total_reviews}</td>
            <td class="px-4 py-3 text-center">${mapsLink}</td>
        `;
        resultsBody.appendChild(tr);
    });

    renderPagination(businesses.length, page);
}

function renderPagination(total, page) {
    paginationWrapper.innerHTML = "";
    const totalPages = Math.ceil(total / pageSize);

    if (totalPages <= 1) {
        paginationWrapper.classList.add("hidden");
        return;
    }

    paginationWrapper.classList.remove("hidden");

    const container = document.createElement("div");
    container.className = "flex items-center justify-center gap-2 mt-6";

    // Previous Button
    const prevBtn = document.createElement("button");
    prevBtn.className = `px-4 py-2 rounded-lg text-sm font-medium transition-all ${page === 1 ? 'bg-slate-800 text-slate-500 cursor-not-allowed' : 'bg-indigo-900/40 text-indigo-300 hover:bg-indigo-800/60'}`;
    prevBtn.textContent = "Previous";
    prevBtn.disabled = page === 1;
    prevBtn.onclick = () => {
        if (page > 1) {
            renderTable(currentBusinesses, page - 1);
            resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
        }
    };
    container.appendChild(prevBtn);

    // Page Numbers
    for (let i = 1; i <= totalPages; i++) {
        const pageBtn = document.createElement("button");
        pageBtn.className = `w-10 h-10 rounded-lg text-sm font-bold transition-all ${i === page ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-500/20' : 'bg-slate-900 text-slate-400 hover:bg-slate-800'}`;
        pageBtn.textContent = i;
        pageBtn.onclick = () => {
            renderTable(currentBusinesses, i);
            resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
        };
        container.appendChild(pageBtn);
    }

    // Next Button
    const nextBtn = document.createElement("button");
    nextBtn.className = `px-4 py-2 rounded-lg text-sm font-medium transition-all ${page === totalPages ? 'bg-slate-800 text-slate-500 cursor-not-allowed' : 'bg-indigo-900/40 text-indigo-300 hover:bg-indigo-800/60'}`;
    nextBtn.textContent = "Next";
    nextBtn.disabled = page === totalPages;
    nextBtn.onclick = () => {
        if (page < totalPages) {
            renderTable(currentBusinesses, page + 1);
            resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
        }
    };
    container.appendChild(nextBtn);

    paginationWrapper.appendChild(container);
}

function escapeHtml(text) {
    if (!text) return "";
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

function toggleActionButtons(show) {
    const btns = [btnCSV, btnExcel, btnSheet, btnClear];
    btns.forEach(btn => {
        if (show) {
            btn.classList.remove("opacity-40", "pointer-events-none");
        } else {
            btn.classList.add("opacity-40", "pointer-events-none");
        }
    });
}


// ── Search ──
searchForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    const keyword = keywordInput.value.trim();
    const location = locationInput.value.trim();

    if (!keyword) {
        showNotification("Please enter a business keyword", "error");
        keywordInput.focus();
        return;
    }
    if (!location) {
        showNotification("Please enter a location", "error");
        locationInput.focus();
        return;
    }

    currentKeyword = keyword;
    currentLocation = location;

    showLoading("Searching Google Maps...");

    try {
        const res = await fetch("/api/search", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ keyword, location, mode: searchMode }),
        });

        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.detail || "Search failed");
        }

        currentBusinesses = data.businesses || [];
        renderTable(currentBusinesses, 1);

        if (currentBusinesses.length > 0) {
            if (data.is_mock) {
                demoBanner.classList.remove("hidden");
                modeDemoBtn.className = "px-4 py-1.5 text-xs font-bold rounded-lg transition-all bg-indigo-600 text-white shadow-md shadow-indigo-500/10";
                modeLiveBtn.className = "px-4 py-1.5 text-xs font-bold rounded-lg transition-all bg-slate-900 hover:bg-slate-800 text-slate-400";
                showNotification(`[Demo Mode] Generated ${currentBusinesses.length} simulated businesses for "${keyword}" in ${location}`, "info");
            } else {
                demoBanner.classList.add("hidden");
                modeLiveBtn.className = "px-4 py-1.5 text-xs font-bold rounded-lg transition-all bg-indigo-600 text-white shadow-md shadow-indigo-500/10";
                modeDemoBtn.className = "px-4 py-1.5 text-xs font-bold rounded-lg transition-all bg-slate-900 hover:bg-slate-800 text-slate-400";
                showNotification(`Found ${currentBusinesses.length} businesses for "${keyword}" in ${location}`, "success");
            }
            resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
        } else {
            demoBanner.classList.add("hidden");
            showNotification("No results found. Try a different keyword or location.", "info");
        }

    } catch (err) {
        console.error("Search error:", err);
        showNotification(err.message || "An error occurred during search", "error");
        currentBusinesses = [];
        renderTable([]);
    } finally {
        hideLoading();
    }
});


// ── Filter ──
filterInput.addEventListener("input", () => {
    const query = filterInput.value.toLowerCase();
    if (!query) {
        renderTable(currentBusinesses);
        return;
    }

    const filtered = currentBusinesses.filter(biz =>
        Object.values(biz).some(val =>
            String(val).toLowerCase().includes(query)
        )
    );
    renderTable(filtered);
});


// ── Download CSV ──
btnCSV.addEventListener("click", async () => {
    if (!currentBusinesses.length) return;

    try {
        showNotification("Generating CSV...", "info");
        const res = await fetch("/api/download/csv", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ businesses: currentBusinesses, keyword: currentKeyword }),
        });

        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || "CSV download failed");
        }

        const blob = await res.blob();
        downloadBlob(blob, `${currentKeyword.replace(/\s+/g, '_')}_businesses.csv`);
        showNotification("CSV downloaded successfully!", "success");
    } catch (err) {
        showNotification(err.message, "error");
    }
});


// ── Download Excel ──
btnExcel.addEventListener("click", async () => {
    if (!currentBusinesses.length) return;

    try {
        showNotification("Generating Excel file...", "info");
        const res = await fetch("/api/download/excel", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ businesses: currentBusinesses, keyword: currentKeyword }),
        });

        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || "Excel download failed");
        }

        const blob = await res.blob();
        downloadBlob(blob, `${currentKeyword.replace(/\s+/g, '_')}_businesses.xlsx`);
        showNotification("Excel file downloaded successfully!", "success");
    } catch (err) {
        showNotification(err.message, "error");
    }
});


// ── Save to Google Sheet ──
btnSheet.addEventListener("click", () => {
    if (!currentBusinesses.length) return;
    sheetModal.classList.remove("hidden");
    sheetEmailInput.value = "";
    sheetEmailInput.focus();
});

sheetCancelBtn.addEventListener("click", () => {
    sheetModal.classList.add("hidden");
});

sheetSaveBtn.addEventListener("click", async () => {
    const email = sheetEmailInput.value.trim();
    if (!email) {
        showNotification("Please enter your email address", "error");
        return;
    }

    sheetModal.classList.add("hidden");
    showLoading("Saving to Google Sheet...");

    try {
        const res = await fetch("/api/save-to-sheet", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                businesses: currentBusinesses,
                keyword: currentKeyword,
                email: email,
            }),
        });

        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.detail || "Failed to save to Google Sheet");
        }

        showNotification(data.message || "Saved to Google Sheet!", "success");

        if (data.sheet_url) {
            setTimeout(() => {
                window.open(data.sheet_url, "_blank");
            }, 1000);
        }
    } catch (err) {
        showNotification(err.message, "error");
    } finally {
        hideLoading();
    }
});


// ── Clear Results ──
btnClear.addEventListener("click", () => {
    currentBusinesses = [];
    currentKeyword = "";
    currentLocation = "";
    keywordInput.value = "";
    locationInput.value = "";
    filterInput.value = "";
    demoBanner.classList.add("hidden");
    renderTable([]);
    showNotification("Results cleared", "info");
});


// ── Helpers ──
function downloadBlob(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
}


// ── Init ──
document.addEventListener("DOMContentLoaded", () => {
    toggleActionButtons(false);
});
