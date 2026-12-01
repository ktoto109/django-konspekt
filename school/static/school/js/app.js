(function () {
  "use strict";

  function getCookie(name) {
    var row = document.cookie.split("; ").find(function (item) {
      return item.indexOf(name + "=") === 0;
    });
    return row ? decodeURIComponent(row.split("=").slice(1).join("=")) : "";
  }

  document.querySelectorAll("[data-task]").forEach(function (card) {
    var button = card.querySelector(".check");
    var input = card.querySelector(".answer");
    var feedback = card.querySelector(".feedback");
    if (!button || !input || !feedback) return;

    async function check() {
      var answer = input.value;
      if (!answer.trim()) {
        feedback.className = "feedback show error";
        feedback.textContent = "Сначала напишите ответ.";
        input.focus();
        return;
      }

      button.disabled = true;
      feedback.className = "feedback";
      feedback.textContent = "";

      try {
        var response = await fetch(card.dataset.url, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": getCookie("csrftoken"),
          },
          body: JSON.stringify({ answer: answer }),
        });
        var data = await response.json();
        feedback.className = "feedback show " + (data.ok ? "ok" : "error");
        feedback.textContent = data.message;
        if (data.ok) card.classList.add("is-solved");
      } catch (error) {
        feedback.className = "feedback show error";
        feedback.textContent = "Не удалось проверить. Попробуйте ещё раз.";
      } finally {
        button.disabled = false;
      }
    }

    button.addEventListener("click", check);
    input.addEventListener("keydown", function (event) {
      if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
        event.preventDefault();
        check();
      }
    });
  });
})();
