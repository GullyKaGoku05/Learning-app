// static/js/quiz.js
// Loads quiz questions for a lesson and handles submitting each answer.
// CONTENT_ID is defined in quiz.html by Flask.

const quizContainer = document.getElementById("quiz-container");

// Simple counters so we know when every question has been answered,
// so we can log one "quiz_score" event with the final result.
const quizState = { total: 0, answered: 0, correct: 0 };

/**
 * Builds the HTML for one quiz question, with radio button options a-d.
 */
function renderQuestion(quiz) {
  const options = ["a", "b", "c", "d"];
  const optionsHtml = options
    .map((opt) => {
      const label = quiz[`option_${opt}`];
      return `
        <label>
          <input type="radio" name="quiz-${quiz.id}" value="${opt}">
          ${label}
        </label>`;
    })
    .join("");

  return `
    <div class="quiz-question" id="question-${quiz.id}">
      <p style="font-weight:600;">${quiz.question}</p>
      <div class="quiz-options">${optionsHtml}</div>
      <button class="btn-secondary" data-track="quiz-submit-${quiz.id}" onclick="submitAnswer(${quiz.id})">Submit answer</button>
      <div class="quiz-feedback" id="feedback-${quiz.id}"></div>
    </div>
  `;
}

/**
 * Called when the learner clicks "Submit answer" for a specific question.
 * Reads the selected radio option and sends it to the backend for grading.
 */
async function submitAnswer(quizId) {
  const selected = document.querySelector(`input[name="quiz-${quizId}"]:checked`);
  const feedbackEl = document.getElementById(`feedback-${quizId}`);

  if (!selected) {
    feedbackEl.textContent = "Please select an option first.";
    feedbackEl.className = "quiz-feedback incorrect";
    return;
  }

  try {
    const result = await apiRequest("/api/quizzes/submit", {
      method: "POST",
      body: { quiz_id: quizId, selected_option: selected.value },
    });

    // Event: quiz_submit - logged every time a single question is answered
    trackEvent("quiz_submit", `quiz-${quizId}`, {
      content_id: CONTENT_ID,
      quiz_id: quizId,
      selected_option: selected.value,
      correct: result.is_correct,
    });

    if (result.is_correct) {
      feedbackEl.textContent = "Correct!";
      feedbackEl.className = "quiz-feedback correct";
    } else {
      feedbackEl.textContent = `Not quite. The correct answer was option ${result.correct_option.toUpperCase()}.`;
      feedbackEl.className = "quiz-feedback incorrect";
    }

    // Disable the inputs and button so the learner can't resubmit endlessly
    document.querySelectorAll(`input[name="quiz-${quizId}"]`).forEach((input) => (input.disabled = true));
    document.querySelector(`#question-${quizId} button`).disabled = true;

    // Update our running tally of answered/correct questions
    quizState.answered += 1;
    if (result.is_correct) quizState.correct += 1;

    // Once every question in this quiz has been answered, log one summary
    // "quiz_score" event with the final result - this is the event an
    // instructor would look at to see how each learner performed overall.
    if (quizState.answered === quizState.total) {
      const percentage = Math.round((quizState.correct / quizState.total) * 100);
      trackEvent("quiz_score", null, {
        content_id: CONTENT_ID,
        correct: quizState.correct,
        total: quizState.total,
        percentage: percentage,
      });
    }
  } catch (err) {
    feedbackEl.textContent = err.message;
    feedbackEl.className = "quiz-feedback incorrect";
  }
}

async function loadQuiz() {
  try {
    const quizzes = await apiRequest(`/api/quizzes/${CONTENT_ID}`);

    if (quizzes.length === 0) {
      quizContainer.innerHTML = `<p style="color: var(--ink-muted);">There's no quiz for this lesson yet.</p>`;
      return;
    }

    quizState.total = quizzes.length;

    // Event: quiz_start - logged once, as soon as the learner opens the quiz
    trackEvent("quiz_start", null, { content_id: CONTENT_ID, question_count: quizzes.length });

    quizContainer.innerHTML = quizzes.map(renderQuestion).join("");
  } catch (err) {
    quizContainer.innerHTML = `<p class="message error">${err.message}</p>`;
  }
}

loadQuiz();
