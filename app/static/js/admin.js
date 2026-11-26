
// ==========================================
// 1. DOM ELEMENTS
// ==========================================

// FAQ Elements
const faqTableBody = document.getElementById("faqTableBody");

const totalFaqs = document.getElementById("totalFaqs");
const activeFaqs = document.getElementById("activeFaqs");
const inactiveFaqs = document.getElementById("inactiveFaqs");

const faqSearch = document.getElementById("faqSearch");
const categoryFilter = document.getElementById("categoryFilter");

const addFaqBtn = document.getElementById("addFaqBtn");
const faqFormContainer = document.getElementById("faqFormContainer");
const faqForm = document.getElementById("faqForm");
const closeFaqFormBtn = document.getElementById("closeFaqForm");
const faqFormTitle = document.getElementById("faqFormTitle");
const saveFaqBtn = document.getElementById("saveFaqBtn");

const faqCategory = document.getElementById("faqCategory");
const faqQuestion = document.getElementById("faqQuestion");
const faqAnswer = document.getElementById("faqAnswer");
const faqKeywords = document.getElementById("faqKeywords");

// Chat History Elements
const chatHistoryTableBody = document.getElementById("chatHistoryTableBody");
const totalChats = document.getElementById("totalChats");
const chatHistorySearch = document.getElementById("chatHistorySearch");
const clearChatHistoryBtn = document.getElementById("clearChatHistoryBtn");


// ==========================================
// 2. GLOBAL VARIABLES
// ==========================================

let allFAQs = [];
let allChats = [];

let editingFaqId = null;


// ==========================================
// 3. LOAD FAQ DATA
// ==========================================

async function loadAdminFAQs() {

    try {

        const response = await fetch("/api/admin/faqs");
        const data = await response.json();

        if (!response.ok || data.status !== "success") {
            throw new Error(data.message || "Unable to load FAQs.");
        }

        allFAQs = data.faqs || [];

        displayFAQs(allFAQs);
        updateStatistics(allFAQs);

    } catch (error) {

        console.error("FAQ Loading Error:", error);

        faqTableBody.innerHTML = `
            <tr>
                <td colspan="5">
                    Unable to load FAQs. Please try again.
                </td>
            </tr>
        `;
    }
}


// ==========================================
// 4. DISPLAY FAQ DATA
// ==========================================

function displayFAQs(faqs) {

    faqTableBody.innerHTML = "";

    if (faqs.length === 0) {

        faqTableBody.innerHTML = `
            <tr>
                <td colspan="5">No FAQs found.</td>
            </tr>
        `;

        return;
    }

    faqs.forEach(faq => {

        const row = document.createElement("tr");

        const statusText = faq.is_active ? "Active" : "Inactive";

        row.innerHTML = `
            <td>${faq.id}</td>

            <td>${escapeHTML(faq.category)}</td>

            <td>${escapeHTML(faq.question)}</td>

            <td>
                <span class="faq-status">
                    ${statusText}
                </span>
            </td>

            <td>
                <button
                    type="button"
                    class="edit-faq-btn"
                    data-id="${faq.id}">
                    Edit
                </button>

                <button
                    type="button"
                    class="toggle-faq-btn"
                    data-id="${faq.id}">
                    ${faq.is_active ? "Deactivate" : "Activate"}
                </button>

                <button
                    type="button"
                    class="delete-faq-btn"
                    data-id="${faq.id}">
                    Delete
                </button>
            </td>
        `;

        faqTableBody.appendChild(row);

    });
}


// ==========================================
// 5. UPDATE FAQ STATISTICS
// ==========================================

function updateStatistics(faqs) {

    const total = faqs.length;

    const active = faqs.filter(
        faq => faq.is_active
    ).length;

    const inactive = total - active;

    totalFaqs.textContent = total;
    activeFaqs.textContent = active;
    inactiveFaqs.textContent = inactive;
}


// ==========================================
// 6. SEARCH AND FILTER FAQs
// ==========================================

function filterFAQs() {

    const searchText = faqSearch.value.toLowerCase().trim();

    const selectedCategory = categoryFilter.value;

    const filteredFAQs = allFAQs.filter(faq => {

        const matchesSearch =
            faq.question.toLowerCase().includes(searchText) ||
            faq.category.toLowerCase().includes(searchText) ||
            faq.answer.toLowerCase().includes(searchText) ||
            (faq.keywords || "").toLowerCase().includes(searchText);

        const matchesCategory =
            selectedCategory === "all" ||
            faq.category === selectedCategory;

        return matchesSearch && matchesCategory;

    });

    displayFAQs(filteredFAQs);
}


// ==========================================
// 7. OPEN ADD FAQ FORM
// ==========================================

function openFaqForm() {

    editingFaqId = null;

    faqForm.reset();

    faqFormTitle.textContent = "Add New FAQ";
    saveFaqBtn.textContent = "Save FAQ";

    faqFormContainer.hidden = false;

    faqForm.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}


// ==========================================
// 8. CLOSE FAQ FORM
// ==========================================

function closeFaqForm() {

    faqForm.reset();

    editingFaqId = null;

    faqFormContainer.hidden = true;

}


