"use strict";

// iPadOS can report a desktop Mac even when the screen supports touch.
if (/iPad/.test(navigator.userAgent) ||
    (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1)) {
  document.body.classList.add("ipad");
}

const byId = id => document.getElementById(id);
const viewer = byId("viewer");
const photo = byId("photo");
const movie = byId("movie");
const dance = byId("dance");
const sound = byId("sound");
const movieError = byId("movieError");
const photos = Array.from(byId("photos").children);
const speeds = Array.from(byId("speeds").children);
const bar = byId("bar");
const rail = bar.querySelector(".rail");
const play = byId("play");
const storageKey = "EyeMuscle.v1";
const floor = 60;
const clamp = (n, min, max) => Math.min(max, Math.max(min, n));

function restore() {
  let saved;
  try {
    saved = JSON.parse(localStorage.getItem(storageKey));
  } catch {
    // The viewer also works without persistent storage.
  }
  return {
    index: Number.isInteger(saved?.index) && photos[saved.index] ? saved.index : 0,
    speed: [1, 2, 3].includes(saved?.speed) ? saved.speed : 2,
    ranges: photos.map((_, i) => {
      const r = saved?.ranges?.[i];
      if (r && [r.width, r.min, r.max].every(Number.isSafeInteger)
          && r.min >= floor && r.max > r.min && r.width >= floor) return r;
      return { min: 320, width: 500, max: 680 };
    })
  };
}

const state = restore();
let range;
let limit;
let direction = 0;
let frame;
let lastTime;

function save() {
  try {
    localStorage.setItem(storageKey, JSON.stringify(state));
  } catch {
    // Keep using in-memory settings.
  }
}

function fit() {
  const aspect = movie.hidden ? 1.5 : 16 / 9;
  limit = Math.max(floor + 2, Math.min(viewer.clientWidth, Math.floor(viewer.clientHeight * aspect)));
  const saved = state.ranges[state.index];
  const factor = Math.min(1, limit / saved.max);
  const min = clamp(Math.round(saved.min * factor), floor, limit - 1);
  const max = clamp(Math.round(saved.max * factor), min + 1, limit);
  range = { min, max, width: clamp(Math.round(saved.width * factor), floor, limit) };
  render();
}

function renderWidth() {
  const width = Math.round(range.width);
  const media = movie.hidden ? photo : movie;
  media.style.width = range.width + "px";
  byId("width").textContent = width;
  rail.style.setProperty("--width", position(range.width));
}

function position(value) {
  return (value - floor) / (limit - floor) * 100 + "%";
}

function render() {
  renderWidth();
  for (const key of ["min", "max"]) {
    rail.style.setProperty("--" + key, position(range[key]));
    const handle = byId(key);
    handle.setAttribute("aria-valuemin", key === "min" ? floor : range.min + 1);
    handle.setAttribute("aria-valuemax", key === "max" ? limit : range.max - 1);
    handle.setAttribute("aria-valuenow", range[key]);
  }
  byId("lower").dataset.value = range.min;
  byId("upper").dataset.value = range.max;
  byId("lower").disabled = !direction && range.width >= limit;
  byId("upper").disabled = !direction && range.width <= floor;
  photos.forEach((button, i) => button.setAttribute("aria-pressed", i === state.index));
  speeds.forEach((button, i) => button.setAttribute("aria-pressed", i + 1 === state.speed));
  const labels = movie.hidden ? ["再生", "一時停止"] : ["自動伸縮", "伸縮停止"];
  play.querySelector("span").textContent = labels[direction ? 1 : 0];
  byId("symbol").setAttribute("d", direction ? "M5 4h5v16H5zM14 4h5v16h-5z" : "M6 3L21 12L6 21Z");
}

function remember() {
  state.ranges[state.index] = { ...range, width: Math.round(range.width) };
  save();
}

function stop() {
  if (!direction) return;
  cancelAnimationFrame(frame);
  direction = 0;
  range.width = Math.round(range.width);
  remember();
  render();
}

function tick(time) {
  const distance = (time - lastTime) * state.speed * 40 / 1000;
  lastTime = time;
  const span = range.max - range.min;
  const offset = range.width - range.min;
  const phase = ((direction > 0 ? offset : 2 * span - offset) + distance) % (2 * span);
  direction = phase < span ? 1 : -1;
  range.width = range.min + span - Math.abs(phase - span);
  renderWidth();
  frame = requestAnimationFrame(tick);
}

function toggle() {
  if (direction) return stop();
  range.width = clamp(range.width, range.min, range.max);
  direction = range.width === range.max ? -1 : 1;
  lastTime = performance.now();
  frame = requestAnimationFrame(tick);
  render();
}

function adjust(width, key = "width") {
  stop();
  const low = key === "max" ? range.min + 1 : floor;
  const high = key === "min" ? range.max - 1 : limit;
  range.width = clamp(Math.round(width), low, high);
  if (key !== "width") range[key] = range.width;
  render();
  remember();
}

