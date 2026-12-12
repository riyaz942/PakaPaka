// npm install --no-save lottie-web playwright-core in a tools directory; expose it with NODE_PATH.
// CHROME_PATH=<chromium> node render_lesson_v2.cjs            full check, GIF, still, check frames
// FRAMES=15,29,44,119 OUT=<dir> node render_lesson_v2.cjs     only those frames, as PNGs
// CLIP=<json> overrides the clip. No project npm dependencies change.
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const { chromium } = require('playwright-core');
const player = process.env.LOTTIE_PLAYER || require.resolve('lottie-web/build/player/lottie.min.js');
const clipPath = process.env.CLIP || path.join(__dirname, 'alpi-lesson-complete-v2.json');
const clip = JSON.parse(fs.readFileSync(clipPath));
const only = process.env.FRAMES ? process.env.FRAMES.split(',').map(Number) : null;
(async () => {
  const scratch = only ? process.env.OUT : fs.mkdtempSync(path.join(os.tmpdir(), 'lesson-complete-v2-'));
  fs.mkdirSync(scratch, {recursive: true});
  const browser = await chromium.launch({
    executablePath: process.env.CHROME_PATH,
    headless: true,
    args: ['--disable-background-timer-throttling', '--disable-renderer-backgrounding'],
  });
  try {
    const page = await browser.newPage({ viewport: { width: clip.w, height: clip.h } });
    page.on('pageerror', error => { throw error; });
    await page.setContent(`<style>*{margin:0}</style><div id="stage" style="width:${clip.w}px;height:${clip.h}px"></div>`);
    await page.addScriptTag({path: player});
    const playback = await page.evaluate(async animationData => {
      const a = window.clip = lottie.loadAnimation({
        container: document.querySelector('#stage'), renderer: 'canvas',
        autoplay: false, loop: false, animationData,
      });
      a.setSubframe(false);
      return await new Promise((resolve, reject) => {
        const timer = setTimeout(() => reject(Error('Playback did not finish')), 10000);
        const seen = new Set();
        a.addEventListener('enterFrame', e => seen.add(Math.floor(e.currentTime)));
        a.addEventListener('complete', () => {
          clearTimeout(timer);
          resolve({ version: lottie.version, frames: a.totalFrames, last: a.currentFrame, sampled: seen.size });
        });
        a.play();
      });
    }, clip);
    if (playback.last !== 119 || playback.frames !== 120 || playback.sampled < 2) {
      throw Error('Unexpected timeline ' + JSON.stringify(playback));
    }
    console.log('lottie-web played to completion', playback);
    for (const frame of only || [...Array(clip.op).keys()]) {
      const png = await page.evaluate(frame => {
        window.clip.goToAndStop(frame, true);
        return document.querySelector('canvas').toDataURL('image/png').split(',')[1];
      }, frame);
      fs.writeFileSync(path.join(scratch, String(frame) + '.png'), Buffer.from(png, 'base64'));
    }
    if (!only) {
    fs.mkdirSync(path.join(__dirname, 'check-frames'), {recursive:true});
    const checkedFrames = [0, 6, 15, 22, 29, 38, 44, 58, 66, 84, 104, 119];
    for (const file of fs.readdirSync(path.join(__dirname, 'check-frames'))) {
      const match = /^frame-(\d{3})\.png$/.exec(file);
      if (match && !checkedFrames.includes(Number(match[1]))) fs.rmSync(path.join(__dirname,'check-frames',file));
    }
    for (const f of checkedFrames) {
      fs.copyFileSync(path.join(scratch, f+'.png'), path.join(__dirname, 'check-frames', 'frame-'+String(f).padStart(3,'0')+'.png'));
    }
    }
    // Also exercise the exact WASM player used in this checkout, if installed.
    const dist = path.resolve(__dirname, '../../../mobile/node_modules/@lottiefiles/dotlottie-web/dist');
    if (!fs.existsSync(path.join(dist, 'dotlottie-player.wasm'))) throw Error('dotLottie player not installed in mobile/');
    const result = await page.evaluate(async ({ bundle, wasm, animation, frames }) => {
      const webCanvas = document.querySelector('canvas');
      const sample = document.createElement('canvas');
      sample.width = animation.w / 2;
      sample.height = animation.h / 2;
      const ctx = sample.getContext('2d', {willReadFrequently:true});
      function pixels(canvas) {
        ctx.clearRect(0,0,sample.width,sample.height);
        ctx.drawImage(canvas,0,0,sample.width,sample.height);
        return ctx.getImageData(0,0,sample.width,sample.height).data;
      }
      // Dark interiors (pupils, mouth, hooves) count too: a missing eye leaves the silhouette unchanged.
      function ink(data,i) {
        const light = (data[i]+data[i+1]+data[i+2])/3;
        return data[i+3]*Math.min(1,Math.max(0,(115-light)/80));
      }
      const moduleUrl = URL.createObjectURL(new Blob([bundle], {type:'application/javascript'}));
      const { DotLottie } = await import(moduleUrl);
      const bytes = Uint8Array.from(atob(wasm), c => c.charCodeAt(0));
      DotLottie.setWasmUrl(URL.createObjectURL(new Blob([bytes], {type:'application/wasm'})));
      const canvas = document.createElement('canvas');
      canvas.width = animation.w;
      canvas.height = animation.h;
      document.body.replaceChildren(canvas);
      const dot = new DotLottie({canvas, data: animation, autoplay: false, loop: false,
        renderConfig: {autoResize:false, freezeOnOffscreen:false, devicePixelRatio:1}});
      await new Promise((resolve, reject) => {
        const timer = setTimeout(() => reject(Error('dotLottie did not load')), 10000);
        dot.addEventListener('load', () => {clearTimeout(timer); resolve();});
        dot.addEventListener('loadError', e => reject(e.error));
      });
      const differences = [];
      for (const f of frames) {
        window.clip.goToAndStop(f,true);
        const ref = pixels(webCanvas);
        dot.setFrame(f);
        await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
        const actual = pixels(canvas);
        let alphaDiff=0, alphaArea=0, inkDiff=0, inkArea=0;
        for (let i=0; i<ref.length; i+=4) {
          alphaDiff += Math.abs(actual[i+3]-ref[i+3]);
          alphaArea += Math.max(actual[i+3],ref[i+3]);
          const d=ink(actual,i), w=ink(ref,i);
          inkDiff += Math.abs(d-w);
          inkArea += Math.max(d,w);
        }
        differences.push({frame:f, alpha:alphaDiff/Math.max(1,alphaArea), ink:inkDiff/Math.max(1,inkArea)});
      }
      dot.destroy();
      return differences;
    }, {bundle: fs.readFileSync(path.join(dist,'index.js'),'utf8'),
        wasm: fs.readFileSync(path.join(dist,'dotlottie-player.wasm'),'base64'), animation:clip,
        frames: only || [...Array(clip.op).keys()]});
    const mismatches=result.filter(d=>d.alpha>.06 || d.ink>.12);
    if (mismatches.length) throw Error('Player mismatch: '+JSON.stringify(mismatches));
    console.log('dotLottie vs lottie-web: compared silhouette and dark ink in all',result.length,'frames',
      '(max differences '+(100*Math.max(...result.map(d=>d.alpha))).toFixed(2)+'%, '+
      (100*Math.max(...result.map(d=>d.ink))).toFixed(2)+'%).');
    if (!only) execFileSync('python3', [path.join(__dirname, 'export_lesson_v2.py'), scratch], {stdio:'inherit'});
  } finally {
    await browser.close();
    if (!only) fs.rmSync(scratch, {recursive: true, force: true});
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