// ==========================================
// 9. EDIT FAQ
// ==========================================

function editFAQ(faqId) {

    const faq = allFAQs.find(
        item => item.id === faqId
    );

    if (!faq) {
        alert("FAQ not found.");
        return;
    }

    editingFaqId = faq.id;

    faqCategory.value = faq.category;
    faqQuestion.value = faq.question;
    faqAnswer.value = faq.answer;
    faqKeywords.value = faq.keywords || "";

    faqFormTitle.textContent = "Edit FAQ";
    saveFaqBtn.textContent = "Update FAQ";

    faqFormContainer.hidden = false;

    faqForm.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });
}


// ==========================================
// 10. SAVE OR UPDATE FAQ
// ==========================================

async function saveFAQ(event) {

    event.preventDefault();

    const faqData = {

        category: faqCategory.value.trim(),

        question: faqQuestion.value.trim(),

        answer: faqAnswer.value.trim(),

        keywords: faqKeywords.value.trim()

    };

    if (!faqData.category || !faqData.question || !faqData.answer) {

        alert("Please fill all required fields.");
        return;
    }

    const isEditing = editingFaqId !== null;

    const url = isEditing
        ? `/api/admin/faqs/${editingFaqId}`
        : "/api/admin/faqs";

    const method = isEditing ? "PUT" : "POST";

    try {

        saveFaqBtn.disabled = true;

        saveFaqBtn.textContent = isEditing
            ? "Updating..."
            : "Saving...";

        const response = await fetch(url, {

            method: method,

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(faqData)

        });

        const data = await response.json();

        if (!response.ok || data.status !== "success") {
            throw new Error(data.message || "Unable to save FAQ.");
        }

        alert(data.message);

        closeFaqForm();

        await loadAdminFAQs();

    } catch (error) {

        console.error("FAQ Save Error:", error);

        alert(error.message);

    } finally {

        saveFaqBtn.disabled = false;

        saveFaqBtn.textContent =
            editingFaqId !== null ? "Update FAQ" : "Save FAQ";

    }
}


// ==========================================
// 11. DELETE FAQ
// ==========================================

async function deleteFAQ(faqId) {

    const confirmed = confirm(
        "Are you sure you want to delete this FAQ?"
    );

    if (!confirmed) {
        return;
    }

    try {

        const response = await fetch(
            `/api/admin/faqs/${faqId}`,
            {
                method: "DELETE"
            }
        );

        const data = await response.json();

        if (!response.ok || data.status !== "success") {
            throw new Error(data.message || "Unable to delete FAQ.");
        }

        alert(data.message);

        await loadAdminFAQs();

    } catch (error) {

        console.error("FAQ Delete Error:", error);

        alert(error.message);

    }
}


// ==========================================
// 12. TOGGLE FAQ STATUS
// ==========================================

async function toggleFAQStatus(faqId) {

    const faq = allFAQs.find(
        item => item.id === faqId
    );

    if (!faq) {
        return;
    }

    const newStatus = !faq.is_active;

    try {

        const response = await fetch(
            `/api/admin/faqs/${faqId}/status`,
            {

                method: "PATCH",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    is_active: newStatus
                })

            }
        );

        const data = await response.json();

        if (!response.ok || data.status !== "success") {
            throw new Error(data.message || "Unable to update FAQ status.");
        }

        await loadAdminFAQs();

    } catch (error) {

        console.error("FAQ Status Error:", error);

        alert(error.message);

    }
}


// ==========================================
// 13. FAQ TABLE ACTIONS
// ==========================================

faqTableBody.addEventListener("click", event => {

    const button = event.target.closest("button");

    if (!button) {
        return;
    }

    const faqId = Number(button.dataset.id);

    if (!Number.isInteger(faqId)) {
        return;
    }

    if (button.classList.contains("edit-faq-btn")) {

        editFAQ(faqId);

    }

    else if (button.classList.contains("delete-faq-btn")) {

        deleteFAQ(faqId);

    }

    else if (button.classList.contains("toggle-faq-btn")) {

        toggleFAQStatus(faqId);

    }

});


// ==========================================
// 14. LOAD CHAT HISTORY
// ==========================================

async function loadChatHistory() {

    try {

        const response = await fetch("/api/history");

        const data = await response.json();

        if (!response.ok || data.status !== "success") {
            throw new Error("Unable to load chat history.");
        }

        allChats = data.history || [];

        displayChatHistory(allChats);

        totalChats.textContent = allChats.length;

    } catch (error) {

        console.error("Chat History Error:", error);

        chatHistoryTableBody.innerHTML = `
            <tr>
                <td colspan="5">
                    Unable to load chat history.
                </td>
            </tr>
        `;
    }
}


// ==========================================
// 15. DISPLAY CHAT HISTORY
// ==========================================

