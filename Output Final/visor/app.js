'use strict';

(() => {
  const byId = id => document.getElementById(id);
  const charge = byId('charge');
  const casePage = byId('casos');
  const report = byId('report');
  const form = byId('upload-form');
  const loading = byId('loading');
  const errorBox = byId('upload-error');
  const coverCase = byId('preview-id').textContent;
  const fileMode = location.protocol === 'file:';
  const webDemo = document.documentElement.hasAttribute('data-demo-web');
  const files = {rgb: null, xyz: null};
  const fileLabels = {
    rgb: {button: 'Seleccionar imagen', ext: 'png'},
    xyz: {button: 'Seleccionar nube', ext: 'mat'}
  };
  const measurements = [
    {key: 'area_cm2', label: 'Área', unit: 'cm²'},
    {key: 'depth_mm', label: 'Profundidad máxima', unit: 'mm'},
    {key: 'diameter_mm', label: 'Diámetro medio', unit: 'mm'}
  ];
  const severityLabels = {L: 'Baja', M: 'Media', H: 'Alta'};
  const formatNumber = new Intl.NumberFormat('es-ES', {minimumFractionDigits: 0, maximumFractionDigits: 2});
  const formatIou = new Intl.NumberFormat('es-ES', {minimumFractionDigits: 2, maximumFractionDigits: 2});
  let imageUrl = null;
  let ownMaskUrl = null;
  let result = null;
  let precalculated = false;
  let cloudView = null;
  let cloudFrame = 0;
  let cloudRequest;
  let cloudMode = 'detail';
  const caseCatalog = new Map();
  let demoTrigger;
  let catalogLoad;
  let busy = false;

  function iconUse(owner, name) {
    owner.querySelector('use').setAttribute('href', '#' + name + '-icon');
  }
  function displayError(message) {
    errorBox.hidden = !message;
    errorBox.textContent = message || '';
  }
  function clearImageUrl() {
    if (imageUrl) URL.revokeObjectURL(imageUrl);
    imageUrl = null;
  }
  function setFile(kind, file) {
    if (busy) return;
    if (file && !file.name.toLowerCase().endsWith('.' + fileLabels[kind].ext)) {
      displayError('Elige un archivo .' + fileLabels[kind].ext + ' para ' + (kind === 'rgb' ? 'la imagen RGB.' : 'la nube de puntos.'));
      return;
    }
    displayError('');
    files[kind] = file;
    const zone = document.querySelector('[data-kind="' + kind + '"]');
    zone.classList.toggle('has-file', Boolean(file));
    zone.querySelector('[data-name]').textContent = file?.name || fileLabels[kind].button;
    zone.querySelector('[data-detail]').textContent = file ? formatNumber.format(file.size / (1024 * 1024)) + ' MB · Clic para cambiar' : 'o arrastra el archivo aquí';
    iconUse(zone.querySelector('.upload-arrow'), file ? 'check' : 'upload');
    const n = Number(Boolean(files.rgb)) + Number(Boolean(files.xyz));
    byId('file-count').textContent = n + ' / 2';
    byId('file-count').classList.toggle('ready', n === 2);
    byId('run').disabled = n !== 2;
    if (kind !== 'rgb') return;
    clearImageUrl();
    if (file) imageUrl = URL.createObjectURL(file);
    const cover = byId('cover');
    cover.src = imageUrl || 'portada.jpg';
    cover.alt = file ? 'Vista previa de la imagen RGB seleccionada' : 'Bache en el pavimento con el contorno predicho';
    cover.parentElement.classList.toggle('user-image', Boolean(file));
    byId('contour-label').hidden = Boolean(file);
    byId('preview-label').textContent = file ? 'Imagen de entrada' : 'Captura de muestra';
    byId('preview-id').textContent = file ? 'RGB' : coverCase;
  }
  for (const kind of Object.keys(files)) {
    const input = byId(kind);
    const zone = input.closest('.upload-field');
    input.addEventListener('change', () => {
      if (input.files.length) setFile(kind, input.files[0]);
    });
    let dragDepth = 0;
    zone.addEventListener('dragenter', event => {
      event.preventDefault();
      if (++dragDepth === 1) zone.classList.add('drag');
    });
    zone.addEventListener('dragleave', () => {
      if (--dragDepth <= 0) { dragDepth = 0; zone.classList.remove('drag'); }
    });
    zone.addEventListener('dragover', event => event.preventDefault());
    zone.addEventListener('drop', event => {
      event.preventDefault();
      zone.classList.remove('drag');
      dragDepth = 0;
      if (event.dataTransfer.files.length !== 1) {
        displayError('Arrastra un archivo a la vez en su campo correspondiente.');
        return;
      }
      setFile(kind, event.dataTransfer.files[0]);
    });
  }
  byId('file-mode-hint').hidden = !fileMode || webDemo;
  if (webDemo) {
    byId('runtime-label').textContent = 'Demo web';
    byId('web-demo').hidden = false;
    byId('input-hint').textContent = 'Carga el RGB y su XYZ alineado en milímetros. Tus archivos se procesan en tu navegador.';
  }
  function loadCaseCatalog() {
    if (catalogLoad) return;
    byId('cases-error').hidden = true;
    const status = byId('cases-status');
    status.textContent = 'Cargando casos de prueba…';
    status.hidden = false;
    catalogLoad = window.listarCasosFan().then(cases => {
      cases.sort((a, b) => (b.case === '2-38') - (a.case === '2-38') || (b.depth ?? -1) - (a.depth ?? -1));
      for (const item of cases) {
        caseCatalog.set(item.case, item);
        const card = document.createElement('button');
        card.type = 'button';
        card.className = 'case-card';
        const thumbnail = new Image(360, 216);
        thumbnail.src = './muestras/' + item.case + '-mini.webp';
        thumbnail.loading = 'lazy';
        thumbnail.alt = '';
        const label = document.createElement('strong');
        label.textContent = 'Fan ' + item.case;
        const measures = document.createElement('span');
        measures.textContent = formatIou.format(item.iou * 100) + ' % IoU · ' + valueText(item.depth, 'mm');
        card.append(thumbnail, label, measures);
        card.addEventListener('click', () => openDemo(item.case, card, byId('cases-error')));
        byId('case-grid').append(card);
      }
    }).catch(() => {
      catalogLoad = null;
      byId('cases-error').textContent = 'No se pudieron cargar los casos. Vuelve a la portada y abre el selector para reintentar.';
      byId('cases-error').hidden = false;
    }).finally(() => { status.hidden = true; });
  }

  function setBusy(active) {
    busy = active;
    charge.inert = active;
    casePage.inert = active;
    loading.hidden = !active;
    form.setAttribute('aria-busy', String(active));
    if (active) {
      byId('load-note').textContent = 'Comprobando el par RGB y XYZ…';
    }
  }
  function switchPage(showReport, showCases = false) {
    report.hidden = !showReport;
    casePage.hidden = !showCases;
    charge.hidden = showReport || showCases;
    // Keep the compare animation from drawing while the landing page is hidden.
    charge.dispatchEvent(new Event(charge.hidden ? 'leave-landing' : 'return-to-landing'));
    const sweep = byId('transition');
    sweep.hidden = false;
    sweep.getAnimations?.().forEach(animation => { animation.cancel(); animation.play(); });
    window.setTimeout(() => { sweep.hidden = true; }, 800);
    window.scrollTo(0, 0);
    if (showReport) report.focus({preventScroll: true});
    else if (showCases) casePage.focus({preventScroll: true});
    else byId('rgb').focus({preventScroll: true});
  }
  function analyzeLive(rgb, xyz) {
    return new Promise((resolve, reject) => {
      const request = new XMLHttpRequest();
      const data = new FormData();
      data.append('rgb', rgb);
      data.append('xyz', xyz);
      const status = byId('load-note');
      status.textContent = 'Cargando RGB y XYZ…';
      request.open('POST', '/api/analizar');
      request.responseType = 'json';
      request.timeout = 180000;
      request.upload.onprogress = event => {
        if (event.lengthComputable) status.textContent = 'Cargando RGB y XYZ · ' + Math.floor(100 * event.loaded / event.total) + ' %';
      };
      request.upload.onload = () => { status.textContent = 'Ejecutando PotholeBAF-Net y midiendo el relieve…'; };
      request.onload = () => {
        const payload = request.response;
        if (request.status < 200 || request.status >= 300 || !payload?.prediction_mask) {
          reject(new Error(payload?.error || 'El servidor no pudo analizar este par de archivos.'));
        } else if (!Number.isFinite(payload.scale) || !payload.scale_selection) {
          reject(new Error('Reinicia el motor con Iniciar visor.command para usar la configuración actual.'));
        } else {
          resolve(payload);
        }
      };
      request.onerror = () => reject(new Error('Abre Iniciar visor.command para conectar con el motor local.'));
      request.ontimeout = () => reject(new Error('El análisis tardó demasiado. Inténtalo nuevamente.'));
      request.send(data);
    });
  }
  function showResult(rgbName) {
    prepareReport(rgbName);
    switchPage(true);
    drawObject();
  }
  async function openDemo(id, trigger, errorBox) {
    if (busy) return;
    displayError('');
    errorBox.hidden = true;
    setBusy(true);
    byId('load-note').textContent = 'Cargando la imagen y el resultado del caso ' + id + '…';
    try {
      const demo = await window.cargarDemoFan(id);
      clearImageUrl();
      imageUrl = URL.createObjectURL(demo.rgb);
      result = demo.result;
      precalculated = true;
      demoTrigger = trigger;
      byId('back-label').textContent = 'Volver a los casos';
      showResult('Fan ' + id);
    } catch (error) {
      errorBox.textContent = error instanceof TypeError
        ? 'No se pudo conectar con los datos de Fan. Vuelve a intentarlo.'
        : error.message || 'No se pudo cargar el caso de prueba.';
      errorBox.hidden = false;
    } finally {
      setBusy(false);
      if (!errorBox.hidden) trigger.focus();
    }
  }
  byId('open-demo').addEventListener('click', () => {
    switchPage(false, true);
    loadCaseCatalog();
  });
  byId('back-from-cases').addEventListener('click', () => {
    switchPage(false);
    byId('open-demo').focus({preventScroll: true});
  });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (busy || !files.rgb || !files.xyz) return;
    displayError('');
    setBusy(true);
    try {
      if (files.rgb.size + files.xyz.size > 160 * 1024 ** 2) {
        throw new Error('Selecciona un par RGB y XYZ de hasta 160 MiB en total.');
      }
      if (webDemo) {
        result = await window.analizarArchivosPropios(files.rgb, files.xyz, text => {
          byId('load-note').textContent = text;
        });
        if (ownMaskUrl) URL.revokeObjectURL(ownMaskUrl);
        ownMaskUrl = URL.createObjectURL(result.prediction_mask);
        result.prediction_mask = ownMaskUrl;
        precalculated = false;
      } else {
        try {
          result = await window.buscarEjemploLocal(files.rgb, files.xyz);
        } catch (error) {
          if (fileMode || webDemo || !error.muestraAusente) throw error;
          result = null;
        }
        precalculated = Boolean(result);
        if (!result) {
          if (fileMode) throw new Error('Abre Iniciar visor.command para analizar este par. El HTML directo admite los diez pares de inputs.');
          result = await analyzeLive(files.rgb, files.xyz);
        }
      }
      showResult(files.rgb.name);
    } catch (error) {
      switchPage(false);
      displayError(error instanceof TypeError && !fileMode ? 'No se pudo conectar al motor. Abre Iniciar visor.command y vuelve a intentarlo.' : error.message || 'No se pudo completar el análisis.');
    } finally {
      setBusy(false);
    }
  });
  byId('new-case').addEventListener('click', () => {
    cancelAnimationFrame(cloudFrame);
    cloudRequest?.abort();
    cloudView?.destruir();
    cloudView = null;
    result = null;
    if (ownMaskUrl) URL.revokeObjectURL(ownMaskUrl);
    ownMaskUrl = null;
    form.reset();
    for (const kind of Object.keys(files)) setFile(kind, null);
    switchPage(false, Boolean(demoTrigger));
    demoTrigger?.focus();
    demoTrigger = null;
    byId('back-label').textContent = 'Nueva inspección';
  });

  function setFrame(frame, mask) {
    frame.style.setProperty('--aspect', result.width + ' / ' + result.height);
    frame.querySelector('.frame-rgb').src = imageUrl;
    frame.querySelector('.frame-mask').src = mask;
    frame.style.setProperty('--mask', 'url("' + mask + '")');
    displayMode(frame, 'overlay');
    frame.dataset.zoom = 'detail';
  }
  function displayMode(frame, mode) {
    frame.querySelector('.frame-rgb').hidden = mode === 'mask';
    frame.querySelector('.frame-tint').hidden = mode !== 'overlay';
    frame.querySelector('.frame-mask').hidden = mode !== 'mask';
    for (const button of document.querySelectorAll('[data-figure="' + frame.id + '"] [data-mode]')) {
      button.setAttribute('aria-pressed', String(button.dataset.mode === mode));
    }
  }
  for (const bar of document.querySelectorAll('.mode-bar[data-figure]')) {
    const frame = byId(bar.dataset.figure);
    bar.addEventListener('click', event => {
      const button = event.target.closest('button[data-mode]');
      if (button) displayMode(frame, button.dataset.mode);
    });
    const zoom = document.createElement('button');
    zoom.type = 'button';
    zoom.className = 'zoom-frame';
    zoom.title = 'Alternar entre el encuadre del bache y el fotograma completo';
    zoom.addEventListener('click', () => {
      frame.dataset.zoom = frame.dataset.zoom === 'detail' ? 'full' : 'detail';
      cropFrame(frame, currentObject()?.bbox);
    });
    bar.append(zoom);
  }
  function cropFrame(frame, box) {
    const zoomButton = document.querySelector('[data-figure="' + frame.id + '"] .zoom-frame');
    zoomButton.hidden = !box;
    const useDetail = frame.dataset.zoom === 'detail' && box;
    zoomButton.textContent = useDetail ? 'Ver fotograma' : 'Ver detalle';
    let scale = 1, offsetX = 0, offsetY = 0;
    if (useDetail) {
      const [left, top, width, height] = box;
      scale = Math.max(1, Math.min(10, result.width / (width * 1.7), result.height / (height * 1.7)));
      const targetCoord = (center, side) => Math.max(1 - scale, Math.min(0, .5 - center / side * scale));
      offsetX = targetCoord(left + width / 2, result.width) * 100;
      offsetY = targetCoord(top + height / 2, result.height) * 100;
    }
    frame.style.setProperty('--frame-transform', 'translate(' + offsetX + '%, ' + offsetY + '%) scale(' + scale + ')');
  }
  function prepareReport(rgbName) {
    cloudMode = 'detail';
    byId('cloud-switch').hidden = !caseCatalog.get(result.case)?.context;
    byId('case-code').textContent = result.case ? 'FAN / ' + result.case : 'CAPTURA PROPIA';
    byId('image-facts').textContent = rgbName + ' · ' + result.width + ' × ' + result.height + ' px';
    const mode = precalculated ? 'Resultado precalculado' : (webDemo ? 'Inferencia en el navegador' : 'Inferencia local');
    const scale = result.scale.toFixed(2).replace('.', ',');
    const selection = result.scale_selection === 'manual_iou' ? ' · Seleccionada por IoU manual' : ' · Escala predeterminada';
    byId('calculated-mode').textContent = mode + ' · PotholeBAF-Net · Escala RGB ' + scale + '×' + selection;
    setFrame(byId('prediction-figure'), result.prediction_mask);
    const annotated = Boolean(result.manual_mask);
    byId('reference-area').hidden = !annotated;
    byId('reference-grid').hidden = !annotated;
    byId('iou-metric').hidden = !annotated;
    byId('iou-metric').parentElement.classList.toggle('metrics-own', !annotated);
    byId('reference-note').textContent = annotated
      ? 'El área y la profundidad de referencia se estiman sobre la nube XYZ con el contorno dibujado a mano. Son medidas derivadas, sin verificación en campo.'
      : 'Esta captura no tiene una etiqueta manual asociada. El IoU y los errores de medición requieren esa referencia.';
    if (annotated) setFrame(byId('reference-figure'), result.manual_mask);
    const selector = byId('object-select');
    selector.replaceChildren();
    for (const [index, object] of result.objects.entries()) {
      const label = !object.prediction ? ' · solo etiqueta manual' : !object.reference && annotated ? ' · solo modelo' : '';
      selector.add(new Option('Bache ' + object.id + label, index));
    }
    selector.closest('.object-bar').hidden = result.objects.length < 2;
    setStat('iou-value', result.iou == null ? null : result.iou * 100, '%', formatIou);
  }
  function setStat(id, value, unit, formatter = formatNumber) {
    const node = byId(id);
    node.replaceChildren(document.createTextNode(Number.isFinite(value) ? formatter.format(value) : '—'));
    if (Number.isFinite(value)) {
      const suffix = document.createElement('small');
      suffix.textContent = ' ' + unit;
      node.append(suffix);
    }
  }
  function currentObject() {
    return result?.objects[Number(byId('object-select').value) || 0] || null;
  }
  function severityText(measure) {
    if (!measure) return '—';
    if (measure.severity) return measure.severity + ' · ' + severityLabels[measure.severity];
    return measure.severity_reason?.startsWith('Fuera de tabla') ? 'Fuera de tabla' : 'Sin asignar';
  }
  function valueText(value, unit) {
    return Number.isFinite(value) ? formatNumber.format(value) + ' ' + unit : '—';
  }
  function addTableRow(body, label, values) {
    const row = document.createElement('tr');
    const head = document.createElement('th');
    head.scope = 'row';
    head.textContent = label;
    row.append(head);
    for (const value of values) {
      const cell = document.createElement('td');
      cell.textContent = value;
      row.append(cell);
    }
    body.append(row);
  }
  function drawObject() {
    const obj = currentObject();
    const predicted = obj?.prediction;
    const ref = obj?.reference;
    window.explicarAstM(predicted);
    const severity = byId('severity-value');
    severity.textContent = severityText(predicted);
    severity.className = predicted?.severity ? 'sev-' + predicted.severity.toLowerCase() : 'severity-unrated';
    byId('severity-reference').hidden = !ref;
    const referenceSeverity = byId('severity-reference-value');
    referenceSeverity.textContent = severityText(ref);
    referenceSeverity.className = ref?.severity ? 'sev-' + ref.severity.toLowerCase() : 'severity-unrated';
    const referenceDepth = byId('severity-reference-depth');
    referenceDepth.hidden = !Number.isFinite(ref?.depth_mm);
    referenceDepth.textContent = valueText(ref?.depth_mm, 'mm') + ' de profundidad';
    setStat('area-value', predicted?.area_cm2, 'cm²');
    setStat('depth-value', predicted?.depth_mm, 'mm');
    setStat('diameter-value', predicted?.diameter_mm, 'mm');
    let note;
    if (!obj) note = 'No se identificaron componentes medibles en el fotograma.';
    else if (!predicted) note = 'Este bache aparece en la etiqueta manual y carece de un contorno asociado del modelo.';
    else {
      const reasons = [];
      if (predicted.severity_reason) reasons.push(predicted.severity_reason.replace(/^Fuera de tabla · /, 'Fuera de tabla por '));
      if (Number.isFinite(predicted.equivalent_count)) reasons.push('N equivalente: ' + formatNumber.format(predicted.equivalent_count));
      note = reasons.join(' · ');
    }
    byId('model-note').textContent = note || '';
    cropFrame(byId('prediction-figure'), obj?.bbox);
    if (result.manual_mask) cropFrame(byId('reference-figure'), obj?.bbox);
    const tbody = byId('comparison-rows');
    tbody.replaceChildren();
    addTableRow(tbody, 'Etiqueta', [predicted?.label || '—', ref?.label || '—', '—']);
    for (const {key, label, unit} of measurements) {
      addTableRow(tbody, label, [valueText(predicted?.[key], unit), valueText(ref?.[key], unit), valueText(obj?.errors?.[key], unit)]);
    }
    const modelSeverity = severityText(predicted);
    const manualSeverity = severityText(ref);
    const comparable = predicted && ref && modelSeverity !== 'Sin asignar' && manualSeverity !== 'Sin asignar';
    const comparison = comparable ? (modelSeverity === manualSeverity ? 'Coincide' : 'Difiere') : '—';
    addTableRow(tbody, 'Severidad', [modelSeverity, manualSeverity, comparison]);
    const details = ['Profundidad máxima observada en el XYZ respecto al plano del pavimento.'];
    if (result.manual_mask && !ref && predicted) details.push('La predicción no coincide con un objeto de la etiqueta manual.');
    if (ref?.severity_reason) details.push('Referencia ASTM: ' + ref.severity_reason + '.');
    byId('comparison-foot').textContent = details.join(' ');
    renderCloud();
  }

  function renderCloud() {
    cancelAnimationFrame(cloudFrame);
    cloudRequest?.abort();
    cloudView?.destruir();
    cloudView = null;
    const host = byId('cloud-viewport');
    const caption = byId('cloud-caption');
    const context = cloudMode === 'context';
    for (const button of byId('cloud-switch').querySelectorAll('button')) {
      button.setAttribute('aria-pressed', String(button.dataset.cloud === cloudMode));
    }
    const pending = document.createElement('p');
    pending.className = 'cloud-pending';
    pending.textContent = 'Preparando la vista 3D…';
    host.replaceChildren(pending);
    caption.textContent = '';
    const request = cloudRequest = new AbortController();
    // El navegador puede pintar la máscara y la tabla antes de iniciar WebGL.
    cloudFrame = requestAnimationFrame(() => {
      cloudFrame = requestAnimationFrame(async () => {
        try {
          const data = context ? await window.cargarNubeFan(result.case, request.signal) : currentObject()?.cloud;
          if (request.signal.aborted) return;
          host.replaceChildren();
          cloudView = window.NubeBache.montar(host, data || null, {context});
          if (data) caption.textContent = context
            ? formatNumber.format(data.count) + ' puntos muestreados de todo el fotograma.'
            : 'El realce vertical se aplica solo al dibujo. Las medidas y el color usan mm reales.';
        } catch {
          if (!request.signal.aborted) pending.textContent = 'No se pudo cargar la nube. Vuelve a elegir el encuadre para reintentar.';
        }
      });
    });
  }
  byId('cloud-switch').addEventListener('click', event => {
    const button = event.target.closest('[data-cloud]');
    if (!button) return;
    cloudMode = button.dataset.cloud;
    renderCloud();
  });
  byId('object-select').addEventListener('change', drawObject);
})();
