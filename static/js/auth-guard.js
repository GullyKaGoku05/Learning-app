// static/js/auth-guard.js
// Include this script on every page that should only be visible to logged-in users.
// It checks for a saved token and redirects to /login if there isn't one.

(function () {
  const token = getToken();
  if (!token) {
    window.location.href = "/login";
    return;
  }

  // Show the logged-in user's name in the navbar, if there's a spot for it
  const user = getCurrentUser();
  const nameEl = document.getElementById("nav-user-name");
  if (nameEl && user) {
    nameEl.textContent = user.name;
  }
})();

// Wire up the logout button (present on every protected page's navbar)
document.addEventListener("DOMContentLoaded", () => {
  const logoutBtn = document.getElementById("logout-btn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", () => {
      // Track the logout BEFORE clearing the session, so the event still
      // has a valid token attached (otherwise we couldn't record which user
      // logged out). trackEvent() uses fetch's keepalive flag, so this
      // request survives the redirect below without needing an artificial delay.
      trackEvent("logout");
      clearSession();
      window.location.href = "/login";
    });
  }
});