function displayChatHistory(chats) {

    chatHistoryTableBody.innerHTML = "";

    if (chats.length === 0) {

        chatHistoryTableBody.innerHTML = `
            <tr>
                <td colspan="5">No chat history found.</td>
            </tr>
        `;

        return;
    }

    chats.forEach(chat => {

        const row = document.createElement("tr");

        const formattedDate = formatDate(chat.created_at);

        row.innerHTML = `

            <td>${chat.id}</td>

            <td>${escapeHTML(chat.user_message)}</td>

            <td>${escapeHTML(chat.bot_response)}</td>

            <td>${escapeHTML(formattedDate)}</td>

            <td>
                <button
                    type="button"
                    class="delete-chat-btn"
                    data-id="${chat.id}">
                    Delete
                </button>
            </td>

        `;

        chatHistoryTableBody.appendChild(row);

    });

}


// ==========================================
// 16. SEARCH CHAT HISTORY
// ==========================================

function filterChatHistory() {

    const searchText = chatHistorySearch.value
        .toLowerCase()
        .trim();

    const filteredChats = allChats.filter(chat => {

        return (
            chat.user_message.toLowerCase().includes(searchText) ||
            chat.bot_response.toLowerCase().includes(searchText)
        );

    });

    displayChatHistory(filteredChats);
}


// ==========================================
// 17. DELETE INDIVIDUAL CHAT
// ==========================================

async function deleteChatHistory(chatId) {

    const confirmed = confirm(
        "Are you sure you want to delete this conversation?"
    );

    if (!confirmed) {
        return;
    }

    try {

        const response = await fetch(
            `/api/history/${chatId}`,
            {
                method: "DELETE"
            }
        );

        const data = await response.json();

        if (!response.ok || data.status !== "success") {
            throw new Error(data.message || "Unable to delete conversation.");
        }

        await loadChatHistory();

    } catch (error) {

        console.error("Chat Delete Error:", error);

        alert(error.message);

    }
}


// ==========================================
// 18. CLEAR ALL CHAT HISTORY
// ==========================================

async function clearAllChatHistory() {

    if (allChats.length === 0) {

        alert("There is no chat history to clear.");
        return;
    }

    const confirmed = confirm(
        "Are you sure you want to clear all chat history?"
    );

    if (!confirmed) {
        return;
    }

    try {

        const response = await fetch(
            "/api/history/clear",
            {
                method: "DELETE"
            }
        );

        const data = await response.json();

        if (!response.ok || data.status !== "success") {
            throw new Error(data.message || "Unable to clear chat history.");
        }

        alert(data.message);

        await loadChatHistory();

    } catch (error) {

        console.error("Clear History Error:", error);

        alert(error.message);

    }
}


// ==========================================
// 19. CHAT HISTORY TABLE ACTIONS
// ==========================================

chatHistoryTableBody.addEventListener("click", event => {

    const button = event.target.closest(".delete-chat-btn");

    if (!button) {
        return;
    }

    const chatId = Number(button.dataset.id);

    if (Number.isInteger(chatId)) {
        deleteChatHistory(chatId);
    }

});


// ==========================================
// 20. SAFE HTML TEXT
// ==========================================

function escapeHTML(value) {

    const div = document.createElement("div");

    div.textContent = value ?? "";

    return div.innerHTML;
}


// ==========================================
// 21. FORMAT DATE
// ==========================================

function formatDate(dateValue) {

    const date = new Date(dateValue);

    if (Number.isNaN(date.getTime())) {
        return "Unknown";
    }

    return date.toLocaleString();

}


// ==========================================
// 22. INITIALIZE ADMIN DASHBOARD
// ==========================================

document.addEventListener("DOMContentLoaded", () => {

    // FAQ Events
    faqSearch.addEventListener("input", filterFAQs);

    categoryFilter.addEventListener("change", filterFAQs);

    addFaqBtn.addEventListener("click", openFaqForm);

    closeFaqFormBtn.addEventListener("click", closeFaqForm);

    faqForm.addEventListener("submit", saveFAQ);

    // Chat History Events
    chatHistorySearch.addEventListener("input", filterChatHistory);

    clearChatHistoryBtn.addEventListener(
        "click",
        clearAllChatHistory
    );

    // Load Data
    loadAdminFAQs();

    loadChatHistory();

});


// ==============================
// ADMIN LOGOUT
// ==============================

const adminLogoutBtn = document.getElementById("adminLogoutBtn");

if (adminLogoutBtn) {

    adminLogoutBtn.addEventListener("click", async function () {

        const confirmLogout = confirm("Are you sure you want to logout?");

        if (!confirmLogout) {
            return;
        }

        adminLogoutBtn.disabled = true;
        adminLogoutBtn.textContent = "Logging out...";

        try {

            const response = await fetch("/api/admin/logout", {
                method: "POST"
            });

            const data = await response.json();

            if (response.ok && data.status === "success") {
                window.location.href = "/admin/login";
            } else {
                alert(data.message || "Unable to logout. Please try again.");
                adminLogoutBtn.disabled = false;
                adminLogoutBtn.textContent = "Logout";
            }

        } catch (error) {

            console.error("Logout Error:", error);

            alert("Server connection failed. Please try again.");

            adminLogoutBtn.disabled = false;
            adminLogoutBtn.textContent = "Logout";

        }

    });

}
