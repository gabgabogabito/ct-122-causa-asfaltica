/* Nube métrica en coordenadas locales de la calzada. +Z apunta hacia arriba. */
(() => {
  'use strict';

  const instalaciones = new WeakMap();
  const recortar = (valor, min, max) => Math.max(min, Math.min(max, valor));
  const numero = new Intl.NumberFormat('es-PE', { maximumFractionDigits: 1 });
  const css = `
    :host {display:block;min-width:0;height:100%;color-scheme:dark}
    * {box-sizing:border-box}
    .escena {position:relative;isolation:isolate;overflow:hidden;height:100%;min-height:345px;
      background:radial-gradient(ellipse at 50% 52%,#19242a 0%,#141d21 43%,#0c1216 100%);
      color:#edf4ef;font:12px/1.3 "Arial",sans-serif;user-select:none; --muted:#bac5c8; }
    canvas {display:block;position:absolute;inset:0;width:100%;height:100%;touch-action:none;cursor:grab;}
    canvas:active {cursor:grabbing}
    canvas:focus-visible {outline:2px solid #ffcc00;outline-offset:-3px}
    button {font:inherit;color:#bac5c8;background:transparent;border:0;cursor:pointer}
    button:hover {background:#334046;color:#fff}
    button:focus-visible {outline:2px solid #ffcc00;outline-offset:1px;position:relative;z-index:1}
    .modos,.botones {display:flex;align-items:center;position:absolute;background:#10181cee;
      border:1px solid #48555b;border-radius:7px;padding:3px;backdrop-filter:blur(8px)}
    .modos {top:12px;left:12px}
    .modos button {border-radius:4px;padding:6px 10px;font-weight:600;font-size:12px}
    button[aria-pressed=true] {background:#35494a;color:#8ff0db}
    .relieve-toggle {position:absolute;top:54px;left:12px;min-height:44px;padding:6px 10px;
      background:#10181cee;border:1px solid #48555b;border-radius:6px;text-align:left}
    .botones {right:12px;bottom:13px}
    .botones button {width:30px;height:28px;display:grid;place-items:center;border-radius:3px;font-size:20px}
    .botones button:last-child {border-left:1px solid #36434a;margin-left:3px;border-radius:0 3px 3px 0}
    .botones svg {width:15px;height:15px}
    .leyenda {position:absolute;right:14px;top:14px;text-align:right;pointer-events:none;
      color:#e1e8e5;font:10px/1.4 ui-monospace,Consolas,monospace;text-shadow:0 1px 2px #000}
    .barra {display:block;width:92px;height:5px;margin:3px 0 2px auto;border-radius:3px;background:linear-gradient(90deg,#697b83,#40cdb2 48%,#f6cb54)}
    .limites {display:flex;justify-content:space-between;gap:8px}
    .regla {position:absolute;bottom:14px;left:15px;pointer-events:none;font:10px/1.45 ui-monospace,Consolas,monospace;color:#cad7d6;text-shadow:0 1px 2px #000}
    .trazo {display:block;height:5px;border:1px solid #b8c9c7;border-top:0;}
    .ayuda {position:absolute;bottom:54px;right:12px;max-width:min(240px,90%);margin:0;
      background:#152026f5;border:1px solid #536467;border-radius:6px;padding:10px 12px;color:#e4eeea;line-height:1.5}
    .vacio {height:100%;min-height:190px;display:grid;place-items:center;padding:20px;
      background:#131b20;color:#b9c9cd;text-align:center;font:14px/1.5 Arial,sans-serif}
    [hidden]{display:none!important}
    @media(max-width:600px){.escena{min-height:290px}.modos{left:8px;top:9px}.relieve-toggle{left:8px}.leyenda{right:10px;top:10px}.botones{right:8px;bottom:10px}.regla{left:10px;bottom:11px}}
  `;

  function bytes(base64) {
    const cadena = atob(base64);
    const salida = new Uint8Array(cadena.length);
    for (let i = 0; i < salida.length; i++) salida[i] = cadena.charCodeAt(i);
    return salida;
  }

  function leer(nube) {
    if (!nube || !Number.isInteger(nube.count) || nube.count <= 0) return null;
    const n = nube.count;
    const datos = bytes(nube.positions), rgb = bytes(nube.colors), marcas = bytes(nube.flags);
    if (datos.length !== n * 12 || rgb.length !== n * 3 || marcas.length !== n) return null;
    const xyz = new Float32Array(n * 3), vista = new DataView(datos.buffer);
    for (let i = 0; i < xyz.length; i++) {
      xyz[i] = vista.getFloat32(i * 4,true);
      if (!Number.isFinite(xyz[i])) return null;
    }
    return { n, xyz, rgb, marcas };
  }

  const cuant = (valores, p) => valores[Math.floor((valores.length - 1) * p)];
  function medir({n, xyz, marcas}, context) {
    const ejes = [[], [], []], centro = [[], [], []], profundidades = [];
    const tienePred = marcas.some(v => (v & 1) !== 0);
    for (let i = 0; i < n; i++) {
      const seleccion = tienePred ? (marcas[i] & 1) : (marcas[i] & 2);
      for (let k = 0; k < 3; k++) {
        const v = xyz[3*i+k];
        ejes[k].push(v);
        if (seleccion) centro[k].push(v);
      }
      if (seleccion) profundidades.push(Math.max(0, -xyz[i*3+2]));
    }
    ejes.forEach(a => a.sort((x,y) => x-y));
    centro.forEach(a => a.sort((x,y) => x-y));
    const c = !context && centro[0].length ? centro : ejes;
    const limites = ejes.map(a => [cuant(a,0.01),cuant(a,0.99)]);
    const ancho = Math.max(1, ...limites.map(r => r[1]-r[0]));
    const d = profundidades.length ? (profundidades.sort((x,y)=>x-y),cuant(profundidades,0.98)) : -cuant(ejes[2],0.02);
    return {
      centro:[cuant(c[0],0.5),cuant(c[1],0.5),cuant(c[2],0.5)],
      limites, ancho, dMax:Math.max(1,Math.ceil(d))
    };
  }

  // Colores RGB y paleta de profundidad, calculados una sola vez en ambas rutas de dibujo.
  function colores(nube, dMax) {
    const resultado = new Uint8Array(nube.n*3);
    const tonos = [[105,123,131],[64,205,178],[246,203,84]];
    for (let i=0; i<nube.n; i++) {
      const p = recortar(-nube.xyz[i*3+2]/dMax,0,1)*2;
      const a = Math.min(1,Math.floor(p)), mezcla=p-a;
      for(let k=0;k<3;k++) resultado[3*i+k]=tonos[a][k]*(1-mezcla)+tonos[a+1][k]*mezcla;
    }
    return resultado;
  }

  function pasoBonito(mm) {
    const base=10**Math.floor(Math.log10(mm));
    return ([1,2,5,10].find(n=>n*base>=mm)||10)*base;
  }

  function prepararGL(gl,nube,relieve) {
    const recursos=[], shaders=[];
    const vert = `
      attribute vec3 aP, aC;
      uniform vec3 uCentro;
      uniform vec4 uAng;  // cos y sin de azimut e inclinación
      uniform vec3 uEsc;  // mm a espacio clip
      uniform vec2 uPan;
      uniform float uTam;
      uniform float uZScale;
      varying vec3 vC;
      void main() {
        vec3 p=aP-uCentro;
        p.z*=uZScale;
        float h=dot(p.xy,uAng.xy), l=dot(p.xy,vec2(-uAng.y,uAng.x));
        vec3 v=vec3(h,l*uAng.w+p.z*uAng.z,-l*uAng.z+p.z*uAng.w);
        gl_Position=vec4(v*uEsc+vec3(uPan,0.),1.);
        gl_PointSize=uTam; vC=aC;
      }`;
    const frag = `
      precision mediump float;
      uniform float uPuntos;
      varying vec3 vC;
      void main(){
        if(uPuntos>0.5 && dot(gl_PointCoord-.5,gl_PointCoord-.5)>.25)discard;
        gl_FragColor=vec4(vC,1.);
      }`;
    const programa=gl.createProgram();
    function compilar(tipo,codigo) {
      const s=gl.createShader(tipo);
      shaders.push(s);gl.shaderSource(s,codigo);gl.compileShader(s);
      if (!gl.getShaderParameter(s,gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
      gl.attachShader(programa,s);
    }
    function buffer(datos) {
      const b=gl.createBuffer(); recursos.push(b);
      gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,datos,gl.STATIC_DRAW);
      return b;
    }
    function liberar() {
      recursos.forEach(b=>gl.deleteBuffer(b));
      shaders.forEach(s=>gl.deleteShader(s));gl.deleteProgram(programa);
    }
    try {
      compilar(gl.VERTEX_SHADER,vert);compilar(gl.FRAGMENT_SHADER,frag);gl.linkProgram(programa);
      if(!gl.getProgramParameter(programa,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(programa));
      const pos=buffer(nube.xyz), rgb=buffer(nube.rgb), paleta=buffer(relieve), rejilla=buffer(new Float32Array());
      const ap=gl.getAttribLocation(programa,'aP'), ac=gl.getAttribLocation(programa,'aC');
      const loc=Object.fromEntries(['uCentro','uAng','uEsc','uPan','uTam','uPuntos','uZScale'].map(k=>[k,gl.getUniformLocation(programa,k)]));
      return {
        dibujar(s,g) {
          gl.viewport(0,0,s.w*s.dpr,s.h*s.dpr);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
          gl.useProgram(programa);gl.uniform3fv(loc.uCentro,s.centro);
          gl.uniform4f(loc.uAng,s.ca,s.sa,s.cp,s.sp);
          gl.uniform3f(loc.uEsc,2*s.esc/s.w,2*s.esc/s.h,-1/(s.ancho*12));
          gl.uniform2f(loc.uPan,2*s.panX/s.w,-2*s.panY/s.h);
          gl.uniform1f(loc.uZScale,s.zScale);
          gl.uniform1f(loc.uTam,s.tam*s.dpr);
          gl.disable(gl.DEPTH_TEST);gl.enableVertexAttribArray(ap);gl.disableVertexAttribArray(ac);
          gl.vertexAttrib3f(ac,0.15,0.20,0.22);gl.uniform1f(loc.uPuntos,0);
          gl.bindBuffer(gl.ARRAY_BUFFER,rejilla);gl.bufferData(gl.ARRAY_BUFFER,g,gl.DYNAMIC_DRAW);
          gl.vertexAttribPointer(ap,3,gl.FLOAT,false,0,0);gl.drawArrays(gl.LINES,0,g.length/3);
          gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.uniform1f(loc.uPuntos,1);
          gl.bindBuffer(gl.ARRAY_BUFFER,pos);gl.vertexAttribPointer(ap,3,gl.FLOAT,false,0,0);
          gl.enableVertexAttribArray(ac);gl.bindBuffer(gl.ARRAY_BUFFER,s.modo==='RGB'?rgb:paleta);
          gl.vertexAttribPointer(ac,3,gl.UNSIGNED_BYTE,true,0,0);gl.drawArrays(gl.POINTS,0,nube.n);
        }, liberar
      };
    } catch(error) {liberar();throw error;}
  }

  // El renderizador Canvas proyecta los mismos puntos con la misma cámara y conserva su orden en profundidad.
  function preparar2D(canvas,nube,relieve) {
    const ctx=canvas.getContext('2d');
    if(!ctx) throw new Error('Canvas no disponible');
    const orden=Array.from({length:nube.n},(_,i)=>i), x=new Float32Array(nube.n), y=new Float32Array(nube.n), fondo=new Float32Array(nube.n);
    function paleta(arr) {
      return Array.from({length:nube.n},(_,i)=>'rgb('+arr[i*3]+','+arr[i*3+1]+','+arr[i*3+2]+')');
    }
    const tonos={RGB:paleta(nube.rgb),Profundidad:paleta(relieve)};
    return {
      dibujar(s,g) {
        const ox=s.w/2+s.panX, oy=s.h/2+s.panY, c=s.centro;
        function proyectar(a,i,out) {
          const xx=a[i]-c[0], yy=a[i+1]-c[1], zz=(a[i+2]-c[2])*s.zScale, l=-s.sa*xx+s.ca*yy;
          out[0]=ox+s.esc*(s.ca*xx+s.sa*yy);out[1]=oy-s.esc*(s.sp*l+s.cp*zz);out[2]=-l*s.cp+zz*s.sp;
        }
        ctx.setTransform(s.dpr,0,0,s.dpr,0,0);ctx.clearRect(0,0,s.w,s.h);
        const p=[0,0,0];ctx.strokeStyle='#27343a';ctx.lineWidth=0.8;ctx.beginPath();
        for(let i=0;i<g.length;i+=6){proyectar(g,i,p);ctx.moveTo(p[0],p[1]);proyectar(g,i+3,p);ctx.lineTo(p[0],p[1]);}
        ctx.stroke();
        for(let i=0;i<nube.n;i++){proyectar(nube.xyz,i*3,p);x[i]=p[0];y[i]=p[1];fondo[i]=p[2];}
        orden.sort((a,b)=>fondo[a]-fondo[b]);
        const t=s.tam, mitad=t/2, tabla=tonos[s.modo];
        for(const i of orden) {
          if(x[i]<-t||x[i]>s.w+t||y[i]<-t||y[i]>s.h+t) continue;
          ctx.fillStyle=tabla[i];ctx.fillRect(x[i]-mitad,y[i]-mitad,t,t);
        }
      },liberar() {}
    };
  }

  function montar(host,carga,{context=false}={}) {
    if (!(host instanceof HTMLElement)) throw new TypeError('Falta el contenedor de la nube.');
    instalaciones.get(host)?.destruir();
    const soporte=document.createElement('div');
    soporte.style.cssText='display:block;height:100%;min-width:0';
    host.appendChild(soporte);
    const root=soporte.attachShadow({mode:'open'});
    const estilo=document.createElement('style');estilo.textContent=css;root.append(estilo);
    let vivo=true, frame=0, observador=null, render=null;
    const abort=new AbortController(), eventos={signal:abort.signal};
    function destruir() {
      if(!vivo) return;
      vivo=false;abort.abort();observador?.disconnect();
      cancelAnimationFrame(frame);render?.liberar();soporte.remove();
      if(instalaciones.get(host)===api) instalaciones.delete(host);
    }
    const api={destruir};instalaciones.set(host,api);
    function vacio(texto) {
      const el=document.createElement('div');el.className='vacio';el.textContent=texto;el.setAttribute('role','status');root.append(el);
    }
    let nube;
    try {nube=leer(carga);} catch {nube=null;}
    if(!nube){vacio('La geometría disponible es insuficiente para mostrar este bache en 3D.');return api;}
    const bounds=medir(nube,context), relieve=colores(nube,bounds.dMax);
    // El realce se atenúa cuando la profundidad ya es grande en relación con el ancho.
    const realce=context ? 1 : Math.floor(10*recortar(.12*bounds.ancho/bounds.dMax,1,1.6))/10;
    let zScale=realce;
    const escena=document.createElement('div');escena.className='escena';
    escena.innerHTML=`
      <canvas tabindex="0" aria-label="Nube de puntos 3D del bache. Arrastra para girar. Usa las flechas para girar, los signos más y menos para acercar y alejar, y la tecla Inicio para restablecer."></canvas>
      <div class="modos" role="group" aria-label="Color de la nube">
        <button type="button" data-modo="Profundidad" aria-pressed="true">Profundidad</button>
        <button type="button" data-modo="RGB" aria-pressed="false">RGB</button>
      </div>
      <button type="button" class="relieve-toggle" aria-label="Realzar eje Z" aria-pressed="true" ${realce === 1 ? 'hidden' : ''}></button>
      <div class="leyenda"><span class="barra"></span><div class="limites"><span>0</span><span class="limite"></span></div></div>
      <div class="regla"><span class="largo"></span><span class="trazo"></span></div>
      <div class="botones" role="group" aria-label="Controles de la vista 3D">
        <button type="button" data-accion="menos" aria-label="Alejar" title="Alejar">−</button>
        <button type="button" data-accion="mas" aria-label="Acercar" title="Acercar">+</button>
        <button type="button" data-accion="ayuda" aria-label="Ayuda de navegación" aria-expanded="false" title="Ayuda de navegación"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.65" aria-hidden="true"><circle cx="10" cy="10" r="7.6"/><path d="M7.9 7.8c.2-2.6 4.6-2.6 4.6 0 0 1.9-2.7 2-2.7 4.1m0 1.3v1.2"/></svg></button>
        <button type="button" data-accion="restablecer" aria-label="Restablecer vista" title="Restablecer vista"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.7" aria-hidden="true"><path d="M3.6 7.7A6.7 6.7 0 1 1 4 14m-.6-10.4v4.6H8"/></svg></button>
      </div>
      <p class="ayuda" hidden>Arrastra para girar 360° en horizontal y vertical. Desplaza con Mayús y arrastre, o con dos dedos. Usa la rueda o pellizca para acercar. Doble clic para restablecer.</p>`;
    root.append(escena);
    let canvas=escena.querySelector('canvas');
    const reiniciarCanvas=()=>{
      const nuevo=canvas.cloneNode(false);canvas.replaceWith(nuevo);canvas=nuevo;
    };
    try {
      let gl=null;
      try {gl=canvas.getContext('webgl',{alpha:true,antialias:true,premultipliedAlpha:false,preserveDrawingBuffer:false,failIfMajorPerformanceCaveat:true});} catch {/* Se utiliza Canvas 2D. */}
      if(gl) {
        try {render=prepararGL(gl,nube,relieve);} catch {reiniciarCanvas();render=preparar2D(canvas,nube,relieve);}
      } else {render=preparar2D(canvas,nube,relieve);}
    } catch {
      escena.remove();vacio('El navegador no pudo dibujar la nube de puntos.');return api;
    }
    const azimutBase=-0.40, elevacionBase=0.70;
    let azimut=azimutBase, elevacion=elevacionBase, zoom=1, panX=0, panY=0, modo=context?'RGB':'Profundidad';
    const giroCompleto = 2 * Math.PI;
    const c=bounds.centro;
    const radiosEje=bounds.limites.map((limite,i)=>Math.max(...limite.map(v=>Math.abs(v-c[i]))));
    const radioHorizontal=Math.max(1,Math.hypot(radiosEje[0],radiosEje[1]));
    const $=selector=>escena.querySelector(selector);
    $('.limite').textContent='≥ '+numero.format(bounds.dMax)+' mm';
    const modos=escena.querySelectorAll('[data-modo]');
    for (const option of modos) option.setAttribute('aria-pressed',String(option.dataset.modo===modo));
    $('.leyenda').hidden=modo!=='Profundidad';
    const reliefButton=$('.relieve-toggle');
    const setReliefLabel=()=>{
      reliefButton.textContent='Relieve ×'+numero.format(zScale);
      reliefButton.setAttribute('aria-pressed',String(zScale>1));
    };
    setReliefLabel();
    reliefButton.addEventListener('click',()=>{zScale=zScale>1?1:realce;setReliefLabel();actualizar();},eventos);
    function dibujar() {
      frame=0;
      if(!vivo)return;
      const w=escena.clientWidth,h=escena.clientHeight;if(!w||!h) return;
      const dpr=Math.min(window.devicePixelRatio||1,2);
      const ww=Math.round(w*dpr),hh=Math.round(h*dpr);
      if(canvas.width!==ww||canvas.height!==hh){canvas.width=ww;canvas.height=hh;}
      // Un encuadre fijo conserva la escala métrica al pasar por debajo de la nube.
      const radioVertical=Math.max(1,Math.hypot(radioHorizontal,radiosEje[2]*realce));
      const esc=Math.min(w*.47/radioHorizontal,h*.44/radioVertical)*zoom;
      const regla=pasoBonito(Math.min(52,w*.085)/esc);
      $('.largo').textContent=numero.format(regla)+' mm';$('.trazo').style.width=Math.round(regla*esc)+'px';
      const paso=pasoBonito(45/esc), radios=Math.min(36,Math.max(4,Math.ceil(bounds.ancho*.68/paso)));
      const cx=paso*Math.round(c[0]/paso),cy=paso*Math.round(c[1]/paso), r=radios*paso, geom=[];
      for(let i=-radios;i<=radios;i++) {
        const v=i*paso;
        geom.push(cx-r,cy+v,0,cx+r,cy+v,0,cx+v,cy-r,0,cx+v,cy+r,0);
      }
      const tam=recortar(Math.min(w,h)*0.9/Math.sqrt(nube.n)*zoom,1.6,11);
      render.dibujar({w,h,dpr,centro:c,ancho:bounds.ancho,ca:Math.cos(azimut),sa:Math.sin(azimut),
        cp:Math.cos(elevacion),sp:Math.sin(elevacion),esc,panX,panY,tam,modo,zScale},new Float32Array(geom));
    }

    function actualizar(){if(!frame && vivo) frame=requestAnimationFrame(dibujar);}
    function escalar(f){zoom=recortar(zoom*f,.25,14);actualizar();}
    function girar(dx,dy){
      azimut=(azimut-dx*.009)%giroCompleto;
      elevacion=(elevacion+dy*.007)%giroCompleto;
      actualizar();
    }
    function restablecer(){azimut=azimutBase;elevacion=elevacionBase;zoom=1;panX=0;panY=0;actualizar();}
    for(const b of modos) b.addEventListener('click',()=>{
      modo=b.dataset.modo;for(const m of modos)m.setAttribute('aria-pressed',String(m===b));
      $('.leyenda').hidden=modo!=='Profundidad';actualizar();
    },eventos);
    $('.botones').addEventListener('click',e=>{
      const b=e.target.closest('button');if(!b)return;
      switch(b.dataset.accion){
        case 'menos':escalar(1/1.24);break;
        case 'mas':escalar(1.24);break;
        case 'restablecer':restablecer();break;
        case 'ayuda':$('.ayuda').hidden=!$('.ayuda').hidden;b.setAttribute('aria-expanded',String(!$('.ayuda').hidden));break;
      }
    },eventos);
    const dedos=new Map();
    const distancia=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
    function interaccion() {
      canvas.addEventListener('contextmenu',e=>e.preventDefault(),eventos);
      canvas.addEventListener('pointerdown',e=>{
        if(e.button!==0 && e.button!==1 && e.button!==2)return;
        canvas.focus({preventScroll:true});canvas.setPointerCapture(e.pointerId);
        dedos.set(e.pointerId,{x:e.clientX,y:e.clientY,pan:e.shiftKey||e.button!==0});
      },eventos);
      canvas.addEventListener('pointermove',e=>{
        const anterior=dedos.get(e.pointerId);if(!anterior)return;
        const nuevo={x:e.clientX,y:e.clientY,pan:anterior.pan};
        const dx=nuevo.x-anterior.x,dy=nuevo.y-anterior.y;
        if(dedos.size===2){
          const otro=[...dedos].find(([id])=>id!==e.pointerId)[1];
          const a=distancia(anterior,otro),b=distancia(nuevo,otro);
          if(a>4 && b>4)escalar(b/a);
          panX+=dx/2;panY+=dy/2;actualizar();
        } else if(dedos.size===1) {
          if(anterior.pan||e.shiftKey){panX+=dx;panY+=dy;actualizar();}else girar(dx,dy);
        }
        dedos.set(e.pointerId,nuevo);
      },eventos);
      for(const tipo of ['pointerup','pointercancel','lostpointercapture']){
        canvas.addEventListener(tipo,e=>dedos.delete(e.pointerId),eventos);
      }
      canvas.addEventListener('wheel',e=>{
        e.preventDefault();
        const mult=e.deltaMode===1?16:e.deltaMode===2?escena.clientHeight:1;
        escalar(Math.exp(recortar(-e.deltaY*mult*.0014,-.6,.6)));
      },{...eventos,passive:false});
      canvas.addEventListener('dblclick',restablecer,eventos);
      canvas.addEventListener('keydown',e=>{
        const flechas={ArrowLeft:[-12,0],ArrowRight:[12,0],ArrowUp:[0,12],ArrowDown:[0,-12]};
        if(flechas[e.key]){
          const [dx,dy]=flechas[e.key];
          if(e.shiftKey){panX+=dx;panY-=dy;actualizar();}else girar(dx,dy);
        }else if(e.key==='+'||e.key==='=')escalar(1.24);
        else if(e.key==='-')escalar(1/1.24);else if(e.key==='Home')restablecer();else return;
        e.preventDefault();
      },eventos);
    }
    interaccion();
    canvas.addEventListener('webglcontextlost',e=>{
      e.preventDefault();
      if(!vivo)return;
      dedos.clear();reiniciarCanvas();
      try {render=preparar2D(canvas,nube,relieve);interaccion();actualizar();}
      catch {escena.remove();vacio('El navegador perdió el contexto gráfico 3D.');}
    },eventos);
    if(window.ResizeObserver){observador=new ResizeObserver(actualizar);observador.observe(escena);}
    else window.addEventListener('resize',actualizar,eventos);
    actualizar();return api;
  }
  window.NubeBache=Object.freeze({montar});
})();
