// static/js/video.js
// Loads a video lesson and tracks play/pause/ended events for the clickstream.
// LESSON_ID is defined in video.html by Flask.

async function loadVideoLesson() {
  try {
    const [lesson, allLessons] = await Promise.all([
      apiRequest(`/api/lessons/${LESSON_ID}`),
      apiRequest("/api/lessons"),
    ]);

    document.getElementById("lesson-title").textContent = lesson.title;

    const container = document.getElementById("video-container");
    const url = lesson.video_url || "";

    // YouTube (or any embeddable) links contain "embed" or "youtube" - use an iframe.
    // We can't reliably get play/pause events from a YouTube iframe without extra
    // setup, so for those we just track that the page was viewed.
    const isEmbedLink = url.includes("youtube") || url.includes("embed");

    if (isEmbedLink) {
      container.innerHTML = `
        <div class="video-embed">
          <iframe src="${url}" allowfullscreen></iframe>
        </div>`;
    } else {
      // A direct video file (.mp4 etc) - use a native <video> element,
      // which lets us listen for real playback events.
      container.innerHTML = `<video id="lesson-video" controls src="${url}"></video>`;

      const videoEl = document.getElementById("lesson-video");
      videoEl.addEventListener("play", () => trackEvent("video_play", "lesson-video", { lesson_id: lesson.id, time: videoEl.currentTime }));
      videoEl.addEventListener("pause", () => trackEvent("video_pause", "lesson-video", { lesson_id: lesson.id, time: videoEl.currentTime }));
      videoEl.addEventListener("ended", () => trackEvent("video_ended", "lesson-video", { lesson_id: lesson.id }));
    }

    // Same breadcrumb + next-lesson logic as the text lesson page
    const position = allLessons.findIndex((l) => l.id === lesson.id);
    document.getElementById("breadcrumb-position").textContent =
      `Lesson ${position + 1} of ${allLessons.length}`;

    const quizBtn = document.getElementById("quiz-btn");
    quizBtn.href = `/quiz/${lesson.id}`;
    quizBtn.classList.remove("hidden");

    const nextLesson = allLessons[position + 1];
    if (nextLesson) {
      const nextBtn = document.getElementById("next-btn");
      const nextLink = nextLesson.type === "video" ? `/video/${nextLesson.id}` : `/lesson/${nextLesson.id}`;
      nextBtn.href = nextLink;
      nextBtn.textContent = `Next: ${nextLesson.title} \u2192`;
      nextBtn.classList.remove("hidden");
    }
  } catch (err) {
    document.getElementById("video-container").innerHTML = `<p class="message error">${err.message}</p>`;
  }
}

loadVideoLesson();
