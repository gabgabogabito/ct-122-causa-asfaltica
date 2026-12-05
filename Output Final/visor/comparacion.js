'use strict';

(() => {
  if (!document.documentElement.hasAttribute('data-demo-web')) return;
  const landing = document.getElementById('charge');
  const stage = document.getElementById('field-scenes');
  const blackout = document.getElementById('field-blackout');
  const pause = document.getElementById('pause-scene');
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const ids = ['inspector-leg-back', 'inspector-leg-front', 'inspector-boots', 'inspector-arm-back',
    'inspector-vest', 'inspector-reflective', 'inspector-arm', 'inspector-head', 'shadow', 'sweat', 'sweat-late',
    'inspector', 'carried-rules', 'sun', 'sun-rays',
    'companion-walking', 'companion-crouch', 'leg-back', 'leg-front',
    'arm-walking', 'tool-bag', 'straightedge', 'depth-rule', 'reading', 'radio', 'confirm', 'notebook',
    'pencil', 'drone', 'cloud', 'processor', 'progress', 'manual-status', 'drone-status'];
  const field = Object.fromEntries(ids.map(id => [id, document.getElementById('field-' + id)]));
  const manualSteps = [
    [0, 'Camina hasta el bache'], [4, 'Se detiene y observa el bache'], [4.5, 'Flexiona las rodillas y se agacha'],
    [6.4, 'Saca las reglas del bolso'], [7.2, 'Coloca la regla horizontal'], [8.3, 'Baja la regla vertical'],
    [9.5, 'Lee la profundidad'], [11, 'Llama a su compañero'], [12.4, 'El compañero se acerca'],
    [14.45, 'Comparan y confirman la lectura'], [16.1, 'Abre el cuaderno y anota la medida'],
    [18.25, 'Guarda el cuaderno y se pone de pie'], [19.65, 'Recoge las dos reglas'],
    [20.9, 'Se retira caminando con las reglas'], [25.1, 'Se retira hacia el siguiente bache'],
  ];
  const duration = manualSteps.at(-1)[0];
  const fadeStart = duration + .45;
  const resetAt = fadeStart + 1.42;
  const cycle = resetAt + .38;
  let frame = 0;
  let elapsed = 0;
  let lastTime;
  let lastPose;
  let phase = -1;
  let paused = false;
  let onScreen = !('IntersectionObserver' in window);

  function progress(time, start, end) {
    return Math.min(1, Math.max(0, (time - start) / (end - start)));
  }

  function show(key, opacity) { field[key].setAttribute('opacity', opacity.toFixed(3)); }
  function move(key, x, y = 0) { field[key].setAttribute('transform', `translate(${x.toFixed(2)} ${y.toFixed(2)})`); }
  function label(key, text) { if (field[key].textContent !== text) field[key].textContent = text; }

  function smooth(unit) { return unit * unit * (3 - 2 * unit); }

  // A foot moves only during its swing. Its contact point stays fixed between steps.
  function footAt(t, origin, steps) {
    let x = origin, y = 77;
    for (const [start, end, next] of steps) {
      const u = progress(t, start, end);
      x += (next - x) * smooth(u);
      y -= 9 * Math.sin(Math.PI * u) ** 2;
    }
    return {x, y};
  }

  function kneeAt(hip, foot) {
    const dx = foot.x - hip.x, dy = foot.y - hip.y;
    const length = Math.hypot(dx, dy);
    const bend = Math.sqrt(Math.max(0, 22 ** 2 - (length / 2) ** 2));
    return {x: hip.x + dx / 2 + dy / length * bend, y: hip.y + dy / 2 - dx / length * bend};
  }

  function pair({x, y}) { return `${x.toFixed(2)} ${y.toFixed(2)}`; }

  function drawInspector(t) {
    const leaving = t >= 20.9;
    const backTime = 4 * progress(t, 20.9, 25.1);
    const walk = leaving ? backTime / 4 : progress(t, 0, 4);
    const down = smooth(progress(t, 4.5, 6.3)) * (1 - smooth(progress(t, 18.25, 19.6)));
    const sway = Math.sin(Math.PI * walk) ** .65;
    const stride = Math.sin(walk * Math.PI * 4);
    const hip = {x: 35 + 90 * (walk - .07 * Math.sin(2 * Math.PI * walk)) + down * 2,
      y: 47 + down * 15 - Math.abs(stride) * sway * 3};
    const shoulder = {x: hip.x + 3 + 19 * down, y: hip.y - 22 + down * 6};
    const head = {x: shoulder.x + 3 + 6 * down, y: shoulder.y - 10 + 3 * down};
    const stepTime = leaving ? backTime : t;
    const back = footAt(stepTime, leaving ? 21 : 28, [[.05, 1.02, 61], [2.04, 3.02, 111]]);
    const front = footAt(stepTime, leaving ? 49 : 42, [[1.04, 2.01, 87], [3.04, 3.99, 139]]);
    const belt = acrossTorso(hip, shoulder, .1, 8);
    const top = acrossTorso(hip, shoulder, .94, 7);
    field['inspector-leg-back'].setAttribute('d', `M${pair(hip)} L${pair(kneeAt(hip, back))} ${pair(back)}`);
    field['inspector-leg-front'].setAttribute('d', `M${pair(hip)} L${pair(kneeAt(hip, front))} ${pair(front)}`);
    field['inspector-boots'].setAttribute('d', `M${pair(back)}h8 M${pair(front)}h8`);
    field['inspector-vest'].setAttribute('d', `M${[top[0], top[1], belt[1], belt[0]].map(pair).join(' L')}Z`);
    field['inspector-reflective'].setAttribute('d', [.43, .68].map(u => `M${acrossTorso(hip, shoulder, u, 7).map(pair).join(' L')}`).join(' '));
    const reach = smooth(progress(t, 6.35, 7.12)) * (1 - smooth(progress(t, 10.8, 11.1)));
    const radio = smooth(progress(t, 11, 11.3)) * (1 - smooth(progress(t, 12.42, 12.75)));
    const grip = progress(t, 19.85, 20.75);
    const hand = {x: shoulder.x + 9 + stride * sway * 13 + down * 12 + reach * 6 + radio * 12,
      y: shoulder.y + 18 + down * 3 - radio * 26};
    hand.x += grip * 3;
    hand.y -= grip * 3;
    field['inspector-arm-back'].setAttribute('d', `M${pair(shoulder)}l${(4 - stride * sway * 9 + down * 6).toFixed(2)} 11l5 4`);
    field['inspector-arm'].setAttribute('d', `M${pair(shoulder)}l${(4 + stride * sway * 11 + down * 5).toFixed(2)} 11 L${pair(hand)}`);
    field['inspector-head'].setAttribute('transform', `translate(${pair(head)}) rotate(${(6 + down * 24 + stride * sway * 2).toFixed(2)})`);
    field.shadow.setAttribute('cx', (hip.x + 7).toFixed(2));
    const droplet = progress(t, 8.72, 10.32);
    const lateDrop = progress(t, 17.5, 20.8);
    show('sweat', Math.max(progress(t, 8.72, 9.05) * (1 - progress(t, 9.87, 10.32)), progress(t, 18.3, 18.6) * (1 - progress(t, 20.6, 21.45))));
    move('sweat', droplet * 2, droplet * 8);
    show('sweat-late', progress(t, 17.5, 17.95) * (1 - progress(t, 20.1, 20.8)));
    move('sweat-late', lateDrop * 3, lateDrop * 10);
    show('carried-rules', grip);
    move('carried-rules', hand.x, hand.y);
    const turn = smooth(progress(t, 20.62, 20.9));
    const facing = 1 - 2 * turn;
    field.inspector.setAttribute('transform', leaving ? 'translate(160 0) scale(-1 1)' : `translate(125 0) scale(${facing.toFixed(3)} 1) translate(-125 0)`);
    show('inspector', 1 - progress(t, 24.85, 25.1));
  }

  function acrossTorso(hip, shoulder, at, halfWidth) {
    const dx = shoulder.x - hip.x, dy = shoulder.y - hip.y;
    const length = Math.hypot(dx, dy);
    const x = hip.x + dx * at, y = hip.y + dy * at;
    return [-1, 1].map(sign => ({x: x - sign * dy / length * halfWidth, y: y + sign * dx / length * halfWidth}));
  }

  function draw(t) {
    const previewPhase = manualSteps.findLastIndex(([start]) => t >= start);
    if (previewPhase !== phase) {
      phase = previewPhase;
      label('manual-status', manualSteps[phase][1]);
    }

    drawInspector(t);
    const sunPulse = Math.sin(t * 2.4);
    show('sun', .9 + sunPulse * .1);
    show('sun-rays', .76 + sunPulse * .24);
    const friend = progress(t, 12.4, 14.45);
    const friendKneel = smooth(progress(t, 14.3, 14.75));
    const gait = Math.sin(t * 10) * 19 * Math.sin(Math.PI * friend);
    field['leg-back'].setAttribute('transform', `rotate(${-gait} 0 52)`);
    field['leg-front'].setAttribute('transform', `rotate(${gait} 2 52)`);
    field['arm-walking'].setAttribute('transform', `rotate(${-gait * .72} 4 31)`);
    show('companion-walking', t >= 12.4 ? 1 - friendKneel : 0);
    move('companion-walking', 437 - friend * 112, -Math.abs(gait) * .15);
    show('companion-crouch', friendKneel);

    const rule = smooth(progress(t, 7.2, 8.1));
    const depth = smooth(progress(t, 8.3, 9.25));
    show('tool-bag', progress(t, 6.4, 6.85));
    const pickup = smooth(progress(t, 19.7, 20.56));
    show('straightedge', rule * (1 - pickup));
    move('straightedge', (1 - rule) * -66 - pickup * 34, (1 - rule) * -18 - pickup * 28);
    show('depth-rule', depth * (1 - pickup));
    move('depth-rule', (1 - depth) * -62 - pickup * 56, (1 - depth) * -32 - pickup * 20);
    show('reading', t >= 9.5 && t < 11 ? .74 + Math.sin(t * 12) * .25 : 1);
    show('radio', progress(t, 11, 11.3) * (1 - progress(t, 12.4, 12.65)));
    show('confirm', progress(t, 14.8, 15.2));
    show('notebook', progress(t, 16.1, 16.45) * (1 - progress(t, 18.25, 18.55)));
    move('pencil', Math.sin(t * 17) * 5, Math.sin(t * 8) * 2);

    const flight = progress(t, 0, 3.2);
    const processing = progress(t, 3.2, 10.4);
    move('drone', -293 + flight * 467);
    show('drone', 1 - progress(t, 3, 3.2));
    show('processor', progress(t, 3.2, 3.65));
    field.progress.setAttribute('stroke-dashoffset', (1 - processing).toFixed(3));
    show('cloud', progress(t, 4.4, 10.4));
    label('drone-status', flight < 1 ? 'El dron captura en movimiento' : processing < 1 ? 'Vuelo terminado · Procesando fotogramas' : 'Nube de puntos reconstruida');
  }

  function render() {
    const pose = elapsed >= resetAt ? 0 : Math.min(elapsed, duration);
    if (lastPose !== pose) {
      lastPose = pose;
      draw(pose);
    }
    let shade = 0;
    if (reducedMotion.matches) shade = elapsed >= fadeStart && elapsed < resetAt ? 1 : 0;
    else if (elapsed >= fadeStart) shade = smooth(progress(elapsed, fadeStart, fadeStart + .38)) * (1 - smooth(progress(elapsed, resetAt, cycle)));
    blackout.style.opacity = shade.toFixed(3);
  }

  function tick(now) {
    elapsed = (elapsed + (lastTime == null ? 0 : (now - lastTime) / 1000)) % cycle;
    lastTime = now;
    render();
    frame = requestAnimationFrame(tick);
  }

  function syncPlayback() {
    if (!paused && onScreen && !landing.hidden && !document.hidden) {
      if (!frame) frame = requestAnimationFrame(tick);
      return;
    }
    cancelAnimationFrame(frame);
    frame = 0;
    lastTime = null;
  }

  pause.hidden = false;
  pause.addEventListener('click', () => {
    paused = !paused;
    pause.textContent = paused ? 'Reanudar animación' : 'Pausar animación';
    syncPlayback();
  });
  landing.addEventListener('leave-landing', () => {
    syncPlayback();
    elapsed = 0;
    render();
  });
  landing.addEventListener('return-to-landing', syncPlayback);
  document.addEventListener('visibilitychange', syncPlayback);
  if ('IntersectionObserver' in window) new IntersectionObserver(([entry]) => {
    onScreen = entry.isIntersecting;
    syncPlayback();
  }).observe(stage);
  render();
  syncPlayback();
})();
