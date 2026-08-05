// static/js/register.js
// Handles the registration form submission.

const registerForm = document.getElementById("register-form");
const messageBox = document.getElementById("message-box");

function showMessage(text, type) {
  messageBox.textContent = text;
  messageBox.className = "message " + type;
  messageBox.classList.remove("hidden");
}

registerForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  const name = document.getElementById("name").value.trim();
  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;

  try {
    await apiRequest("/api/register", {
      method: "POST",
      body: { name, email, password },
      requireAuth: false,
    });

    trackEvent("register_success");

    showMessage("Account created! Redirecting to login...", "success");

    // Give the learner a moment to read the message before redirecting
    setTimeout(() => {
      window.location.href = "/login";
    }, 1200);
  } catch (err) {
    showMessage(err.message, "error");
  }
});
