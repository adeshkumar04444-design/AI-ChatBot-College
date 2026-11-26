
/* ==============================
   1. SELECT HTML ELEMENTS
============================== */

const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const messages = document.getElementById("messages");
const welcomeScreen = document.getElementById("welcomeScreen");

const newChatBtn = document.getElementById("newChat");
const clearChatBtn = document.getElementById("clearChatBtn");

const sidebar = document.getElementById("sidebar");
const menuBtn = document.getElementById("menuBtn");

const historyList = document.getElementById("historyList");

// Quick Access Elements
const quickAccessSection = document.getElementById("quickAccessSection");
const quickAccessList = document.getElementById("quickAccessList");
const toggleQuickAccessBtn = document.getElementById("toggleQuickAccess");

let isTyping = false;
let activeHistoryId = null;


// ==============================
// STUDENT LOCAL CHAT HISTORY
// ==============================

const STUDENT_HISTORY_KEY = "smartCampusStudentChatHistory";

// Get chat history from Local Storage
function getLocalChatHistory() {

    try {

        const storedHistory = localStorage.getItem(STUDENT_HISTORY_KEY);

        if (!storedHistory) {
            return [];
        }

        const parsedHistory = JSON.parse(storedHistory);

        return Array.isArray(parsedHistory) ? parsedHistory : [];

    } catch (error) {

        console.error("Local Chat History Read Error:", error);

        return [];

    }

}


// Save chat history to Local Storage
function saveLocalChatHistory(history) {

    try {

        localStorage.setItem(
            STUDENT_HISTORY_KEY,
            JSON.stringify(history)
        );

        return true;

    } catch (error) {

        console.error("Local Chat History Save Error:", error);

        return false;

    }

}


// Add a new question-answer pair to Local Storage
function addChatToLocalHistory(question, answer) {

    const history = getLocalChatHistory();

    const newChat = {

        id: `${Date.now()}-${Math.random().toString(36).slice(2, 9)}`,
        user_message: question,
        bot_response: answer,
        created_at: new Date().toISOString()

    };

    history.unshift(newChat);

    const saved = saveLocalChatHistory(history);

    return saved ? newChat : null;

}


/* ==============================
   2. CREATE CLEAR ALL BUTTON
============================== */

// Add Clear All button dynamically
const historyActions = document.querySelector(".history-actions");

let clearAllHistoryBtn = null;

if (historyActions) {

    clearAllHistoryBtn = document.createElement("button");

    clearAllHistoryBtn.id = "clearAllHistory";
    clearAllHistoryBtn.className = "clear-all-history-btn";
    clearAllHistoryBtn.textContent = "Clear All";
    clearAllHistoryBtn.title = "Clear all chat history";

    historyActions.insertBefore(
        clearAllHistoryBtn,
        historyActions.firstChild
    );

}


/* ==============================
   3. ADD MESSAGE TO CHAT
============================== */

function addMessage(text, sender) {

    const messageDiv = document.createElement("div");
    messageDiv.className = `message ${sender}`;

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";

    const icon = document.createElement("i");

    if (sender === "user") {

        icon.className = "fa-solid fa-user";

    } else {

        icon.className = "fa-solid fa-robot";

    }

    avatar.appendChild(icon);

    const content = document.createElement("div");
    content.className = "message-content";
    content.textContent = text;

    messageDiv.appendChild(avatar);
    messageDiv.appendChild(content);

    messages.appendChild(messageDiv);

    scrollToBottom();

}


/* ==============================
   4. SHOW TYPING INDICATOR
============================== */

function showTyping() {

    const typingDiv = document.createElement("div");

    typingDiv.className = "message";
    typingDiv.id = "typingIndicator";

    typingDiv.innerHTML = `
        <div class="message-avatar">
            <i class="fa-solid fa-robot"></i>
        </div>

        <div class="typing">
            <span></span>
            <span></span>
            <span></span>
        </div>
    `;

    messages.appendChild(typingDiv);

    scrollToBottom();

}


/* ==============================
   5. REMOVE TYPING INDICATOR
============================== */

function removeTyping() {

    const typingIndicator =
        document.getElementById("typingIndicator");

    if (typingIndicator) {

        typingIndicator.remove();

    }

}


/* ==============================
   6. SEND MESSAGE USING FETCH API
============================== */

