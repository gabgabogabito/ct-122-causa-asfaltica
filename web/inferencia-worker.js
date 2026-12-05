/* La inferencia y el XYZ se procesan en este worker. Los archivos se quedan en el navegador. */
const SIDE = 572, SCALE = .8, THRESHOLD = .125;
const ORT = 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/';
const PYODIDE = 'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
const MEAN = [.485, .456, .406], STD = [.229, .224, .225];
let sessionPromise, pythonPromise;

function status(text) { self.postMessage({status:text}); }
async function readText(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error('No se pudo cargar ' + path + '.');
  return response.text();
}
async function setupSession() {
  if (!self.ort) importScripts(ORT + 'ort.wasm.min.js');
  ort.env.wasm.wasmPaths = ORT;
  ort.env.wasm.numThreads = 1;
  return ort.InferenceSession.create('potholebaf.onnx', {executionProviders:['wasm']});
}
async function setupPython() {
  if (!self.loadPyodide) importScripts(PYODIDE + 'pyodide.js');
  const py = await loadPyodide({indexURL:PYODIDE});
  const files = ['geometria_fan.py', 'motor_geometria.py', 'medicion.py'];
  await Promise.all([
    py.loadPackage(['numpy','scipy']),
    ...files.map(async name=>py.FS.writeFile('/'+name, await readText(name)))
  ]);
  py.runPython('import sys\nsys.path.insert(0, "/")\nfrom medicion import process');
  return py;
}

function prepare(rgb, w, h) {
  const f = SIDE*SCALE/Math.max(w,h), sw = Math.max(1,Math.round(w*f)), sh = Math.max(1,Math.round(h*f));
  const left = Math.floor((SIDE-sw)/2), top = Math.floor((SIDE-sh)/2), plane = SIDE*SIDE;
  const data = new Float32Array(plane*3);
  for (let c=0;c<3;c++) data.fill(-MEAN[c]/STD[c],c*plane,(c+1)*plane);
  // Promedia áreas de píxel del RGB al reducir la imagen, como INTER_AREA.
  const dx=w/sw, dy=h/sh;
  for (let y=0;y<sh;y++) for (let x=0;x<sw;x++) {
    const x0=x*dx, x1=(x+1)*dx, y0=y*dy, y1=(y+1)*dy;
    let red=0,green=0,blue=0;
    for (let j=Math.floor(y0);j<Math.min(h,Math.ceil(y1));j++) {
      const wy=Math.min(y1,j+1)-Math.max(y0,j);
      for (let i=Math.floor(x0);i<Math.min(w,Math.ceil(x1));i++) {
        const k=(j*w+i)*4, a=wy*(Math.min(x1,i+1)-Math.max(x0,i));
        red+=a*rgb[k]; green+=a*rgb[k+1]; blue+=a*rgb[k+2];
      }
    }
    const k=(top+y)*SIDE+left+x, norm=dx*dy;
    const channels=[red,green,blue];
    for(let c=0;c<3;c++) data[c*plane+k]=(Math.round(channels[c]/norm)/255-MEAN[c])/STD[c];
  }
  return {data,sw,sh,left,top};
}
function restore(logits, prep, w, h) {
  const {sw,sh,left,top}=prep;
  const probability=Float32Array.from(logits,x=>1/(1+Math.exp(-x)));
  const mask=new Uint8Array(w*h);
  const axis=(p,original,scaled)=>{
    const q=Math.max(0,Math.min(scaled-1,(p+.5)*scaled/original-.5));
    const i=Math.floor(q);
    return [i,Math.min(i+1,scaled-1),q-i];
  };
  const XS=Array.from({length:w},(_,x)=>axis(x,w,sw));
  for (let y=0;y<h;y++) {
    const [y0,y1,b]=axis(y,h,sh);
    for (let x=0;x<w;x++) {
      const [x0,x1,a]=XS[x], u=(top+y0)*SIDE+left, v=(top+y1)*SIDE+left;
      const prob=(1-b)*((1-a)*probability[u+x0]+a*probability[u+x1])+b*((1-a)*probability[v+x0]+a*probability[v+x1]);
      mask[y*w+x]=Number(prob>THRESHOLD);
    }
  }
  return mask;
}
function trimError(error) {
  const text=String(error.message || error).trim();
  return text.split('\n').pop().replace(/^ValueError:\s*/,'');
}
self.onmessage = async ({data:{rgb, xyz}}) => {
  let bitmap, py;
  try {
    status('Preparando el RGB y la nube XYZ…');
    bitmap=await createImageBitmap(rgb);
    const {width:w,height:h}=bitmap;
    if (Math.min(w,h)<16 || w*h>4_000_000) throw new Error('Usa un RGB de hasta 4 megapíxeles y al menos 16 píxeles por lado.');
    const canvas=new OffscreenCanvas(w,h), ctx=canvas.getContext('2d');
    ctx.drawImage(bitmap,0,0);
    const pixels=ctx.getImageData(0,0,w,h).data;
    const prep=prepare(pixels,w,h);
    status('Cargando el modelo y preparando el análisis 3D. La primera carga puede tardar…');
    sessionPromise ||= setupSession().catch(error=>{sessionPromise=null;throw error;});
    pythonPromise ||= setupPython().catch(error=>{pythonPromise=null;throw error;});
    const [session, loadedPython, mat]=await Promise.all([sessionPromise,pythonPromise,xyz.arrayBuffer()]);
    py=loadedPython;
    status('Ejecutando PotholeBAF-Net…');
    const result=await session.run({rgb:new ort.Tensor('float32',prep.data,[1,3,SIDE,SIDE])});
    const mask=restore(result.logits.data,prep,w,h);
    status('Midiendo el relieve y aplicando ASTM…');
    py.FS.writeFile('/captura.mat',new Uint8Array(mat));
    py.FS.writeFile('/rgb.bin',pixels);
    py.FS.writeFile('/mask.bin',mask);
    const run=py.globals.get('process');
    let objects;
    try { objects=JSON.parse(run('/captura.mat',w,h,'/rgb.bin','/mask.bin')); }
    finally { run.destroy(); }
    const overlay=ctx.createImageData(w,h);
    overlay.data.fill(255);
    for(let k=0;k<mask.length;k++) overlay.data[4*k+3]=mask[k]*255;
    ctx.putImageData(overlay,0,0);
    const prediction=await canvas.convertToBlob({type:'image/png'});
    self.postMessage({result:{case:null, width:w,height:h, units:'mm', iou:null, threshold:THRESHOLD, scale:SCALE,
      scale_selection:'default',prediction_mask:prediction,manual_mask:null,objects}});
  } catch(error) {
    self.postMessage({error:trimError(error)});
  } finally {
    bitmap?.close();
    if(py) for(const f of ['/captura.mat','/rgb.bin','/mask.bin']) if(py.FS.analyzePath(f).exists) py.FS.unlink(f);
  }
};
