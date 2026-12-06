document.querySelectorAll("[data-quiz]").forEach((quiz) => {
  const expected = quiz.dataset.answer;
  const feedback = quiz.querySelector("[data-feedback]");

  quiz.querySelectorAll("button[data-choice]").forEach((button) => {
    button.addEventListener("click", () => {
      const correct = button.dataset.choice === expected;
      feedback.textContent = correct
        ? "Correct. The entry point is the bridge from shell command to Python."
        : "Not yet. Trace the command through the installed entry point.";
      feedback.className = correct ? "correct" : "incorrect";
    });
  });
});
