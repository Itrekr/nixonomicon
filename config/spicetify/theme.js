/* Use only the local Spicetify Player API. CSS works if the API is absent.
 * No listeners are added to Spotify's DOM and no requests are made. */
(() => {
  const key = "__nixonomiconMalleusDispose";
  if (typeof window[key] === "function") window[key]();
  let player = null;
  let timer = null;
  let attempts = 0;
  let disposed = false;
  function paint() {
    try {
      document.documentElement.dataset.nxPlaying = String(Boolean(player?.isPlaying?.()));
    } catch { delete document.documentElement.dataset.nxPlaying; }
  }
  function bind() {
    if (disposed) return;
    attempts++;
    player = window.Spicetify?.Player;
    if (typeof player?.addEventListener === "function" && typeof player.isPlaying === "function") {
      player.addEventListener("onplaypause", paint);
      player.addEventListener("songchange", paint);
      paint();
    } else if (attempts < 120) {
      timer = setTimeout(bind, 500);
    }
  }
  window[key] = () => {
    disposed = true;
    clearTimeout(timer);
    player?.removeEventListener?.("onplaypause", paint);
    player?.removeEventListener?.("songchange", paint);
    delete document.documentElement.dataset.nxPlaying;
  };
  bind();
})();
