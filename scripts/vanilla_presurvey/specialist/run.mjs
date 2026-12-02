import { createHash } from "node:crypto";
import { readFile, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import { join, dirname } from "node:path";
import { performance } from "node:perf_hooks";
import chromiumBinary from "@sparticuz/chromium";
import { chromium } from "playwright";

const [jar, inputs, output] = process.argv.slice(2);
const resolve = createRequire(import.meta.url).resolve;
const bmr = dirname(resolve("block-model-renderer/package.json"));
const three = dirname(resolve("three"));
const routes = new Map([
  ["/", ["text/html", Buffer.from("<!doctype html><meta charset=utf-8><title>VAN-001 preflight</title>")]],
  ["/official.jar", ["application/zip", await readFile(jar)]],
  ["/bundled.zip", ["application/zip", await readFile(join(bmr, "assets.zip"))]],
  ["/bmr.js", ["text/javascript", await readFile(join(bmr, "dist/block-model-renderer.min.js"))]],
  ["/three.js", ["text/javascript", await readFile(join(three, "three.module.js"))]],
]);
const sha = input => createHash("sha256").update(input).digest("hex");
const request = JSON.parse(await readFile(inputs));
const binary = await chromiumBinary.executablePath();
const origin = "http://127.0.0.1";
const started = performance.now();
const browser = await chromium.launch({ executablePath: binary, args: chromiumBinary.args,
  headless: true });
try {
  const context = await browser.newContext({ serviceWorkers: "block" });
  const blocked = new Set();
  await context.route("**/*", async route => {
    const url = new URL(route.request().url());
    const asset = url.origin === origin && routes.get(url.pathname);
    if (!asset) {
      blocked.add(url.origin + url.pathname);
      return route.abort();
    }
    return route.fulfill({ contentType: asset[0], body: asset[1] });
  });
  const page = await context.newPage();
  await page.goto(origin, { waitUntil: "domcontentloaded" });
  page.setDefaultTimeout(120000);
  console.error("Chromium ready");
  const startupMs = performance.now() - started;
  const renderStarted = performance.now();
  page.on("console", message => { if (message.type()==="debug") console.error(message.text()); });
  const result = await page.evaluate(async cases => {
    const BMR = await import("/bmr.js");
    const THREE = await import("/three.js");
    BMR.configure({ THREE, assetsUrl: "/bundled.zip" });
    const options = { width: 256, height: 256, animated: false };
    const official = await (await fetch("/official.jar")).arrayBuffer();
    console.debug("VAN-001 archive available");
    const assets = await BMR.prepareAssets(official, { version: "1.21.11", defaults: "game", cache: true });
    console.debug("VAN-001 pack prepared");
    const rows = [];
    const gl = new OffscreenCanvas(1, 1).getContext("webgl2");
    const debug = gl?.getExtension("WEBGL_debug_renderer_info");
    const gpu = debug ? gl.getParameter(debug.UNMASKED_RENDERER_WEBGL) : gl?.getParameter(gl.RENDERER);
    async function trial(item) {
      const began = performance.now();
      const { scene, camera } = await BMR.makeModelScene();
      const [center, direction, up, scale, near, far] = item.camera;
      camera.fitAspect = false;
      camera.left = camera.bottom = -scale / 2;
      camera.right = camera.top = scale / 2;
      camera.near = near;
      camera.far = far;
      camera.position.fromArray(center).addScaledVector(new THREE.Vector3(...direction), 4 * scale);
      camera.up.fromArray(up);
      camera.lookAt(...center);
      camera.updateProjectionMatrix();
      camera.updateMatrixWorld(true);
      const actualCamera = { position: camera.position.toArray(), up: camera.up.toArray(), near: camera.near,
        far: camera.far, scale: camera.right - camera.left, projection: "orthographic" };
      const refs = item.special_block
        ? await BMR.parseBlockstate(assets, item.special_block, { randomOffset: false })
        : item.models;
      const models = [];
      let firstFrames = 0;
      let triangles = 0;
      let nonNearest = 0;
      const positions = new Map();
      const faceUV = [];
      const materialFlags = { translucent: 0, alphaTest: 0 };
      for (const ref of refs) {
        const model = await BMR.resolveModelData(assets, ref);
        if (item.control === "wrong_texture") model.textures = { ...model.textures, all: "minecraft:block/magma" };
        if (item.control === "wrong_uv") {
          model.elements = model.elements.map(e => ({ ...e, faces: Object.fromEntries(
            Object.entries(e.faces).map(([face, value]) => [face, { ...value, uv: [0, 0, 8, 8] }])) }));
        }
        const group = await BMR.loadModel(assets, model, { parent: scene, lighting: "off", emission: 0,
          animate: false, mergeElements: false });
        if (!group) continue;
        const animation = BMR.createAnimator(group);
        if (animation.animated) {
          animation.update(0);
          firstFrames++;
        }
        group.updateMatrixWorld(true);
        models.push({ reference: ref.model ?? null, x: ref.x ?? 0, y: ref.y ?? 0,
          uvlock: ref.uvlock ?? false, elements: group.userData.model?.elements?.length ?? 0 });
        group.traverse(mesh => {
          const point = mesh.geometry?.getAttribute("position");
          if (!mesh.isMesh || !point) return;
          const index = mesh.geometry.index;
          const uv = mesh.geometry.getAttribute("uv");
          for (const part of mesh.geometry.groups) {
            const mat = Array.isArray(mesh.material) ? mesh.material[part.materialIndex] : mesh.material;
            if (!mat?.visible) continue;
            triangles += part.count / 3;
            materialFlags.translucent += Number(!!mat.transparent);
            materialFlags.alphaTest += Number(mat.alphaTest > 0);
            const texture = mat.map ?? mat.uniforms?.map?.value;
            nonNearest += Number(!!texture && texture.magFilter !== THREE.NearestFilter);
            const corners = new Map();
            for (let i = part.start; i < part.start + part.count; i++) {
              const offset = index ? index.getX(i) : i;
              const vertex = new THREE.Vector3().fromBufferAttribute(point, offset)
                .applyMatrix4(mesh.matrixWorld).toArray();
              positions.set(vertex.map(x => x.toFixed(6)).join(","), vertex);
              if (uv) {
                const coords = [uv.getX(offset), uv.getY(offset)];
                corners.set(JSON.stringify([vertex, coords]), [vertex, coords]);
              }
            }
            if (corners.size) faceUV.push([...corners.values()]);
          }
        });
      }
      if (!triangles) return { id: item.id, actualCamera, models, triangles, ms: performance.now() - began };
      const canvas = await BMR.renderModelScene(scene, camera, options);
      const blob = canvas.convertToBlob ? await canvas.convertToBlob({ type: "image/png" })
        : await new Promise(done => canvas.toBlob(done, "image/png"));
      const bytes = new Uint8Array(await blob.arrayBuffer());
      let binary = "";
      for (const byte of bytes) binary += String.fromCharCode(byte);
      return { id: item.id, actualCamera, models, triangles, nonNearest, firstFrames,
        materialFlags, positions: [...positions.values()], faceUV, png: btoa(binary), ms: performance.now() - began };
    }
    const sourcePack = cases.some(item => item.inspect) ? await BMR.zipAssets(official) : null;
    const inspected = new Map();
    async function inspect(ref) {
      const key = ref.model;
      if (!inspected.has(key)) {
        const model = await BMR.resolveModelData(assets, { model:key, type:"block" });
        const elements = model?.elements ?? [];
        const slots = model?.textures ?? {};
        let abstract = false, missing = false;
        for (const e of elements) {
          for (const face of Object.values(e.faces)) {
            let texture = face.texture;
            const seen = new Set();
            while (typeof texture === "string" && texture.startsWith("#")) {
              if (seen.has(texture)) break;
              seen.add(texture);
              texture=slots[texture.slice(1)];
            }
            if (typeof texture !== "string" || texture.startsWith("#")) abstract = true;
            else {
              const [namespace, path] = texture.includes(":") ? texture.split(":") : ["minecraft",texture];
              if (!await sourcePack.read("assets/"+namespace+"/textures/"+path+".png")) missing = true;
            }
          }
        }
        inspected.set(key,!elements.length ? "NO_GEOMETRY" : abstract ? "ABSTRACT_MODEL"
          : missing ? "INPUT_UNSUPPORTED" : "INPUT_SUPPORTED");
      }
      return inspected.get(key);
    }
    for (const item of cases) {
      try {
        if (item.inspect) {
          const declarations=[...new Set(await Promise.all(item.models.map(inspect)))];
          const status=declarations.length===1 ? declarations[0] : "HOLD";
          rows.push({id:item.id, status});
        } else rows.push(await trial(item));
      }
      catch (error) { rows.push({ id: item.id, error: String(error) }); }
    }
    return { gpu, rows, browserHeap: performance.memory?.usedJSHeapSize ?? null };
  }, request);
  for (const row of result.rows) {
    if (!row.png) continue;
    const raw = Buffer.from(row.png, "base64");
    delete row.png;
    row.png_sha256 = sha(raw);
    await writeFile(join(output, row.id + ".png"), raw, { flag: "wx" });
  }
  await writeFile(join(output, "execution.json"), JSON.stringify({ browser: browser.version(),
    browser_binary_sha256: sha(await readFile(binary)), node: process.version,
    bundled_sha256: sha(routes.get("/bundled.zip")[1]), renderer_module_sha256: sha(routes.get("/bmr.js")[1]),
    three_module_sha256: sha(routes.get("/three.js")[1]), startup_ms: startupMs,
    batch_ms: performance.now() - renderStarted, node_peak_rss_kib: process.resourceUsage().maxRSS,
    blocked_external_requests: [...blocked], ...result }));
} finally {
  await browser.close();
}
