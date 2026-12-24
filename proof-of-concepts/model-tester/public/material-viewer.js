import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
const status = document.querySelector("#status"),
  r = new T.WebGLRenderer({ antialias: true });
r.setPixelRatio(Math.min(devicePixelRatio, 1.5));
r.setSize(innerWidth, innerHeight);
document.body.append(r.domElement);
const s = new T.Scene();
s.background = new T.Color("#20282f");
const pm = new T.PMREMGenerator(r),
  env = new RoomEnvironment();
s.environment = pm.fromScene(env, 0.04).texture;
env.dispose();
pm.dispose();
const c = new T.PerspectiveCamera(35, innerWidth / innerHeight, 0.001, 10);
const controls = new OrbitControls(c, r.domElement);
controls.enableDamping = true;
const start = performance.now();
let materials = [],
  frame = 0,
  last = 0,
  times = [];
const gltf = await new GLTFLoader()
  .loadAsync("/assets/samples/gba_translucent_emerald.glb")
  .catch((error) => {
    status.textContent =
      "Could not load the cartridge. Run npm run setup:assets, then reload. " +
      error.message;
    throw error;
  });
s.add(gltf.scene);
gltf.scene.traverse((o) => {
  if (o.isMesh) {
    for (const m of Array.isArray(o.material) ? o.material : [o.material])
      if (m.userData.appearance_role === "shell" && !materials.includes(m))
        materials.push(m);
  }
});
const box = new T.Box3().setFromObject(gltf.scene),
  center = box.getCenter(new T.Vector3());
controls.target.copy(center);
c.position
  .copy(center)
  .add(new T.Vector3(0.035, 0.022, Math.max(0.15, 0.13 / c.aspect)));
controls.update();
const loadms = performance.now() - start;
// Couple frosting to transmission, with a polished clear endpoint and a matte opaque endpoint.
function update() {
  for (const m of materials) {
    m.color.set(document.querySelector("#color").value);
    m.transmission = +document.querySelector("#trans").value;
    m.roughness = 0.08 + 0.72 * Math.pow(1 - m.transmission, 0.8);
    m.metalness = +document.querySelector("#metal").value;
    m.needsUpdate = true;
  }
  window.lastMaterialUpdate = materials.map((m) => ({
    type: m.type,
    color: m.color.getHexString(),
    transmission: m.transmission,
    metalness: m.metalness,
    roughness: m.roughness,
  }));
}
for (const id of ["color", "trans", "metal"])
  document.querySelector("#" + id).addEventListener("input", update);
update();
function loop(now) {
  if (last && frame > 20) {
    times.push(now - last);
    if (times.length > 120) times.shift();
  }
  last = now;
  frame++;
  controls.update();
  r.render(s, c);
  if (frame % 30 === 0) {
    const sorted = [...times].sort((a, b) => a - b),
      median = sorted[Math.floor(sorted.length / 2)] || 0;
    status.textContent = `Loaded in ${loadms.toFixed(0)} ms\n${materials.length} editable shell material · ${materials[0]?.type}\n${r.info.render.calls} main-pass draws · ${r.info.render.triangles.toLocaleString()} triangles\n${r.info.memory.textures} GPU textures · ${r.info.memory.geometries} geometries\nFrame interval median ${median.toFixed(1)} ms\n${materials.map((m) => "Transmission " + m.transmission.toFixed(2) + " · frosting " + m.roughness.toFixed(2) + " · metal " + m.metalness.toFixed(2)).join("\n")}`;
  }
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
addEventListener("resize", () => {
  c.aspect = innerWidth / innerHeight;
  c.updateProjectionMatrix();
  c.position
    .sub(controls.target)
    .setLength(Math.max(0.155, 0.135 / c.aspect))
    .add(controls.target);
  r.setSize(innerWidth, innerHeight);
});
