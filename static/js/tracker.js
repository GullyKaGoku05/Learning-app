// static/js/tracker.js
// Captures user interactions (the "clickstream") and sends them to the backend.
// Include this script on every page - it works automatically.

/**
 * Every browser tab/session gets a random id, stored in sessionStorage
 * (cleared when the tab closes). This lets us group events even for
 * users who aren't logged in yet (e.g. viewing the login page).
 */
function getSessionId() {
  let sessionId = sessionStorage.getItem("session_id");
  if (!sessionId) {
    sessionId = "sess_" + Math.random().toString(36).slice(2) + Date.now();
    sessionStorage.setItem("session_id", sessionId);
  }
  return sessionId;
}

/**
 * Sends one event to the backend clickstream endpoint.
 * This never blocks the UI or throws visible errors - tracking should be
 * invisible to the user even if it fails (e.g. no internet).
 *
 * eventType  - one of: "login", "logout", "page_visit", "button_click",
 *              "video_play", "video_pause", "quiz_start", "quiz_submit", "quiz_score"
 * elementId  - which element triggered it (optional)
 * metadata   - any extra plain-object details (optional)
 */
function trackEvent(eventType, elementId = null, metadata = null) {
  const token = getToken ? getToken() : null; // getToken() comes from api.js

  const payload = {
    session_id: getSessionId(),
    event_type: eventType,
    element_id: elementId,
    page_url: window.location.pathname,
    metadata: metadata,
  };

  const headers = { "Content-Type": "application/json" };
  if (token) {
    headers["Authorization"] = "Bearer " + token;
  }

  fetch("/api/track", {
    method: "POST",
    headers,
    body: JSON.stringify(payload),
    // keepalive lets this request finish even if the page navigates away
    // right after calling trackEvent() (e.g. login/logout redirect straight
    // to another page) - without this, the browser could cancel it mid-flight.
    keepalive: true,
  }).catch(() => {
    // Silently ignore tracking failures - never interrupt the learner's experience
  });
}

// Automatically log a page visit as soon as the page loads
document.addEventListener("DOMContentLoaded", () => {
  trackEvent("page_visit", null, { title: document.title });

  // Automatically track clicks on any element with a data-track attribute.
  // Example: <button data-track="start-lesson-btn">Start</button>
  document.addEventListener("click", (event) => {
    const target = event.target.closest("[data-track]");
    if (target) {
      trackEvent("button_click", target.getAttribute("data-track"));
    }
  });
});
