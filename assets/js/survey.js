// FO 상황판 전용: 그래프 도움말, 일정 그래프의 오늘 선과 남은 일수

(() => {
  const DAY = 24 * 60 * 60 * 1000;
  const SOON_DAYS = 30;

  const toDay = (text) => {
    const [year, month, date] = text.split("-").map(Number);
    return Date.UTC(year, month - 1, date) / DAY;
  };

  const initializeTooltip = () => {
    if (!document.querySelector("[data-tip]")) return;

    const tip = document.createElement("div");
    tip.className = "chart-tip";
    tip.hidden = true;
    document.body.append(tip);

    const show = (event) => {
      const target = event.target.closest?.("[data-tip]");
      if (!target) return;

      tip.textContent = target.dataset.tip;
      tip.hidden = false;
      const rect = target.getBoundingClientRect();
      const half = tip.offsetWidth / 2;
      const center = Math.min(
        Math.max(rect.left + rect.width / 2, half + 8),
        document.documentElement.clientWidth - half - 8,
      );
      const above = rect.top - tip.offsetHeight - 8;
      tip.style.left = `${center - half}px`;
      tip.style.top = `${above > 8 ? above : rect.bottom + 8}px`;
    };
    const hide = () => {
      tip.hidden = true;
    };

    document.addEventListener("pointerover", (event) => {
      hide();
      show(event);
    });
    document.addEventListener("focusin", show);
    document.addEventListener("focusout", hide);
    window.addEventListener("scroll", hide, { passive: true, capture: true });
  };

  const initializeSchedule = () => {
    const chart = document.querySelector(".gantt");
    if (!chart) return;

    const now = new Date();
    const today =
      Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / DAY;
    const start = toDay(chart.dataset.start);
    const end = toDay(chart.dataset.end);
    const inRange = today >= start && today < end;

    chart.querySelectorAll(".gantt-row").forEach((row) => {
      if (inRange) {
        const line = document.createElement("span");
        line.className = "gantt-today";
        line.style.left = `${((today - start) / (end - start)) * 100}%`;
        if (row.classList.contains("gantt-head")) line.textContent = "오늘";
        row.querySelector(".gantt-track").append(line);
      }

      if (row.dataset.status !== "조사 전") return;

      const plans = [...row.querySelectorAll(".bar")].map((bar) => ({
        start: toDay(bar.dataset.start),
        end: toDay(bar.dataset.end),
      }));
      const running = plans.some((p) => p.start <= today && today <= p.end);
      const waits = plans.map((p) => p.start - today).filter((d) => d > 0);
      const wait = Math.min(...waits);
      const state = row.querySelector(".gantt-state");

      if (running) {
        state.textContent = "조사 전 · 개발 기간";
      } else if (waits.length) {
        state.textContent = `조사 전 · ${wait}일 후 시작`;
      } else {
        state.textContent = "조사 전 · 계획 종료";
      }
      state.classList.toggle("is-soon", running || wait <= SOON_DAYS);
    });
  };

  initializeTooltip();
  initializeSchedule();
})();
