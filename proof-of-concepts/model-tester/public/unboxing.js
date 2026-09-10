import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
const $ = (id) => document.getElementById(id),
  clamp = T.MathUtils.clamp;
const smooth = (a, b, x) => {
  const t = clamp((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
};
let renderer,
  camera,
  scene,
  mixer,
  packageScene,
  manualAnchor,
  tray,
  materials = [],
  ready = false,
  progress = 0;
const entities = {},
  pointers = new Map(),
  ray = new T.Raycaster(),
  identity = new T.Quaternion();
let selected = "cartridge",
  inspect = false,
  gesture = null,
  dirty = true;
const view = new T.Group();
function entity(name, model, center) {
  const outer = new T.Group(),
    motion = new T.Group();
  outer.add(motion);
  motion.add(model);
  model.position.sub(center);
  view.add(outer);
  return (entities[name] = {
    outer,
    motion,
    model,
    center,
    offset: new T.Vector3(),
    rotation: new T.Quaternion(),
  });
}
function resize() {
  const mobile = innerWidth < 700,
    stage = $("stage").getBoundingClientRect(),
    panel = $("panel").getBoundingClientRect(),
    viewport = $("viewport");
  viewport.style.left = mobile ? "0px" : "310px";
  viewport.style.top = mobile ? "90px" : "100px";
  viewport.style.bottom = mobile
    ? Math.max(110, stage.bottom - panel.top + 10) + "px"
    : "100px";
  const w = viewport.clientWidth,
    h = viewport.clientHeight;
  renderer.setSize(w, h);
  camera.aspect = w / h;
  const distance = Math.max(
    0.53,
    0.34 / (2 * Math.tan(T.MathUtils.degToRad(camera.fov / 2)) * camera.aspect),
  );
  camera.position.set(0.11, 0.205, distance);
  camera.lookAt(0, 0.135, 0);
  camera.updateProjectionMatrix();
  dirty = true;
}
function setProgress() {
  progress = clamp(
    scrollY / (document.documentElement.scrollHeight - innerHeight),
    0,
    1,
  );
  $("progress").value = Math.round(progress * 1000);
  $("percentage").textContent = Math.round(progress * 100) + "%";
  $("phase").textContent =
    progress < 0.08
      ? "01 / Closed box"
      : progress < 0.3
        ? "02 / Open the flaps"
        : progress < 0.58
          ? "03 / Lift the tray"
          : progress < 0.96
            ? "04 / Take a closer look"
            : "05 / Unpacked";
  dirty = true;
}
function jump(p) {
  window.scrollTo({
    top: p * (document.documentElement.scrollHeight - innerHeight),
    behavior: "instant",
  });
  setProgress();
}
// Couple frosting to transmission for this preview; retain the original normal map and clearcoat.
function updateMaterial() {
  for (const m of materials) {
    m.color.set($("color").value);
    m.transmission = +$("trans").value;
    m.roughness = 0.08 + 0.72 * Math.pow(1 - m.transmission, 0.8);
    m.metalness = +$("metal").value;
    m.needsUpdate = true;
  }
  dirty = true;
}
function pose() {
  const framing = smooth(0, 0.7, progress),
    lookY = 0.075 + 0.06 * framing;
  const distance = Math.max(
    0.4 + 0.13 * framing,
    (0.2 + 0.24 * framing) /
      (2 * Math.tan(T.MathUtils.degToRad(camera.fov / 2)) * camera.aspect),
  );
  camera.position.set(0.11, lookY + 0.07, distance);
  camera.lookAt(0, lookY, 0);
  // Only the outward leg of the existing animation is scrubbed; reverse scroll retraces it.
  mixer.setTime(0.033334 + progress * 12);
  packageScene.updateMatrixWorld(true);
  const manualPosition = manualAnchor.position.clone();
  const manualRotation = manualAnchor.quaternion.clone();
  const trayLift = tray.position.y,
    free = smooth(0.58, 0.9, progress);
  const positions = {
    box: entities.box.center.clone(),
    manual: manualPosition,
    cartridge: new T.Vector3(0, 0.1013 + trayLift, 0.0038),
  };
  positions.manual.x += 0.045 * smooth(0.72, 1, progress);
  // Lift toward the viewer before moving sideways, clearing the pocket's retaining lip.
  positions.cartridge.z += 0.037 * smooth(0.5, 0.7, progress);
  positions.cartridge.x -= 0.105 * smooth(0.68, 0.95, progress);
  positions.cartridge.y += 0.02 * smooth(0.68, 0.95, progress);
  for (const [name, e] of Object.entries(entities)) {
    const weight = name === "box" ? smooth(0, 0.3, progress) : free;
    e.outer.position.copy(positions[name]).addScaledVector(e.offset, weight);
    e.outer.quaternion.copy(name === "manual" ? manualRotation : identity);
    e.motion.quaternion.copy(identity).slerp(e.rotation, weight);
  }
  scene.updateMatrixWorld(true);
}
function targetAt(e) {
  const rect = renderer.domElement.getBoundingClientRect();
  ray.setFromCamera(
    new T.Vector2(
      ((e.clientX - rect.left) / rect.width) * 2 - 1,
      (-(e.clientY - rect.top) / rect.height) * 2 + 1,
    ),
    camera,
  );
  const hits = ray.intersectObjects(
    Object.values(entities).map((e) => e.outer),
    true,
  );
  for (const h of hits) {
    let o = h.object,
      visible = true;
    for (let a = o; a; a = a.parent) if (!a.visible) visible = false;
    if (!visible) continue;
    while (o && o.parent !== view) o = o.parent;
    const name = Object.keys(entities).find((k) => entities[k].outer === o);
    if (name) return name;
  }
  return null;
}
function begin(e) {
  if (!ready || (e.pointerType === "touch" && !inspect)) return;
  if (progress < 0.6 && selected !== "scene") {
    $("hint").textContent = "Unpack a little further to inspect each item.";
    return;
  }
  if (pointers.size === 0) {
    const name = selected === "scene" ? "scene" : targetAt(e) || selected;
    selected = name;
    $("subject").value = name;
  }
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  renderer.domElement.setPointerCapture(e.pointerId);
  gesture = { x: e.clientX, y: e.clientY };
}
function move(e) {
  if (!pointers.has(e.pointerId)) return;
  const old = pointers.get(e.pointerId),
    dx = e.clientX - old.x,
    dy = e.clientY - old.y;
  old.x = e.clientX;
  old.y = e.clientY;
  const pan = e.shiftKey || e.buttons === 2 || pointers.size > 1;
  const obj = selected === "scene" ? null : entities[selected];
  if (pan) {
    const distance = camera.position.distanceTo(new T.Vector3(0, 0.15, 0)),
      factor =
        (2 * distance * Math.tan(T.MathUtils.degToRad(camera.fov / 2))) /
        renderer.domElement.clientHeight;
    const v = new T.Vector3()
      .setFromMatrixColumn(camera.matrixWorld, 0)
      .multiplyScalar(dx * factor)
      .addScaledVector(
        new T.Vector3().setFromMatrixColumn(camera.matrixWorld, 1),
        -dy * factor,
      );
    if (obj)
      obj.offset.add(v.applyQuaternion(view.quaternion.clone().invert()));
    else view.position.add(v);
  } else {
    const axisY = new T.Vector3().setFromMatrixColumn(camera.matrixWorld, 1),
      axisX = new T.Vector3().setFromMatrixColumn(camera.matrixWorld, 0);
    const inverse = (
      obj
        ? obj.outer.getWorldQuaternion(new T.Quaternion())
        : new T.Quaternion()
    ).invert();
    axisY.applyQuaternion(inverse);
    axisX.applyQuaternion(inverse);
    const q = new T.Quaternion()
      .setFromAxisAngle(axisY, dx * 0.008)
      .multiply(new T.Quaternion().setFromAxisAngle(axisX, dy * 0.008));
    if (obj) obj.rotation.premultiply(q);
    else view.quaternion.premultiply(q);
  }
  dirty = true;
}
function end(e) {
  pointers.delete(e.pointerId);
  gesture = null;
}
function reset() {
  for (const e of Object.values(entities)) {
    e.offset.set(0, 0, 0);
    e.rotation.identity();
  }
  view.position.set(0, 0, 0);
  view.quaternion.identity();
  resize();
  dirty = true;
}
function mode(value) {
  inspect = value;
  renderer.domElement.style.touchAction = value ? "none" : "pan-y";
  $("scrollMode").setAttribute("aria-pressed", String(!value));
  $("inspectMode").setAttribute("aria-pressed", String(value));
  $("hint").textContent = value
    ? "Drag to rotate. Two fingers or Shift-drag to pan."
    : "Scroll down to unpack. Scroll up to put everything back.";
}
async function init() {
  renderer = new T.WebGLRenderer({
    antialias: true,
    powerPreference: "high-performance",
  });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.1;
  $("viewport").append(renderer.domElement);
  scene = new T.Scene();
  scene.background = new T.Color("#20282f");
  scene.add(view);
  scene.add(new T.HemisphereLight(0xffffff, 0x536474, 1.1));
  camera = new T.PerspectiveCamera(35, 1, 0.001, 10);
  const pm = new T.PMREMGenerator(renderer),
    env = new RoomEnvironment(),
    target = pm.fromScene(env, 0.04);
  scene.environment = target.texture;
  env.dispose();
  pm.dispose();
  resize();
  const loader = new GLTFLoader();
  const [box, manual, cart] = await Promise.all([
    loader.loadAsync(
      "/assets/models/gameboyadvance_box/gameboyadvance_box.glb",
    ),
    loader.loadAsync(
      "/assets/models/gameboyadvance_manual/gameboyadvance_manual.glb",
    ),
    loader.loadAsync("/assets/samples/gba_translucent_emerald.glb"),
  ]);
  packageScene = box.scene;
  packageScene.traverse((o) => {
    if (o.name.startsWith("Leaf_") && !o.isBone) o.visible = false;
  });
  mixer = new T.AnimationMixer(packageScene);
  mixer.clipAction(box.animations[0]).play();
  manualAnchor = packageScene.getObjectByName("Manual_Reveal");
  tray = packageScene.getObjectByName("Tray");
  // Bone sampling stays in the original package coordinates, independent of inspection transforms.
  const boxCenter = new T.Vector3(0, 0.0625, 0);
  entity("box", packageScene, boxCenter);
  const manualCenter = new T.Box3()
    .setFromObject(manual.scene)
    .getCenter(new T.Vector3());
  entity("manual", manual.scene, manualCenter);
  const cartCenter = new T.Box3()
    .setFromObject(cart.scene)
    .getCenter(new T.Vector3());
  entity("cartridge", cart.scene, cartCenter);
  cart.scene.traverse((o) => {
    if (o.isMesh)
      for (const m of Array.isArray(o.material) ? o.material : [o.material])
        if (m.userData.appearance_role === "shell" && !materials.includes(m))
          materials.push(m);
  });
  // Read the animation's local reveal transform, avoiding the inspected box's parent transform.
  updateMaterial();
  ready = true;
  $("loading").hidden = true;
  renderer.domElement.addEventListener("pointerdown", begin);
  renderer.domElement.addEventListener("pointermove", move);
  renderer.domElement.addEventListener("pointerup", end);
  renderer.domElement.addEventListener("pointercancel", end);
  renderer.domElement.addEventListener("lostpointercapture", end);
  renderer.domElement.addEventListener("contextmenu", (e) =>
    e.preventDefault(),
  );
  renderer.domElement.addEventListener("webglcontextlost", (e) => {
    e.preventDefault();
    ready = false;
    $("loading").hidden = false;
    $("loading").textContent =
      "Graphics paused. Reload this page to restore the models.";
  });
  setProgress();
  new ResizeObserver(resize).observe($("panel"));
  function loop() {
    requestAnimationFrame(loop);
    if (!ready || document.hidden || !dirty) return;
    pose();
    renderer.render(scene, camera);
    dirty = false;
  }
  loop();
}
for (const id of ["color", "trans", "metal"])
  $(id).addEventListener("input", updateMaterial);
$("subject").onchange = (e) => (selected = e.target.value);
$("progress").oninput = (e) => jump(+e.target.value / 1000);
$("unpack").onclick = () => jump(1);
$("repack").onclick = () => jump(0);
$("reset").onclick = reset;
$("scrollMode").onclick = () => mode(false);
$("inspectMode").onclick = () => mode(true);
addEventListener("scroll", setProgress, { passive: true });
addEventListener("resize", () => {
  if (renderer) {
    resize();
    setProgress();
  }
});
document.addEventListener("visibilitychange", () => (dirty = true));
init().catch((error) => {
  console.error(error);
  $("loading").hidden = false;
  $("loading").textContent =
    "Could not load the models. Run npm run setup:assets, then reload. " +
    error.message;
});
