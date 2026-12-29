import { MeshView } from "./renderer.js";
import { strings } from "./translations.js";

const models = [
  { id: "BoxerSix", recipe: "boxer_six", image: "BoxerSix.jpg", view: [-34, 20] },
  { id: "CordReel", recipe: "printshop", image: "CordReel.png", view: [39, 16] },
  { id: "TypeCart", recipe: "printshop", image: "TypeCart.png", view: [40, 30], moving: true },
  { id: "Portal", recipe: "portal", image: "PortalOpen.png", view: [23, 11], moving: true },
  { id: "Sash", recipe: "sash", image: "Sash.png", view: [33, 14] },
  { id: "Canopy", recipe: "canopy", image: "Canopy.png", view: [37, 25] },
  { id: "FlatSix", recipe: "flat_six", image: "FlatSix.png", view: [40, 29] },
];
const root = "https://github.com/Zoro1202/Prop-Maker";
const $ = id => document.getElementById(id);
const stage = $("stage"), canvas = $("mesh"), image = $("render");
const modeButtons = [...document.querySelectorAll("[data-mode]")];
const collection = $("collection");
const guides = {en: "#install", ko: "/blob/main/README.ko.md#설치", ja: "/blob/main/README.ja.md#インストール",
                "zh-CN": "/blob/main/README.zh-CN.md#安装", es: "/blob/main/README.es.md#instalación"};
let locale = "en";
let labels = strings[locale];
let selected, model, mesh, view, camera, loading, activeMesh, copyTimer;
let mode = "render", running = false, request = 0, previousFrame = 0, expanded = false;
const points = new Map();
const limit = (n, low, high) => Math.max(low, Math.min(high, n));
const format = n => String(n).padStart(2, "0");

function label(button, key) {
  button.setAttribute("aria-label", labels[key]);
  button.title = labels[key];
}

function icon(button, key) {
  button.querySelector("use").setAttribute("href", "#i-" + key);
}

function refreshCopy(success = false) {
  clearTimeout(copyTimer);
  $("copy-msg").textContent = "";
  $("copy").querySelector("span").textContent = success ? labels.copied : labels.copy;
  icon($("copy"), success ? "copied" : "copy");
  if (success) copyTimer = setTimeout(refreshCopy, 1600);
}

function showDetails() {
  const item = labels.models[model.id];
  document.title = item.name + " · Prop-Maker " + labels.gallery;
  $("title").textContent = item.name;
  $("brief").textContent = item.prompt;
  $("motion").textContent = model.moving ? labels.moving : labels.static;
  $("number").textContent = format(selected + 1) + " / " + format(models.length);
  image.alt = item.name;
  stage.setAttribute("aria-label", item.name);
  canvas.setAttribute("aria-label", item.name);
  $("recipe").href = root + "/blob/main/prop-maker/assets/" + model.recipe + ".py";
  $("photo").href = model.image;
  $("vertices").textContent = mesh ? mesh.vertices.toLocaleString(locale) : "—";
  $("triangles").textContent = mesh ? mesh.triangles.toLocaleString(locale) : "—";
  $("size").textContent = mesh ? mesh.dimensions.map(n => Math.round(1000 * n)).join(" × ") + " mm" : "—";
}

function localize() {
  labels = strings[locale];
  document.documentElement.lang = locale;
  $("locale").value = locale;
  $("lang-label").textContent = locale.slice(0, 2).toUpperCase();
  $("guide").href = root + guides[locale];
  document.querySelectorAll("[data-text]").forEach(el => el.textContent = labels[el.dataset.text]);
  document.querySelectorAll("[data-label]").forEach(el => label(el, el.dataset.label));
  $("hint").querySelector("span").textContent = matchMedia("(pointer: coarse)").matches ? labels.touch : labels.help;
  models.forEach(({id}, i) => {
    const button = collection.children[i];
    button.querySelector("span").textContent = labels.models[id].short;
    button.title = labels.models[id].name;
  });
  label($("spin"), running ? "pause" : "rotate");
  label($("expand"), expanded ? "close" : "expand");
  if ($("message").dataset.key) $("message").textContent = labels[$("message").dataset.key];
  refreshCopy();
  if (model) showDetails();
}

function status(key = "") {
  $("message").parentElement.hidden = !key;
  $("message").dataset.key = key;
  $("message").textContent = labels[key] || "";
  $("retry").hidden = key !== "error";
}

