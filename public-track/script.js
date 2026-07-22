(() => {
  document.documentElement.classList.add("js");
  const counters = document.querySelectorAll("[data-count]");
  const revealElements = document.querySelectorAll("[data-reveal]");
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const renderFinalValues = () => {
    counters.forEach((counter) => {
      counter.textContent = counter.dataset.count;
    });
  };

  const revealAll = () => {
    revealElements.forEach((element) => element.classList.add("is-visible"));
  };

  if (reducedMotion || !("IntersectionObserver" in window)) {
    renderFinalValues();
    revealAll();
    return;
  }

  const revealObserver = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          revealObserver.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.16 },
  );

  revealElements.forEach((element) => revealObserver.observe(element));

  const card = document.querySelector(".hero-card");
  if (!card) {
    renderFinalValues();
    return;
  }

  const animateCounters = () => {
    const duration = 700;
    const startedAt = performance.now();

    const update = (now) => {
      const progress = Math.min((now - startedAt) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);

      counters.forEach((counter) => {
        const target = Number(counter.dataset.count);
        counter.textContent = String(Math.round(target * eased));
      });

      if (progress < 1) {
        window.requestAnimationFrame(update);
      } else {
        renderFinalValues();
      }
    };

    window.requestAnimationFrame(update);
  };

  const observer = new IntersectionObserver(
    (entries) => {
      if (entries.some((entry) => entry.isIntersecting)) {
        animateCounters();
        observer.disconnect();
      }
    },
    { threshold: 0.35 },
  );

  observer.observe(card);
})();
