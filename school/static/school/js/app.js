/* DjangoШкола — клиентские улучшения: тема, копирование кода,
   проверка задач, отметки уроков и оглавление. */

(function () {
  "use strict";

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  function getCookie(name) {
    const value = document.cookie.split("; ").find((row) => row.startsWith(name + "="));
    return value ? decodeURIComponent(value.split("=").slice(1).join("=")) : "";
  }

  const csrfToken = () => getCookie("csrftoken");

  /* ---------- Тема ---------- */

  const themeToggle = $("#theme-toggle");
  if (themeToggle) {
    themeToggle.addEventListener("click", () => {
      const current = document.documentElement.dataset.theme === "dark" ? "dark" : "light";
      const next = current === "dark" ? "light" : "dark";
      document.documentElement.dataset.theme = next;
      try {
        localStorage.setItem("dj-theme", next);
      } catch (error) {
        /* localStorage может быть недоступен */
      }
    });
  }

  /* ---------- Подсветка кода ---------- */

  if (window.hljs) {
    try {
      window.hljs.highlightAll();
    } catch (error) {
      /* без подсветки сайт остаётся читаемым */
    }
  }

  /* ---------- Копирование кода ---------- */

  $$(".code-copy").forEach((button) => {
    button.addEventListener("click", async () => {
      const block = button.closest(".code-block");
      const code = block ? $("code", block) : null;
      if (!code) return;
      const text = code.textContent;
      try {
        await navigator.clipboard.writeText(text);
        const original = button.textContent;
        button.textContent = "скопировано";
        setTimeout(() => {
          button.textContent = original;
        }, 1600);
      } catch (error) {
        button.textContent = "не удалось";
      }
    });
  });

  /* ---------- Общий прогресс в шапке ---------- */

  function updateProgress(percent) {
    if (typeof percent !== "number") return;
    const pill = $(".progress-pill span");
    if (pill) pill.textContent = percent + "%";
    const circle = $(".progress-pill circle:last-of-type");
    if (circle) circle.setAttribute("stroke-dasharray", percent + " 100");
  }

  /* ---------- Черновики ответов ---------- */

  const DRAFT_PREFIX = "dj-answer-";

  function draftKey(textarea) {
    return DRAFT_PREFIX + (textarea.id || "task");
  }

  $$(".task-input").forEach((textarea) => {
    try {
      const saved = localStorage.getItem(draftKey(textarea));
      if (saved && !textarea.value.trim()) {
        textarea.value = saved;
      }
    } catch (error) {
      /* игнорируем */
    }

    let timer = null;
    textarea.addEventListener("input", () => {
      clearTimeout(timer);
      timer = setTimeout(() => {
        try {
          localStorage.setItem(draftKey(textarea), textarea.value);
        } catch (error) {
          /* игнорируем */
        }
      }, 400);
    });
  });

  /* ---------- Проверка задач ---------- */

  $$("[data-task-card]").forEach((card) => {
    const button = $(".js-task-check", card);
    const input = $(".task-input", card);
    const feedback = $("[data-task-feedback]", card);
    const state = $("[data-task-state]", card);
    const url = card.dataset.checkUrl;
    if (!button || !input || !url) return;

    async function check() {
      const answer = input.value;
      if (!answer.trim()) {
        feedback.className = "task-feedback is-error";
        feedback.textContent = "Сначала напишите ответ.";
        input.focus();
        return;
      }

      button.disabled = true;
      const original = button.textContent;
      button.textContent = "Проверяем…";
      feedback.className = "task-feedback";
      feedback.textContent = "";

      try {
        const response = await fetch(url, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": csrfToken(),
          },
          body: JSON.stringify({ answer: answer }),
        });
        if (!response.ok) throw new Error("HTTP " + response.status);
        const data = await response.json();

        feedback.className = "task-feedback " + (data.ok ? "is-ok" : "is-error");
        feedback.textContent = data.message;

        if (data.ok) {
          card.classList.add("is-solved");
          if (state) state.textContent = "Решено ✓";
          const pageStatus = $(".task-page-meta .status-todo, .task-page-meta .status-solved");
          if (pageStatus) {
            pageStatus.className = "status-solved";
            pageStatus.textContent = "Решено ✓";
          }
          try {
            localStorage.removeItem(draftKey(input));
          } catch (error) {
            /* игнорируем */
          }
          updateProgress(data.percent);
          const navTick = $(".nav-lesson.is-current .nav-tick");
          if (navTick) navTick.textContent = "✓";
        }
      } catch (error) {
        feedback.className = "task-feedback is-error";
        feedback.textContent = "Не удалось проверить ответ. Проверьте соединение и попробуйте ещё раз.";
      } finally {
        button.disabled = false;
        button.textContent = original;
      }
    }

    button.addEventListener("click", check);
    input.addEventListener("keydown", (event) => {
      if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
        event.preventDefault();
        check();
      }
    });
  });

  /* ---------- Отметка урока ---------- */

  $$(".js-mark-lesson").forEach((button) => {
    const url = button.dataset.url;
    const note = $("[data-save-note]");

    button.addEventListener("click", async () => {
      button.disabled = true;
      try {
        const response = await fetch(url, {
          method: "POST",
          headers: { "X-CSRFToken": csrfToken() },
        });
        const data = await response.json();
        button.dataset.done = data.done ? "1" : "0";
        button.classList.toggle("is-done", data.done);
        button.textContent = data.done ? button.dataset.labelDone : button.dataset.labelTodo;
        updateProgress(data.percent);

        const navTick = $(".nav-lesson.is-current .nav-tick");
        if (navTick) navTick.textContent = data.done ? "✓" : "•";

        if (note) {
          note.textContent = data.done ? "Урок отмечен пройденным" : "Отметка снята";
          note.classList.add("is-visible");
          setTimeout(() => note.classList.remove("is-visible"), 2600);
        }
      } catch (error) {
        if (note) {
          note.textContent = "Не удалось сохранить. Попробуйте ещё раз.";
          note.classList.add("is-visible");
        }
      } finally {
        button.disabled = false;
      }
    });
  });

  /* ---------- Оглавление урока ---------- */

  const tocLinks = $$(".toc-list a");
  if (tocLinks.length && "IntersectionObserver" in window) {
    const byId = new Map();
    tocLinks.forEach((link) => {
      const id = link.getAttribute("href");
      if (id && id.startsWith("#")) byId.set(id.slice(1), link);
    });

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          tocLinks.forEach((link) => link.classList.remove("is-active"));
          const active = byId.get(entry.target.id);
          if (active) active.classList.add("is-active");
        });
      },
      { rootMargin: "-90px 0px -68% 0px", threshold: 0 }
    );

    byId.forEach((link, id) => {
      const section = document.getElementById(id);
      if (section) observer.observe(section);
    });
  }

  /* ---------- Подтверждение опасных действий ---------- */

  $$("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (!window.confirm(form.dataset.confirm)) {
        event.preventDefault();
      }
    });
  });
})();
