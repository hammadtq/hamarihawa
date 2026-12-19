// Share one player between translated articles. Until a reader clicks, only the poster loads.
(() => {
  let player, active, started = false;
  const film = () => document.querySelector("article:not([hidden]) .report-film");
  const language = () => document.documentElement.lang;
  function track(name) {
    window.gtag?.("event", name, {
      item_id: location.pathname.split("/")[2], site_lang: language(), video_title: player.title,
      video_duration: Math.round(player.duration), video_provider: "HamariHawa",
      video_url: player.currentSrc, video_current_time: Math.round(player.currentTime)
    });
  }

  function select(lang) {
    for (const t of player.textTracks) t.mode = t.language === lang ? "showing" : "disabled";
  }
  function updateButtons() {
    const showing = Array.from(player.textTracks).find(t => t.mode === "showing");
    for (const b of active.querySelectorAll("[data-cc]")) {
      b.setAttribute("aria-pressed", String(b.dataset.cc === showing?.language));
    }
  }
  function showPlayer() {
    const next = film();
    if (!next || next === active) return;
    const resume = active && !player.paused;
    if (active) {
      active.querySelector(".film-start").hidden = false;
      active.querySelector(".film-subs").hidden = true;
    }
    active = next;
    const link = active.querySelector(".film-start");
    link.hidden = true;
    active.querySelector(".film-subs").hidden = false;
    player.title = link.dataset.title;
    const frame = active.querySelector(".film-frame");
    if (player.isConnected && frame.moveBefore) frame.moveBefore(player, null);
    else frame.append(player);
    select(language());
    updateButtons();
    if (resume && player.paused) player.play().catch(() => {});
  }

  function start(link) {
    player = document.createElement("video");
    player.controls = true;
    player.playsInline = true;
    player.dir = "ltr";
    player.poster = link.querySelector("img").src;
    for (const b of film().querySelectorAll("[data-cc]")) {
      const t = document.createElement("track");
      t.kind = "subtitles";
      t.srclang = b.dataset.cc;
      t.label = b.textContent;
      t.src = "film." + t.srclang + ".vtt";
      t.default = t.srclang === language();
      player.append(t);
    }
    // Some browsers apply their own default track after scripts set the initial mode.
    player.addEventListener("loadedmetadata", () => select(language()), { once: true });
    player.textTracks.addEventListener("change", updateButtons);
    player.addEventListener("playing", () => {
      if (!started) { started = true; track("video_start"); }
    });
    player.addEventListener("ended", () => {
      if (started) { started = false; track("video_complete"); }
    });
    player.addEventListener("error", () => {
      // Leave the direct file link usable if this browser can't play inline.
      active.querySelector(".film-start").hidden = false;
      active.querySelector(".film-subs").hidden = true;
      player.remove();
      window.removeEventListener("hh:lang", showPlayer);
    });
    player.src = link.href;
    showPlayer();
    window.addEventListener("hh:lang", showPlayer);
    player.focus({ preventScroll: true });
    player.play().catch(() => {}); // Native controls remain available if playback was blocked.
  }

  document.addEventListener("click", e => {
    const b = e.target.closest(".report-film [data-cc]");
    if (b && player) select(b.getAttribute("aria-pressed") === "true" ? "" : b.dataset.cc);
    const link = e.target.closest(".film-start");
    if (!link || player || e.ctrlKey || e.metaKey || e.altKey || e.shiftKey) return;
    e.preventDefault();
    start(link);
  });
})();
