import { execFileSync } from "node:child_process";
import { readFile, stat } from "node:fs/promises";
import { resolve, extname, sep } from "node:path";
import { createHash } from "node:crypto";
import chromiumBinary from "@sparticuz/chromium";
import { chromium } from "playwright";

const [workspace, jar] = process.argv.slice(2);
const root = resolve(workspace);
const jarBytes = await readFile(jar);
if (createHash("sha256").update(jarBytes).digest("hex") !==
    "1473c9489ac50fda3c435049a76a70d61a10b8610db27f5ba9d8756b686cd3bd") throw Error("official JAR pin");
if (execFileSync("git", ["-C",root,"rev-parse","HEAD"],{encoding:"utf8"}).trim() !==
    "a9603c8f144de07ef2fad03102fe0ef648ff014e") throw Error("Blockbench source pin");
const member = relative => execFileSync("unzip",["-p",jar,"assets/minecraft/"+relative]);
const model = { ...JSON.parse(member("models/block/pitcher_plant_bottom.json")), format_version:"1.21.11" };
const input = { model, texture: "data:image/png;base64," + member("textures/block/pitcher_crop_bottom_stage_4.png").toString("base64") };
const mime = { ".html":"text/html", ".js":"text/javascript", ".css":"text/css",
  ".json":"application/json", ".png":"image/png", ".svg":"image/svg+xml",
  ".woff2":"font/woff2", ".ttf":"font/ttf" };
const browser = await chromium.launch({ executablePath: await chromiumBinary.executablePath(),
  args: chromiumBinary.args, headless: true });
try {
  const context = await browser.newContext({ viewport: { width: 1024, height: 768 }, serviceWorkers: "block" });
  await context.route("**/*", async route => {
    const url = new URL(route.request().url());
    if (url.origin !== "http://127.0.0.1") return route.abort();
    const name = url.pathname==="/" ? "index.html" : decodeURIComponent(url.pathname.slice(1));
    const path = resolve(root,name);
    if (!path.startsWith(root+sep)) return route.abort();
    const isFile = await stat(path).then(s=>s.isFile(),()=>false);
    if (!isFile) return route.fulfill({status:404});
    return route.fulfill({ path, contentType:mime[extname(path)]??"application/octet-stream" });
  });
  const page=await context.newPage();
  const errors=[];
  page.on("pageerror", e=>errors.push(String(e)));
  await page.goto("http://127.0.0.1",{waitUntil:"domcontentloaded"});
  await page.waitForFunction(()=>window.Blockbench?.setup_successful && window.Codecs?.java_block,{},{timeout:30000});
  const result=await page.evaluate(async ({model,texture})=>{
    Codecs.java_block.load(model,{path:"pitcher_plant_bottom.json"},{resolve_parent:false});
    await Promise.all(Texture.all.map(source => new Promise(resolve => {
      source.img.addEventListener("load",resolve,{once:true});
      source.fromDataURL(texture);
      if (source.img.complete) resolve();
    })));
    Preview.selected.loadAnglePreset({position:[24,24,-24],target:[0,8,0],projection:"orthographic",zoom:1});
    const png=await new Promise(done=>Preview.selected.screenshot({width:256,height:256,crop:false},done));
    return { png, elements:Cube.all.length, textures:Texture.all.length, projectVersion:Project.java_block_version };
  },input);
  const raw=Buffer.from(result.png.split(",")[1],"base64");
  if (raw.subarray(1,4).toString()!=="PNG" || raw.readUInt32BE(16)!==256 || raw.readUInt32BE(20)!==256 ||
      result.elements!==2 || !result.textures) throw Error("unexpected Blockbench output");
  delete result.png;
  console.log(JSON.stringify({...result,browser:browser.version(),bytes:raw.length,sha256:createHash("sha256").update(raw).digest("hex"),
    resolution:[256,256],browserErrorCount:errors.length, browserErrors:errors.map(e=>e.slice(0,150)),scope:"AUTOMATED_VISUAL_ONLY",media_transferred:false}));
} finally {
  await browser.close();
}
