// npm install --no-save lottie-web playwright-core in your tools environment.
// Set CHROME_PATH to a Chromium executable, then run node render_lesson.cjs.
// Requires Pillow for the final still and GIF. No project npm dependencies change.
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const { chromium } = require('playwright-core');
const player = process.env.LOTTIE_PLAYER || require.resolve('lottie-web/build/player/lottie.min.js');
const clip = JSON.parse(fs.readFileSync(path.join(__dirname, 'alpi-lesson-complete.json')));
(async () => {
  const scratch = fs.mkdtempSync(path.join(os.tmpdir(), 'lesson-complete-'));
  const browser = await chromium.launch({
    executablePath: process.env.CHROME_PATH,
    headless: true,
    args: ['--disable-background-timer-throttling', '--disable-renderer-backgrounding'],
  });
  try {
    const page = await browser.newPage({ viewport: { width: clip.w, height: clip.h } });
    page.on('pageerror', error => { throw error; });
    await page.setContent('<style>*{margin:0}</style><div id="stage" style="width:800px;height:724px"></div>');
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
    for (let frame = 0; frame < clip.op; frame++) {
      const png = await page.evaluate(frame => {
        window.clip.goToAndStop(frame, true);
        return document.querySelector('canvas').toDataURL('image/png').split(',')[1];
      }, frame);
      fs.writeFileSync(path.join(scratch, String(frame) + '.png'), Buffer.from(png, 'base64'));
    }
    if (process.env.LOTTIE_FRAMES_DIR) {
      fs.mkdirSync(process.env.LOTTIE_FRAMES_DIR, {recursive:true});
      for (let f=0; f<clip.op; f++) fs.copyFileSync(path.join(scratch,f+'.png'), path.join(process.env.LOTTIE_FRAMES_DIR,f+'.png'));
    }
    fs.mkdirSync(path.join(__dirname, 'check-frames'), {recursive:true});
    const checkedFrames = [0,8,12,16,19,21,23,25,30,35,38,40,45,51,57,61,63,66,69,72,75,78,82,88,103,119];
    for (const file of fs.readdirSync(path.join(__dirname, 'check-frames'))) {
      const match = /^frame-(\d{3})\.png$/.exec(file);
      if (match && !checkedFrames.includes(Number(match[1]))) fs.rmSync(path.join(__dirname,'check-frames',file));
    }
    for (const f of checkedFrames) {
      fs.copyFileSync(path.join(scratch, f+'.png'), path.join(__dirname, 'check-frames', 'frame-'+String(f).padStart(3,'0')+'.png'));
    }
    // Also exercise the exact WASM player used in this checkout, if installed.
    const dist = path.resolve(__dirname, '../../../mobile/node_modules/@lottiefiles/dotlottie-web/dist');
    if (fs.existsSync(path.join(dist, 'dotlottie-player.wasm'))) {
      const result = await page.evaluate(async ({ bundle, wasm, animation }) => {
        const webCanvas = document.querySelector('canvas');
        const sample = document.createElement('canvas');
        sample.width = 400;
        sample.height = 362;
        const ctx = sample.getContext('2d', {willReadFrequently:true});
        function pixels(canvas) {
          ctx.clearRect(0,0,sample.width,sample.height);
          ctx.drawImage(canvas,0,0,sample.width,sample.height);
          return ctx.getImageData(0,0,sample.width,sample.height).data;
        }
        // Include the dark interiors (pupils, lashes and hooves) in the
        // comparison. A missing eye would leave the silhouette unchanged.
        function ink(data,i) {
          const light = (data[i]+data[i+1]+data[i+2])/3;
          return data[i+3]*Math.min(1,Math.max(0,(115-light)/80));
        }
        const moduleUrl = URL.createObjectURL(new Blob([bundle], {type:'application/javascript'}));
        const { DotLottie } = await import(moduleUrl);
        const bytes = Uint8Array.from(atob(wasm), c => c.charCodeAt(0));
        DotLottie.setWasmUrl(URL.createObjectURL(new Blob([bytes], {type:'application/wasm'})));
        const canvas = document.createElement('canvas');
        canvas.width = 800;
        canvas.height = 724;
        document.body.replaceChildren(canvas);
        const dot = new DotLottie({canvas, data: animation, autoplay: false, loop: false,
          renderConfig: {autoResize:false, freezeOnOffscreen:false, devicePixelRatio:1}});
        await new Promise((resolve, reject) => {
          const timer = setTimeout(() => reject(Error('dotLottie did not load')), 10000);
          dot.addEventListener('load', () => {clearTimeout(timer); resolve();});
          dot.addEventListener('loadError', e => reject(e.error));
        });
        const differences = [];
        for (let f = 0; f < animation.op; f++) {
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
          wasm: fs.readFileSync(path.join(dist,'dotlottie-player.wasm'),'base64'), animation:clip});
      const mismatches=result.filter(d=>d.alpha>.06 || d.ink>.12);
      if (mismatches.length) throw Error('Player mismatch: '+JSON.stringify(mismatches));
      console.log('Compared silhouette and dark ink in all',result.length,'frames',
        '(max differences '+(100*Math.max(...result.map(d=>d.alpha))).toFixed(2)+'%, '+
        (100*Math.max(...result.map(d=>d.ink))).toFixed(2)+'%).');
    }
    execFileSync('python3', [path.join(__dirname, 'export_lesson.py'), scratch], {stdio:'inherit'});
  } finally {
    await browser.close();
    fs.rmSync(scratch, {recursive: true, force: true});
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
