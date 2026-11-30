// usage: node render.js stills <w> <h> <outdir> t1 t2 ...   |   node render.js video <w> <h> <out.mp4> <fps> [durs]
const http = require("http"), fs = require("fs"), path = require("path"), { spawn } = require("child_process");
const { chromium } = require("playwright");
const root = __dirname;
const types = { ".html": "text/html", ".js": "text/javascript" };
const server = http.createServer((q, r) => {
  const f = path.join(root, decodeURIComponent(q.url.split("?")[0]));
  if (!f.startsWith(root) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r);
});
(async () => {
  const [mode, w, h, out, ...rest] = process.argv.slice(2);
  await new Promise((ok) => server.listen(0, ok));
  const port = server.address().port;
  const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const page = await browser.newPage({ viewport: { width: +w, height: +h } });
  page.on("console", (m) => m.type() === "error" && console.error("page:", m.text()));
  page.on("pageerror", (e) => console.error("pageerror:", e.message));
  const durs = mode === "video" ? rest[1] || "" : process.env.DURS || "";
  await page.goto(`http://localhost:${port}/scene.html?w=${w}&h=${h}&d=${durs}`);
  await page.waitForFunction(() => window.READY, null, { timeout: 120000 });
  if (mode === "stills") {
    fs.mkdirSync(out, { recursive: true });
    for (const t of rest) {
      const d = await page.evaluate((t) => window.grab(t, 0.9), +t);
      fs.writeFileSync(path.join(out, `t${(+t).toFixed(2)}.jpg`), Buffer.from(d.split(",")[1], "base64"));
    }
  } else {
    const fps = +rest[0];
    const total = await page.evaluate(() => window.TOTAL);
    const n = Math.round(total * fps); const f0 = +(process.env.F0 || 0), f1 = +(process.env.F1 || n);
    const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "mjpeg", "-i", "-",
      "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", out], { stdio: ["pipe", "inherit", "inherit"] });
    const t0 = Date.now();
    for (let i = f0; i < f1; i++) {
      const d = await page.evaluate((t) => window.grab(t, 0.93), i / fps);
      if (!ff.stdin.write(Buffer.from(d.split(",")[1], "base64"))) await new Promise((r) => ff.stdin.once("drain", r));
      if (i % 60 === 0) console.log(`frame ${i}/${n}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end(); await new Promise((r) => ff.on("close", r));
    console.log("done", n, "frames", total.toFixed(2), "s");
  }
  await browser.close(); server.close();
})();
