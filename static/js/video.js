// static/js/video.js
// Loads a video lesson and tracks play/pause/ended events for the clickstream.
// LESSON_ID is defined in video.html by Flask.

// Used only if a lesson has no video_url set in the database yet.
const DEFAULT_VIDEO_URL = "https://www.youtube.com/watch?v=9QIFXyBYJQY";

// Turns a YouTube "watch" or "youtu.be" URL into an embeddable URL.
// Returns the original URL unchanged if it's already an embed link or
// doesn't match a recognizable YouTube pattern.
function toYouTubeEmbedUrl(url) {
  const watchMatch = url.match(/[?&]v=([^&]+)/);
  if (watchMatch) return `https://www.youtube.com/embed/${watchMatch[1]}`;

  const shortMatch = url.match(/youtu\.be\/([^?&]+)/);
  if (shortMatch) return `https://www.youtube.com/embed/${shortMatch[1]}`;

  return url;
}

async function loadVideoLesson() {
  try {
    const [lesson, allLessons] = await Promise.all([
      apiRequest(`/api/lessons/${LESSON_ID}`),
      apiRequest("/api/lessons"),
    ]);

    document.getElementById("lesson-title").textContent = lesson.title;

    const container = document.getElementById("video-container");
    const url = lesson.video_url || DEFAULT_VIDEO_URL;

    // YouTube (or any embeddable) links contain "embed" or "youtube" - use an iframe.
    // We can't reliably get play/pause events from a YouTube iframe without extra
    // setup, so for those we just track that the page was viewed.
    const isEmbedLink = url.includes("youtube") || url.includes("youtu.be") || url.includes("embed");

    if (isEmbedLink) {
      const embedUrl = toYouTubeEmbedUrl(url);
      container.innerHTML = `
        <div class="video-embed">
          <iframe src="${embedUrl}" allowfullscreen></iframe>
        </div>`;
      trackEvent("video_view", "lesson-video", { lesson_id: lesson.id });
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