function draw(time) {
  request = 0;
  if (canvas.hidden || !view) return;
  if (running) {
    if (previousFrame) camera.yaw = (camera.yaw + .022 * Math.min(80, time - previousFrame)) % 360;
    previousFrame = time;
    schedule();
  }
  view.draw({...camera, mode});
}

function schedule() {
  if (!request) request = requestAnimationFrame(draw);
}

function spin(on) {
  running = on;
  previousFrame = 0;
  label($("spin"), on ? "pause" : "rotate");
  icon($("spin"), on ? "pause" : "play");
  if (on) schedule();
}

function reset() {
  spin(false);
  const [yaw, tilt] = model.view;
  camera = {yaw, tilt, zoom: 1, panX: 0, panY: 0};
  setZoom(1);
}

// Load the selected source once and ignore stale responses after navigation.
async function loadMesh() {
  loading?.abort();
  const controller = new AbortController();
  loading = controller;
  mesh = null;
  showDetails();
  display();
  try {
    const response = await fetch("meshes/" + model.id + ".json", {signal: controller.signal});
    if (!response.ok) throw Error(response.statusText);
    const data = await response.json();
    if (loading !== controller) return;
    if (data.id !== model.id) throw Error("Wrong mesh");
    mesh = data;
    showDetails();
  } catch (error) {
    if (loading !== controller) return;
    console.warn("Mesh unavailable", error);
  }
  loading = null;
  display();
}

function display() {
  const live = mode !== "render";
  let ready = false;
  if (live && mesh) {
    try {
      view ??= new MeshView(canvas);
      if (mesh !== activeMesh) {
        view.setMesh(mesh);
        activeMesh = mesh;
      }
      ready = true;
    } catch (error) {
      console.warn("WebGL unavailable", error);
      spin(false);
    }
  }
  if (!live || (!loading && !ready)) spin(false);
  status(!live || ready ? "" : loading ? "loading" : "error");
  canvas.hidden = !ready;
  image.hidden = ready;
  document.querySelector(".zoom").hidden = !ready;
  stage.classList.toggle("active", ready);
  for (const button of modeButtons) button.setAttribute("aria-pressed", String(button.dataset.mode === mode));
  if (ready) schedule();
}

function chooseMode(next) {
  if (mode === next) return;
  mode = next;
  display();
}

function select(index, update = true) {
  selected = (index + models.length) % models.length;
  model = models[selected];
  if (update) history.pushState(null, "", "#" + model.id);
  for (const button of collection.children) button.setAttribute("aria-pressed", "false");
  const button = collection.children[selected];
  button.setAttribute("aria-pressed", "true");
  if (collection.scrollWidth > collection.clientWidth) {
    collection.scrollLeft += button.getBoundingClientRect().left - collection.getBoundingClientRect().left
      - (collection.clientWidth - button.offsetWidth) / 2;
  }
  image.src = "renders/" + model.id + ".webp";
  points.clear();
  refreshCopy();
  reset();
  loadMesh();
}

function fromAddress() {
  const language = new URL(location.href).searchParams.get("lang");
  const next = Object.hasOwn(strings, language) ? language : "en";
  if (!model || locale !== next) {
    locale = next;
    localize();
  }
  const id = location.hash.slice(1);
  const index = Math.max(0, models.findIndex(model => model.id === id));
  if (selected !== index) select(index, false);
}

for (const [i, item] of models.entries()) {
  const button = document.createElement("button"), preview = document.createElement("img");
  preview.src = "thumbs/" + item.id + ".webp";
  preview.alt = "";
  preview.draggable = false;
  button.className = "thumb";
  button.append(preview, document.createElement("span"));
  button.addEventListener("click", () => { if (selected !== i) select(i); });
  collection.append(button);
}
window.addEventListener("hashchange", fromAddress);
$("prev").onclick = () => select(selected - 1);
$("next").onclick = () => select(selected + 1);
$("locale").onchange = event => {
  locale = event.target.value;
  const url = new URL(location.href);
  if (locale === "en") url.searchParams.delete("lang");
  else url.searchParams.set("lang", locale);
  history.replaceState(null, "", url);
  localize();
};
$("copy").onclick = async () => {
  const text = $("brief").textContent;
  try {
    await navigator.clipboard.writeText(text);
    if ($("brief").textContent === text) refreshCopy(true);
  } catch {
    const selection = window.getSelection();
    selection.selectAllChildren($("brief"));
    $("copy-msg").textContent = labels.copyError;
  }
};

function enable3D() {
  if (mode === "render") chooseMode("solid");
}

