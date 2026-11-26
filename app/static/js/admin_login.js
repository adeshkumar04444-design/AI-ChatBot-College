
// ==============================
// 1. DOM ELEMENTS
// ==============================

const adminLoginForm = document.getElementById("adminLoginForm");

const usernameInput = document.getElementById("username");
const passwordInput = document.getElementById("password");

const loginMessage = document.getElementById("loginMessage");
const loginBtn = document.getElementById("loginBtn");


// ==============================
// 2. ADMIN LOGIN
// ==============================

adminLoginForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const username = usernameInput.value.trim();
    const password = passwordInput.value;

    if (!username || !password) {
        loginMessage.textContent = "Please enter username and password.";
        return;
    }

    loginMessage.textContent = "";
    loginBtn.disabled = true;
    loginBtn.textContent = "Logging in...";

    try {

        const response = await fetch("/api/admin/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                username: username,
                password: password
            })
        });

        const data = await response.json();

        if (response.ok && data.status === "success") {

            loginMessage.style.color = "#16a34a";
            loginMessage.textContent = "Login successful! Redirecting...";

            window.location.href = "/admin";

        } else {

            loginMessage.style.color = "#dc2626";
            loginMessage.textContent =
                data.message || "Invalid username or password.";

        }

    } catch (error) {

        console.error("Login Error:", error);

        loginMessage.style.color = "#dc2626";
        loginMessage.textContent =
            "Unable to connect to server. Please try again.";

    } finally {

        loginBtn.disabled = false;
        loginBtn.textContent = "Login to Dashboard";

    }

});