function recordBound(key) {
  stop();
  if (key === "min" ? range.width >= limit : range.width <= floor) return;
  if (key === "min") {
    range.max = Math.min(limit, Math.max(range.max, range.width + 1));
  } else {
    range.min = Math.max(floor, Math.min(range.min, range.width - 1));
  }
  adjust(range.width, key);
}

function updateMovieControls() {
  dance.textContent = movie.paused ? "ダンス再生" : "ダンス停止";
  sound.textContent = movie.muted ? "BGM オフ" : "BGM オン";
  sound.setAttribute("aria-pressed", String(!movie.muted));
}

movie.onplay = movie.onpause = movie.onvolumechange = updateMovieControls;
movie.onerror = () => { movieError.hidden = movie.hidden; };
dance.onclick = async () => {
  if (!movie.paused) return movie.pause();
  movieError.hidden = true;
  try {
    await movie.play();
  } catch (error) {
    if (error.name !== "AbortError" && !movie.hidden) movieError.hidden = false;
  }
};
sound.onclick = () => { movie.muted = !movie.muted; };

function selectMedia(i) {
  stop();
  movie.pause();
  movie.muted = true;
  movieError.hidden = true;
  state.index = i;
  const button = photos[i];
  const image = button.querySelector("img").src;
  const video = button.dataset.video;
  photo.hidden = Boolean(video);
  movie.hidden = byId("movieControls").hidden = !video;
  if (video) {
    movie.poster = image;
    movie.src = video;
    movie.setAttribute("aria-label", button.textContent);
    updateMovieControls();
  } else {
    photo.src = image;
    photo.alt = button.textContent;
  }
  fit();
}

function selectSpeed(speed) {
  state.speed = speed;
  render();
  save();
}

photos.forEach((button, i) => button.onclick = () => {
  selectMedia(i);
  save();
});
speeds.forEach((button, i) => button.onclick = () => selectSpeed(i + 1));
play.onclick = toggle;
byId("lower").onclick = () => recordBound("min");
byId("upper").onclick = () => recordBound("max");
byId("minus").onclick = () => adjust(range.width - 5);
byId("plus").onclick = () => adjust(range.width + 5);

document.addEventListener("keydown", event => {
  if (event.ctrlKey || event.metaKey || event.altKey) return;
  const key = event.key.toLowerCase();
  if (key === " ") {
    event.preventDefault();
    if (!event.repeat) toggle();
  } else if (key === "arrowleft" || key === "arrowright") {
    event.preventDefault();
    const field = event.target.matches(".handle") ? event.target.id : "width";
    adjust(range[field] + (key === "arrowright" ? 5 : -5), field);
  } else if (key === "[" || key === "]") {
    recordBound(key === "[" ? "min" : "max");
  } else if (["a", "b", "c"].includes(key)) {
    if (!event.repeat) photos[{ a: 1, b: 0, c: 2 }[key]].click();
  } else if (!movie.hidden && (key === "v" || key === "m")) {
    if (!event.repeat) (key === "v" ? dance : sound).click();
  } else if (["1", "2", "3"].includes(key)) {
    selectSpeed(Number(key));
  }
});

viewer.addEventListener("wheel", event => {
  if (event.ctrlKey || !event.deltaY) return;
  event.preventDefault();
  adjust(range.width - Math.sign(event.deltaY) * 5);
}, { passive: false });

function drag(element, begin) {
  element.onpointerdown = event => {
    if (!event.isPrimary || event.button !== 0) return;
    element.setPointerCapture(event.pointerId);
    const move = begin(event);
    element.onpointermove = e => {
      if (e.pointerId === event.pointerId) move(e, false);
    };
    element.onpointerup = e => {
      if (e.pointerId === event.pointerId) move(e, true);
    };
    element.onlostpointercapture = () => {
      element.onpointermove = element.onpointerup = null;
    };
  };
}

drag(viewer, start => {
  let width;
  return (event, released) => {
    const delta = event.clientX - start.clientX;
    if (width === undefined && Math.abs(delta) < 5) {
      if (released && Math.abs(event.clientY - start.clientY) < 5) toggle();
      return;
    }
    width ??= range.width;
    adjust(width + delta);
  };
});

drag(bar, start => {
  const rect = rail.getBoundingClientRect();
  const value = e => floor + (e.clientX - rect.left) / rect.width * (limit - floor);
  const key = value(start) < (range.min + range.max) / 2 ? "min" : "max";
  const offset = start.target.matches(".handle") ? range[key] - value(start) : 0;
  const move = e => adjust(value(e) + offset, key);
  move(start);
  return move;
});

selectMedia(state.index);
new ResizeObserver(() => {
  stop();
  fit();
}).observe(viewer);
document.addEventListener("visibilitychange", () => {
  if (document.hidden) {
    stop();
    movie.pause();
  }
});
