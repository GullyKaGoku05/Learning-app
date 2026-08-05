// static/js/api.js
// A small helper so every page can talk to the backend the same way,
// instead of repeating fetch() + headers + error handling everywhere.

/**
 * Reads the saved login token from localStorage.
 * Returns null if the user hasn't logged in.
 */
function getToken() {
  return localStorage.getItem("auth_token");
}

/**
 * Reads the saved logged-in user's info (name, email, id).
 */
function getCurrentUser() {
  const raw = localStorage.getItem("auth_user");
  return raw ? JSON.parse(raw) : null;
}

/**
 * Saves the token + user info after a successful login.
 */
function saveSession(token, user) {
  localStorage.setItem("auth_token", token);
  localStorage.setItem("auth_user", JSON.stringify(user));
}

/**
 * Clears the saved session (used on logout).
 */
function clearSession() {
  localStorage.removeItem("auth_token");
  localStorage.removeItem("auth_user");
}

/**
 * Makes a request to one of our backend API endpoints.
 *
 * path       - e.g. "/api/lessons"
 * options    - { method, body } - same idea as normal fetch()
 * requireAuth - if true (default), attaches the Authorization header
 *
 * Returns the parsed JSON response.
 * Throws an Error with a readable message if the request fails.
 */
async function apiRequest(path, { method = "GET", body = null, requireAuth = true } = {}) {
  const headers = { "Content-Type": "application/json" };

  if (requireAuth) {
    const token = getToken();
    if (token) {
      headers["Authorization"] = "Bearer " + token;
    }
  }

  const response = await fetch(path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  // If the token is missing/expired, the backend returns 401 -> send user to login
  if (response.status === 401 && requireAuth) {
    clearSession();
    window.location.href = "/login";
    // Throw so calling code stops here instead of continuing with no data
    throw new Error("Session expired. Please log in again.");
  }

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.error || "Something went wrong. Please try again.");
  }

  return data;
}
