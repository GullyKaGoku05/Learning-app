// static/js/login.js
// Handles the login form submission.

const loginForm = document.getElementById("login-form");
const messageBox = document.getElementById("message-box");

function showMessage(text, type) {
  messageBox.textContent = text;
  messageBox.className = "message " + type; // "error" or "success"
  messageBox.classList.remove("hidden");
}

loginForm.addEventListener("submit", async (event) => {
  event.preventDefault(); // stop the form from reloading the page

  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;

  try {
    // requireAuth: false, because we don't have a token yet - we're trying to get one
    const data = await apiRequest("/api/login", {
      method: "POST",
      body: { email, password },
      requireAuth: false,
    });

    // Save the token + user info so other pages know we're logged in
    saveSession(data.token, data.user);

    trackEvent("login");

    // Send the learner to their dashboard
    window.location.href = "/dashboard";
  } catch (err) {
    showMessage(err.message, "error");
  }
});
