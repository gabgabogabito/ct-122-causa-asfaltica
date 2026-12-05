"""Empaqueta el visor y los diez resultados precalculados como sitio estático."""
import argparse
import ast
import json
from pathlib import Path
import shutil

VISOR = Path(__file__).resolve().parents[1] / "Output Final" / "visor"
ROOT = VISOR.parents[1]
BASE = ROOT / "web/plantilla-base"
FAN = "https://raw.githubusercontent.com/ruirangerfan/stereo_pothole_datasets/master"
ASSETS = ("ejemplos.js", "nube.js", "portada.jpg", "marca.svg", "encuadre-animado.gif", "encuadre-ascii.gif")


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"No se encontró un único punto de integración: {old!r}")
    return source.replace(old, new, 1)


def export(destination, samples, model):
    refs = json.loads((VISOR / "referencias.json").read_text())
    rows = [r for r in refs if "scale" in r]
    if len(rows) != 10:
        raise ValueError("Se esperaban diez casos registrados.")
    for row in rows:
        case = row["case"]
        if not (samples / f"{case}.js").is_file():
            raise FileNotFoundError(f"Falta la muestra {case}. Ejecuta scripts/preparar_demo.py --todos.")

    destination.mkdir(parents=True)
    (destination / "muestras").mkdir()
    for name in ASSETS:
        shutil.copyfile((BASE if name == "ejemplos.js" else VISOR) / name, destination / name)
    for row in rows:
        name = row["case"] + ".js"
        shutil.copyfile(samples / name, destination / "muestras" / name)

    html = (BASE / "index.html").read_text()
    html = replace_once(html, 'Carga una imagen y su nube de puntos para medir el bache en 3D.',
                        'Abre un caso de Fan o analiza tu propio par RGB + XYZ en el navegador.')
    scores = {r["case"]: r["iou"] for r in json.loads((ROOT / "resultados/seleccion_demo.json").read_text())}
    cards = "\n".join(
        f'<button type="button" data-demo-id="{r["case"]}" class="demo-card"><strong>Fan {r["case"]}</strong>'
        f'<span>{scores[r["case"]]:.2%} IoU</span></button>'
        for r in sorted(rows, key=lambda row: (row["case"] != "2-38", -scores[row["case"]]))
    ).replace(".", ",")
    intro_html = """<section class="panel demo-intro">
        <div><h2>Casos de prueba</h2><p>Explora diez casos de Fan con máscara manual y relieve 3D.</p></div>
        <button class="primary" type="button" id="open-gallery" aria-expanded="false" aria-controls="demo-gallery"><span>Ver casos de prueba</span></button>
      </section>
      <section class="panel demo-gallery" id="demo-gallery" hidden aria-label="Casos de Fan">
        <div class="demo-grid">""" + cards + """</div>
        <p class="input-hint">Resultados precalculados. RGB del <a class="astm-link" href="https://github.com/ruirangerfan/stereo_pothole_datasets">dataset público de Fan</a>.</p>
      </section>
      <p class="error-message" id="demo-error" role="alert" hidden></p>
      """
    html = replace_once(html, '<div class="entry-layout">', intro_html + '<div class="entry-layout">')
    html = replace_once(html, '<h2>Archivos de entrada</h2>', '<h2>Analizar archivos propios</h2>')
    html = replace_once(html, 'Elige los dos archivos de una misma carpeta de <code>inputs</code>.',
                       'Carga el RGB y su XYZ alineado en milímetros. El análisis se ejecuta en tu navegador.')
    html = replace_once(html, '<script defer src="app.js"></script>', '<script defer src="archivos-propios.js"></script>\n  <script defer src="app.js"></script>')
    html = replace_once(html, '<p class="astm-key">', '<p class="astm-caso" id="astm-caso"></p>\n        <p class="astm-key">')
    html = replace_once(html, '<div class="wrap mast-inner">',
        '<div class="wrap mast-inner">\n      <img class="ascii-brand" src="encuadre-ascii.gif" width="448" height="448" alt="" aria-hidden="true">')
    html = replace_once(html, '<i></i> Sistema local', '<i></i> Demo interactiva')
    (destination / "index.html").write_text(html)
    css = (BASE / "estilos.css").read_text()
    css += """
.demo-intro {display:flex;align-items:center;gap:16px;justify-content:space-between;padding:18px;margin-bottom:12px}
.demo-intro h2 {font-size:20px;margin-bottom:5px}
.demo-intro p {font-size:13px;color:var(--muted)}
.demo-intro .primary {width:auto;margin:0;white-space:nowrap}
.demo-gallery {padding:14px;margin:0 0 16px}
.demo-grid {display:grid;grid-template-columns:repeat(auto-fit,minmax(104px,1fr));gap:8px}
.demo-card {display:grid;gap:5px;padding:12px 8px;border:1px solid var(--line);border-radius:5px;background:var(--well);text-align:center}
.demo-card:hover,.demo-card:focus-visible {border-color:var(--teal)}
.demo-card span {font-size:11px;color:var(--teal)}
.astm-caso {margin-top:12px;padding:10px 12px;border-left:3px solid var(--teal);background:var(--well);font-size:13px;line-height:1.5}
.astm-table td.astm-active {box-shadow:inset 0 0 0 2px var(--ink)}
@media(max-width:510px) {.demo-intro {align-items:flex-start;flex-direction:column}}
.ascii-brand {display:block; flex:none; width:clamp(48px,8vw,86px); height:auto; margin-block:2px}
@media (prefers-reduced-motion: reduce) {.ascii-brand {display:none}}
"""
    (destination / "estilos.css").write_text(css)
    app = (BASE / "app.js").read_text()
    app = replace_once(app, "  byId('file-mode-hint').hidden = !fileMode;", "  byId('file-mode-hint').hidden = true;")
    start = app.index("      try {\n        result = await window.buscarEjemploLocal")
    end = app.index("      prepareReport();", start)
    app = app[:start] + """      result = await window.analizarArchivosPropios(files.rgb, files.xyz, text => {
        byId('load-note').textContent = text;
      });
      if (ownMaskUrl) URL.revokeObjectURL(ownMaskUrl);
      ownMaskUrl = URL.createObjectURL(result.prediction_mask);
      result.prediction_mask = ownMaskUrl;
      precalculated = false;
""" + app[end:]
    app = replace_once(app,"  let imageUrl = null;", "  let imageUrl = null;\n  let ownMaskUrl = null;")
    app = replace_once(app,"    form.reset();","    if (ownMaskUrl) URL.revokeObjectURL(ownMaskUrl);\n    ownMaskUrl = null;\n    form.reset();")
    app = replace_once(app, "files.rgb.name + ' · ' + result.width", "(files.rgb?.name || 'RGB de Fan') + ' · ' + result.width")
    app = replace_once(app, "const mode = precalculated ? 'Resultado precalculado' : 'Inferencia local';",
                       "const mode = precalculated ? 'Resultado precalculado' : 'Inferencia en el navegador';")
    app = replace_once(app, "    byId('reference-grid').hidden = !annotated;",
                       "    byId('reference-area').hidden = !annotated;\n    byId('reference-grid').hidden = !annotated;")
    app = replace_once(app, "    const severity = byId('severity-value');",
                       "    window.explicarAstM(predicted);\n    const severity = byId('severity-value');")
    intro = f"""  const demo = byId('demo-gallery');
  byId('open-gallery').addEventListener('click', () => {{
    demo.hidden = !demo.hidden;
    byId('open-gallery').setAttribute('aria-expanded', String(!demo.hidden));
    if (!demo.hidden) demo.querySelector('button').focus();
  }});
  demo.addEventListener('click', async event => {{
    const card = event.target.closest('[data-demo-id]');
    if (busy || !card) return;
    const errorBox = byId('demo-error');
    errorBox.hidden = true;
    const id = card.dataset.demoId;
    const [sequence, frame] = id.split('-');
    setBusy(true);
    demo.setAttribute('aria-busy', 'true');
    byId('load-note').textContent = 'Cargando el caso y su imagen RGB…';
    try {{
      const photo = new Image();
      photo.src = '{FAN}/dataset' + sequence + '/rgb/' + frame + '.png';
      let timeout;
      try {{
        [result] = await Promise.race([
          Promise.all([window.leerCasoDemo(id), photo.decode()]),
          new Promise((_, reject) => {{ timeout = setTimeout(() => reject(new Error('La carga tardó demasiado.')), 15000); }})
        ]);
      }} finally {{
        clearTimeout(timeout);
      }}
      imageUrl = photo.src;
      precalculated = true;
      prepareReport();
      switchPage(true);
      drawObject();
    }} catch {{
      switchPage(false);
      errorBox.textContent = 'No se pudo abrir el caso. Comprueba la conexión y vuelve a intentarlo.';
      errorBox.hidden = false;
    }} finally {{
      setBusy(false);
      demo.setAttribute('aria-busy', 'false');
    }}
  }});
"""
    app = replace_once(app, "  function setFrame(frame, mask) {", intro + "\n  function setFrame(frame, mask) {")
    (destination / "app.js").write_text(app)
    examples = destination / "ejemplos.js"
    examples.write_text(replace_once(examples.read_text(),
        "  window.buscarEjemploLocal = async", """  window.leerCasoDemo = id => ejemplos.some(e => e.case === id)
    ? leerResultado(id) : Promise.reject(new Error('Caso desconocido.'));
  window.buscarEjemploLocal = async"""))
    for name in ("inferencia-worker.js", "archivos-propios.js", "medicion.py"):
        shutil.copyfile(ROOT / "web" / name, destination / name)
    shutil.copyfile(ROOT / "Modelo/geometria_fan.py", destination / "geometria_fan.py")
    shutil.copyfile(model, destination / "potholebaf.onnx")
    source = (VISOR / "motor.py").read_text()
    names = {"_camera", "severidad", "_basis", "_dimensions", "_measure", "_encoded", "_sample", "_cloud"}
    functions = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert len(functions) == len(names)
    text = "import base64\nimport numpy as np\nfrom scipy import ndimage as ndi\nfrom geometria_fan import fit_plane, footprint, ray_calibration\n\n"
    for function in functions:
        text += ast.get_source_segment(source, function) + "\n\n"
    text = replace_once(text, '    _, (length, width), _ = cv2.minAreaRect(local.astype(np.float32))',
                        '    from medicion import minimum_rectangle\n    length, width = minimum_rectangle(local)')
    (destination / "motor_geometria.py").write_text(text)
    (destination / "vercel.json").write_text(json.dumps({"framework": None, "buildCommand": None, "outputDirectory": "."}, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", type=Path, help="Carpeta nueva para el sitio estático")
    parser.add_argument("--muestras", type=Path, default=VISOR / "muestras")
    parser.add_argument("--modelo", type=Path, required=True, help="Modelo PotholeBAF-Net exportado a ONNX")
    args = parser.parse_args()
    export(args.destino, args.muestras, args.modelo)


if __name__ == "__main__":
    main()
