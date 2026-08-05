// static/js/dashboard.js
// Fetches all lessons and renders them as a numbered progress rail.

const railContainer = document.getElementById("rail-container");

/**
 * Decides which page a lesson card should link to, based on its type.
 * 'video' lessons go to the video page, everything else ('text', 'mixed')
 * goes to the regular lesson page.
 */
function lessonLinkFor(lesson) {
  return lesson.type === "video" ? `/video/${lesson.id}` : `/lesson/${lesson.id}`;
}

async function loadDashboard() {
  try {
    const lessons = await apiRequest("/api/lessons");

    if (lessons.length === 0) {
      railContainer.innerHTML = `<p style="color: var(--ink-muted);">No lessons available yet.</p>`;
      return;
    }

    // Build the HTML for each lesson as a numbered "rail" item
    const itemsHtml = lessons
      .map((lesson, index) => {
        const number = index + 1;
        const link = lessonLinkFor(lesson);
        return `
          <div class="rail-item">
            <div class="rail-node">${number}</div>
            <a href="${link}" class="rail-card" data-track="dashboard-lesson-${lesson.id}" style="text-decoration:none; color:inherit;">
              <div>
                <div class="rail-card-title">${lesson.title}</div>
                <div class="rail-card-type">${lesson.type}</div>
              </div>
              <span style="color: var(--primary); font-weight:600;">Open &rarr;</span>
            </a>
          </div>
        `;
      })
      .join("");

    railContainer.innerHTML = itemsHtml;
  } catch (err) {
    railContainer.innerHTML = `<p class="message error">${err.message}</p>`;
  }
}

loadDashboard();