function setZoom(zoom) {
  camera.zoom = limit(zoom, .55, 4);
  $("zoom-in").disabled = camera.zoom >= 4;
  $("zoom-out").disabled = camera.zoom <= .55;
  schedule();
}

function orbit(dx, dy) {
  camera.yaw = (camera.yaw + dx) % 360;
  camera.tilt = limit(camera.tilt + dy, -89, 89);
  schedule();
}

function pan(dx, dy) {
  camera.panX = limit(camera.panX + dx, -.46, .46);
  camera.panY = limit(camera.panY + dy, -.46, .46);
  schedule();
}

function expand(full) {
  expanded = full;
  document.body.classList.toggle("expanded", full);
  for (const el of document.querySelectorAll("header, .workspace > :not(#viewer), footer")) el.inert = full;
  label($("expand"), full ? "close" : "expand");
  icon($("expand"), full ? "close" : "expand");
  if (full) stage.focus({preventScroll: true});
  else $("expand").focus({preventScroll: true});
}

for (const button of modeButtons) button.onclick = () => chooseMode(button.dataset.mode);
$("expand").onclick = () => expand(!expanded);
$("retry").onclick = () => { if (mesh) display(); else loadMesh(); };
$("spin").onclick = () => {
  enable3D();
  if (!canvas.hidden || loading) spin(!running);
};
$("zoom-in").onclick = () => setZoom(camera.zoom * 1.2);
$("zoom-out").onclick = () => setZoom(camera.zoom / 1.2);
$("reset").onclick = reset;
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && expanded) expand(false);
});
stage.addEventListener("keydown", event => {
  if (event.target !== stage || event.ctrlKey || event.altKey || event.metaKey) return;
  const move = (x, y) => event.shiftKey ? pan(.06 * x, .06 * y) : orbit(10 * x, -8 * y);
  const keys = {
    ArrowRight: () => move(1, 0), ArrowLeft: () => move(-1, 0),
    ArrowUp: () => move(0, -1), ArrowDown: () => move(0, 1),
    "+": () => setZoom(camera.zoom * 1.2), "=": () => setZoom(camera.zoom * 1.2),
    "-": () => setZoom(camera.zoom / 1.2), "0": reset,
  };
  if (!Object.hasOwn(keys, event.key)) return;
  event.preventDefault();
  enable3D();
  spin(false);
  keys[event.key]();
});

stage.addEventListener("wheel", event => {
  if (event.ctrlKey || event.metaKey || event.target.closest("button")) return;
  event.preventDefault();
  enable3D();
  const pixels = event.deltaY * (event.deltaMode === 0 ? 1 : 16);
  setZoom(camera.zoom * Math.exp(-limit(pixels, -180, 180) * .002));
}, {passive: false});

function distance() {
  const [a, b] = points.values();
  return Math.max(1, Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY));
}
stage.addEventListener("pointerdown", event => {
  if (event.target.closest("button, .status") || event.button !== 0) return;
  points.set(event.pointerId, event);
  stage.setPointerCapture(event.pointerId);
  stage.classList.add("dragging");
  spin(false);
  if (event.pointerType !== "touch" || points.size > 1) enable3D();
});
stage.addEventListener("pointermove", event => {
  const old = points.get(event.pointerId);
  if (!old) return;
  const dx = event.clientX - old.clientX, dy = event.clientY - old.clientY;
  const pinch = points.size >= 2, length = pinch ? distance() : 0;
  if (mode === "render" && !pinch && Math.abs(dx) < 4) return;
  enable3D();
  points.set(event.pointerId, event);
  if (pinch) setZoom(camera.zoom * distance() / length);
  if (event.shiftKey || pinch) {
    const amount = pinch ? .5 : 1;
    pan(amount * dx / stage.clientWidth, amount * dy / stage.clientHeight);
  } else {
    orbit(dx * 230 / stage.clientWidth, dy * 140 / stage.clientHeight);
  }
});
function release(event) {
  if (!points.delete(event.pointerId)) return;
  if (!points.size) stage.classList.remove("dragging");
  if (event.type === "pointerup") enable3D();
}
for (const type of ["pointerup", "pointercancel", "lostpointercapture"]) stage.addEventListener(type, release);
canvas.addEventListener("webglcontextlost", event => {
  event.preventDefault();
  view = activeMesh = null;
  spin(false);
  canvas.hidden = true;
  image.hidden = false;
  document.querySelector(".zoom").hidden = true;
  stage.classList.remove("active");
  if (mode !== "render") status("error");
});
canvas.addEventListener("webglcontextrestored", display);
new ResizeObserver(schedule).observe(stage);
fromAddress();