async function sendMessage() {

    const question = userInput.value.trim();

    if (question === "" || isTyping) {
        return;
    }

    welcomeScreen.style.display = "none";

    activeHistoryId = null;
    updateActiveHistory();

    addMessage(question, "user");

    userInput.value = "";
    userInput.style.height = "auto";

    isTyping = true;
    sendBtn.disabled = true;

    showTyping();

    try {

        const response = await fetch("/api/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: question
            })

        });

        const data = await response.json();

        if (!response.ok) {

            throw new Error(data.error || "Something went wrong.");

        }

        addMessage(data.reply, "bot");

        // Save student history locally.
        // Backend independently saves chat in MySQL for Admin.
        const savedChat = addChatToLocalHistory(question, data.reply);

        if (savedChat) {

            loadChatHistory();

        } else {

            console.warn("Chat response received, but local history could not be saved.");

        }

    }

    catch (error) {

        console.error("Chat API Error:", error);

        addMessage(
            "Sorry! I am unable to connect to the server. Please try again.",
            "bot"
        );

    }

    finally {

        removeTyping();

        isTyping = false;
        sendBtn.disabled = false;

        userInput.focus();

    }

}


/* ==============================
   7. LOAD CHAT HISTORY FROM LOCAL STORAGE
============================== */

function loadChatHistory() {

    const history = getLocalChatHistory();

    historyList.innerHTML = "";

    if (history.length === 0) {

        historyList.innerHTML =
            '<p class="history-message">No chat history available.</p>';

        activeHistoryId = null;
        updateActiveHistory();

        return;

    }

    history.forEach(chat => {

        // Main history container
        const historyItem = document.createElement("div");

        historyItem.className = "history-item";
        historyItem.dataset.id = String(chat.id);
        historyItem.setAttribute("role", "button");
        historyItem.setAttribute("tabindex", "0");

        // Chat icon
        const icon = document.createElement("i");
        icon.className = "fa-regular fa-message";

        // Chat content
        const content = document.createElement("div");
        content.className = "history-item-content";

        // User question
        const title = document.createElement("span");
        title.className = "history-item-title";
        title.textContent = chat.user_message;

        // Date and time
        const date = document.createElement("span");
        date.className = "history-item-date";

        const chatDate = new Date(chat.created_at);

        date.textContent = Number.isNaN(chatDate.getTime())
            ? chat.created_at
            : chatDate.toLocaleString();

        content.appendChild(title);
        content.appendChild(date);

        // Individual delete button
        const deleteBtn = document.createElement("button");

        deleteBtn.className = "delete-history-btn";
        deleteBtn.type = "button";
        deleteBtn.title = "Delete this chat";
        deleteBtn.setAttribute("aria-label", "Delete this chat");

        const deleteIcon = document.createElement("i");
        deleteIcon.className = "fa-solid fa-trash";

        deleteBtn.appendChild(deleteIcon);

        // Open saved chat
        historyItem.addEventListener("click", function() {

            openSavedChat(chat);

        });

        // Keyboard accessibility
        historyItem.addEventListener("keydown", function(event) {

            if (event.key === "Enter" || event.key === " ") {

                event.preventDefault();

                openSavedChat(chat);

            }

        });

        // Delete individual history
        deleteBtn.addEventListener("click", function(event) {

            event.stopPropagation();

            deleteChatHistory(chat.id);

        });

        historyItem.appendChild(icon);
        historyItem.appendChild(content);
        historyItem.appendChild(deleteBtn);

        historyList.appendChild(historyItem);

    });

    updateActiveHistory();

}


/* ==============================
   8. DELETE SINGLE CHAT HISTORY
============================== */

function deleteChatHistory(chatId) {

    const confirmDelete = confirm(
        "Are you sure you want to remove this chat from your history?"
    );

    if (!confirmDelete) {
        return;
    }

    const history = getLocalChatHistory();

    const updatedHistory = history.filter(
        chat => String(chat.id) !== String(chatId)
    );

    const saved = saveLocalChatHistory(updatedHistory);

    if (!saved) {

        alert("Unable to update local chat history. Please try again.");

        return;

    }

    // If currently selected chat is deleted, reset the chat screen.
    if (String(activeHistoryId) === String(chatId)) {

        resetConversation();

    }

    // Refresh history list
    loadChatHistory();

}


/* ==============================
   9. CLEAR ALL CHAT HISTORY
============================== */

