"""Empaqueta el visor y los diez resultados precalculados como sitio estático."""
import argparse
import json
from pathlib import Path
import shutil

VISOR = Path(__file__).resolve().parents[1] / "Output Final" / "visor"
FAN = "https://raw.githubusercontent.com/ruirangerfan/stereo_pothole_datasets/master"
ASSETS = ("ejemplos.js", "nube.js", "portada.jpg", "marca.svg", "encuadre-animado.gif", "encuadre-ascii.gif")


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"No se encontró un único punto de integración: {old!r}")
    return source.replace(old, new, 1)


def export(destination, samples):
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
        shutil.copyfile(VISOR / name, destination / name)
    for row in rows:
        name = row["case"] + ".js"
        shutil.copyfile(samples / name, destination / "muestras" / name)

    html = (VISOR / "index.html").read_text()
    start = html.index('          <form id="upload-form">')
    end = html.index("          </form>", start)
    html = html[:start] + html[start:end + len("          </form>")].replace(
        '<form id="upload-form">', '<form id="upload-form" hidden>', 1
    ) + html[end + len("          </form>"):]
    html = replace_once(html, '<span id="file-count" class="file-count"', '<span hidden id="file-count" class="file-count"')
    html = replace_once(html, '<h2>Archivos de entrada</h2>', '<h2>Ejemplos de la demo</h2>')
    html = replace_once(html, 'Carga una imagen y su nube de puntos para medir el bache en 3D.',
                        'Explora diez casos de Fan y compara la segmentación con la referencia manual.')
    options = "\n".join(
        f'              <option value="{r["case"]}"{" selected" if r["case"] == "2-38" else ""}>Fan {r["case"]}{" · Severidad baja" if r["case"] == "2-38" else ""}</option>'
        for r in rows
    )
    section = f"""
          <form id="demo-form">
            <label for="demo-case">Fotograma</label>
            <select id="demo-case" class="demo-select">
{options}
            </select>
            <p class="input-hint">Resultados precalculados con PotholeBAF-Net. El RGB se carga desde <a class="astm-link" href="https://github.com/ruirangerfan/stereo_pothole_datasets">el dataset público de Fan</a>.</p>
            <p class="error-message" id="demo-error" role="alert" hidden></p>
            <button class="primary" type="submit"><span>Ver resultado</span><svg aria-hidden="true"><use href="#arrow-icon"/></svg></button>
          </form>"""
    html = replace_once(html, '<form id="upload-form" hidden>', section+'\n          <form id="upload-form" hidden>')
    html = replace_once(html, '<div class="wrap mast-inner">',
        '<div class="wrap mast-inner">\n      <img class="ascii-brand" src="encuadre-ascii.gif" width="448" height="448" alt="" aria-hidden="true">')
    html = replace_once(html, '<i></i> Sistema local', '<i></i> Demo interactiva')
    html = replace_once(html, 'Nueva inspección</button>', 'Ver otro ejemplo</button>')
    html = replace_once(html, 'Analizando el bache<span>', 'Abriendo el ejemplo<span>')
    (destination / "index.html").write_text(html)
    css = (VISOR / "estilos.css").read_text()
    css += """
.demo-select {display:block; width:100%; margin:8px 0 12px; padding:12px; color:var(--ink); background:var(--well); border:1px solid var(--line); border-radius:5px}
#demo-form {padding-bottom:4px}
.ascii-brand {display:block; flex:none; width:clamp(48px,8vw,86px); height:auto; margin-block:2px}
@media (prefers-reduced-motion: reduce) {.ascii-brand {display:none}}
"""
    (destination / "estilos.css").write_text(css)
    app = (VISOR / "app.js").read_text()
    app = replace_once(app, "else byId('rgb').focus", "else byId('demo-case').focus")
    app = replace_once(app, "files.rgb.name + ' · ' + result.width", "'RGB de Fan · ' + result.width")
    intro = f"""  const demo = byId('demo-form');
  demo.addEventListener('submit', async event => {{
    event.preventDefault();
    if (busy) return;
    const errorBox = byId('demo-error');
    errorBox.hidden = true;
    const id = byId('demo-case').value;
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
    (destination / "vercel.json").write_text(json.dumps({"framework": None, "buildCommand": None, "outputDirectory": "."}, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", type=Path, help="Carpeta nueva para el sitio estático")
    parser.add_argument("--muestras", type=Path, default=VISOR / "muestras")
    args = parser.parse_args()
    export(args.destino, args.muestras)


if __name__ == "__main__":
    main()
