// static/js/lesson.js
// Loads a single text/mixed lesson and wires up "Take quiz" / "Next lesson" links.
// LESSON_ID is defined in lesson.html by Flask before this script runs.

async function loadLesson() {
  try {
    // Fetch the full lesson list too, so we can show "Lesson X of Y"
    // and figure out which lesson comes next.
    const [lesson, allLessons] = await Promise.all([
      apiRequest(`/api/lessons/${LESSON_ID}`),
      apiRequest("/api/lessons"),
    ]);

    document.getElementById("lesson-title").textContent = lesson.title;

    // Show the text body first.
    let bodyHtml = `<p>${lesson.body_text || ""}</p>`;
    document.getElementById("lesson-body").innerHTML = bodyHtml;

    // If this is a "mixed" lesson, it also has a video_url - add it below the text.
    // We use the same embed-vs-native-video logic as video.js: YouTube/embed links
    // get an iframe, direct video files (.mp4 etc) get a native <video> element so we
    // can still track video_play / video_pause events for it.
    if (lesson.video_url) {
      const bodyContainer = document.getElementById("lesson-body");
      const isEmbedLink = lesson.video_url.includes("youtube") || lesson.video_url.includes("embed");

      if (isEmbedLink) {
        bodyContainer.innerHTML += `
          <div class="video-embed">
            <iframe src="${lesson.video_url}" allowfullscreen></iframe>
          </div>`;
      } else {
        bodyContainer.innerHTML += `<video id="lesson-video" controls src="${lesson.video_url}"></video>`;
        const videoEl = document.getElementById("lesson-video");
        videoEl.addEventListener("play", () => trackEvent("video_play", "lesson-video", { lesson_id: lesson.id, time: videoEl.currentTime }));
        videoEl.addEventListener("pause", () => trackEvent("video_pause", "lesson-video", { lesson_id: lesson.id, time: videoEl.currentTime }));
      }
    }

    // Work out this lesson's position among all lessons
    const position = allLessons.findIndex((l) => l.id === lesson.id);
    document.getElementById("breadcrumb-position").textContent =
      `Lesson ${position + 1} of ${allLessons.length}`;

    // Show a "Take the quiz" button - we just link to the quiz page;
    // that page itself shows "No quiz for this lesson" if there isn't one.
    const quizBtn = document.getElementById("quiz-btn");
    quizBtn.href = `/quiz/${lesson.id}`;
    quizBtn.classList.remove("hidden");

    // If there's a next lesson, show a "Next lesson" link to it
    const nextLesson = allLessons[position + 1];
    if (nextLesson) {
      const nextBtn = document.getElementById("next-btn");
      const nextLink = nextLesson.type === "video" ? `/video/${nextLesson.id}` : `/lesson/${nextLesson.id}`;
      nextBtn.href = nextLink;
      nextBtn.textContent = `Next: ${nextLesson.title} \u2192`;
      nextBtn.classList.remove("hidden");
    }
  } catch (err) {
    document.getElementById("lesson-body").innerHTML = `<p class="message error">${err.message}</p>`;
  }
}

loadLesson();