function clearAllChatHistory() {

    if (!confirm(
        "Are you sure you want to clear all chat history from this browser? Admin database records will remain safe."
    )) {

        return;

    }

    const saved = saveLocalChatHistory([]);

    if (!saved) {

        alert("Unable to clear local chat history. Please try again.");

        return;

    }

    // Reset current chat screen
    resetConversation();

    // Refresh sidebar history
    loadChatHistory();

    alert("All chat history cleared from this browser.");

}


/* ==============================
   10. OPEN SAVED CHAT
============================== */

function openSavedChat(chat) {

    if (isTyping) {
        return;
    }

    welcomeScreen.style.display = "none";

    messages.innerHTML = "";

    addMessage(chat.user_message, "user");

    addMessage(chat.bot_response, "bot");

    activeHistoryId = String(chat.id);

    updateActiveHistory();

    sidebar.classList.remove("active");

}


/* ==============================
   11. UPDATE ACTIVE HISTORY ITEM
============================== */

function updateActiveHistory() {

    document.querySelectorAll(".history-item").forEach(item => {

        item.classList.toggle(
            "active",
            activeHistoryId !== null &&
            item.dataset.id === String(activeHistoryId)
        );

    });

}


/* ==============================
   12. SCROLL CHAT TO BOTTOM
============================== */

function scrollToBottom() {

    const chatArea = document.getElementById("chatArea");

    chatArea.scrollTop = chatArea.scrollHeight;

}


/* ==============================
   13. SEND BUTTON EVENT
============================== */

sendBtn.addEventListener("click", sendMessage);


/* ==============================
   14. ENTER KEY EVENT
============================== */

userInput.addEventListener("keydown", function(event) {

    if (event.key === "Enter" && !event.shiftKey) {

        event.preventDefault();

        sendMessage();

    }

});


/* ==============================
   15. AUTO RESIZE TEXTAREA
============================== */

userInput.addEventListener("input", function() {

    userInput.style.height = "auto";

    userInput.style.height =
        Math.min(userInput.scrollHeight, 120) + "px";

});


/* ==============================
   16. SUGGESTION BUTTONS
============================== */

document.querySelectorAll("[data-question]").forEach(button => {

    button.addEventListener("click", function() {

        userInput.value = this.dataset.question;

        sendMessage();

    });

});


/* ==============================
   17. RESET CONVERSATION
============================== */

function resetConversation() {

    messages.innerHTML = "";

    welcomeScreen.style.display = "block";

    userInput.value = "";
    userInput.style.height = "auto";

    removeTyping();

    activeHistoryId = null;
    updateActiveHistory();

    sidebar.classList.remove("active");

    userInput.focus();

}


/* ==============================
   18. NEW CONVERSATION
============================== */

newChatBtn.addEventListener("click", function() {

    resetConversation();

});


/* ==============================
   19. CLEAR CHAT BUTTON
============================== */

if (clearChatBtn) {

    clearChatBtn.addEventListener("click", function() {

        resetConversation();

    });

}


/* ==============================
   20. CLEAR ALL BUTTON EVENT
============================== */

if (clearAllHistoryBtn) {

    clearAllHistoryBtn.addEventListener("click", function() {

        clearAllChatHistory();

    });

}


/* ==============================
   21. QUICK ACCESS HIDE / SHOW
============================== */

if (toggleQuickAccessBtn && quickAccessSection && quickAccessList) {

    toggleQuickAccessBtn.addEventListener("click", () => {

        const isCollapsed = quickAccessSection.classList.toggle("collapsed");

        quickAccessList.style.display = isCollapsed ? "none" : "block";

        toggleQuickAccessBtn.textContent = isCollapsed ? "Show" : "Hide";

        toggleQuickAccessBtn.setAttribute(
            "aria-expanded",
            String(!isCollapsed)
        );

        toggleQuickAccessBtn.title = isCollapsed
            ? "Show Quick Access"
            : "Hide Quick Access";

    });

}


/* ==============================
   22. MOBILE SIDEBAR
============================== */

menuBtn.addEventListener("click", function() {

    sidebar.classList.toggle("active");

});


/* Close sidebar when clicking outside */

document.addEventListener("click", function(event) {

    const clickedInsideSidebar = sidebar.contains(event.target);
    const clickedMenuButton = menuBtn.contains(event.target);

    if (!clickedInsideSidebar && !clickedMenuButton) {

        sidebar.classList.remove("active");

    }

});


/* ==============================
   23. LOAD HISTORY ON PAGE START
============================== */

loadChatHistory();
