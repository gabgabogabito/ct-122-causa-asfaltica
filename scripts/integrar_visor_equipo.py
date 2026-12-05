"""Integra el diseño del equipo con inferencia web y clasificación ASTM."""
import argparse
from pathlib import Path
import shutil
import tempfile

from exportar_vercel import export, replace_once

ASSETS = ("index.html", "app.js", "estilos.css", "ejemplos.js", "nube.js", "comparacion.js",
          "encuadre-ascii.gif", "encuadre-animado.gif", "marca.svg", "portada.jpg",
          "space-grotesk.woff2", "space-grotesk-OFL.txt")


def integrate(template, destination, model):
    samples = template / "muestras"
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "sitio"
        export(base, samples, model)
        benchmark = (base / "index.html").read_text()
        start = benchmark.index('      <section class="panel astm-panel"')
        end = benchmark.index('      <section id="reference-area"', start)
        astm = benchmark[start:end]
        css = "\n".join(line for line in (base / "estilos.css").read_text().splitlines()
                        if line.startswith(".astm"))
        shutil.move(base, destination)

    for name in ASSETS:
        shutil.copyfile(template / name, destination / name)

    for name in ("catalogo.json", *[f.name for f in samples.glob("*.webp")],
                 *[f.name for f in samples.glob("*-nube.json")]):
        shutil.copyfile(samples / name, destination / "muestras" / name)

    html = (destination / "index.html").read_text()
    html = replace_once(html, '  <script defer src="app.js"></script>',
                        '  <script defer src="archivos-propios.js"></script>\n  <script defer src="app.js"></script>')
    html = replace_once(html, '<div><span>IoU del fotograma</span>',
                        '<div id="iou-metric"><span>IoU del fotograma</span>')
    html = replace_once(html, '            <span id="severity-reference-depth"></span>\n          </div>',
                        '            <span id="severity-reference-depth"></span>\n          </div>\n'
                        '          <a class="astm-link" href="#tabla-astm">Ver tabla X1.1 ↓</a>')
    html = replace_once(html, '      <section id="reference-area"', astm + '      <section id="reference-area"')
    (destination / "index.html").write_text(html)

    app = (destination / "app.js").read_text()
    app = replace_once(app, '  let imageUrl = null;', '  let imageUrl = null;\n  let ownMaskUrl = null;')
    app = replace_once(app, 'Puedes abrir un par oficial de Fan incluido en la demo. Para analizar capturas nuevas, ejecuta el motor local.',
                        'Carga el RGB y su XYZ alineado en milímetros. Tus archivos se procesan en tu navegador.')
    app = replace_once(app, "  byId('file-mode-hint').hidden = !fileMode;",
                        "  byId('file-mode-hint').hidden = !fileMode || webDemo;")
    start = app.index("      try {\n        result = await window.buscarEjemploLocal")
    end = app.index("      showResult(files.rgb.name);", start)
    original = app[start:end]
    original = "\n".join(line for line in original.splitlines()
                         if "if (webDemo) throw new Error" not in line)
    app = app[:start] + """      if (webDemo) {
        result = await window.analizarArchivosPropios(files.rgb, files.xyz, text => {
          byId('load-note').textContent = text;
        });
        if (ownMaskUrl) URL.revokeObjectURL(ownMaskUrl);
        ownMaskUrl = URL.createObjectURL(result.prediction_mask);
        result.prediction_mask = ownMaskUrl;
        precalculated = false;
      } else {
""" + "\n".join("  " + line for line in original.splitlines()) + "\n      }\n" + app[end:]
    app = replace_once(app, '    form.reset();',
                        '    if (ownMaskUrl) URL.revokeObjectURL(ownMaskUrl);\n    ownMaskUrl = null;\n    form.reset();')
    app = replace_once(app, "const mode = precalculated ? 'Resultado precalculado' : 'Inferencia local';",
                        "const mode = precalculated ? 'Resultado precalculado' : (webDemo ? 'Inferencia en el navegador' : 'Inferencia local');")
    app = replace_once(app, "    byId('reference-grid').hidden = !annotated;",
                        """    byId('reference-area').hidden = !annotated;
    byId('reference-grid').hidden = !annotated;
    byId('iou-metric').hidden = !annotated;
    byId('iou-metric').parentElement.classList.toggle('metrics-own', !annotated);""")
    app = replace_once(app, "    const severity = byId('severity-value');",
                        "    window.explicarAstM(predicted);\n    const severity = byId('severity-value');")
    (destination / "app.js").write_text(app)

    with (destination / "estilos.css").open("a") as file:
        file.write("\n" + css + "\n"
                   "@media(min-width:731px) {.metrics-strip.metrics-own {grid-template-columns:repeat(4,minmax(0,1fr))}}\n"
                   ".metrics-own > #iou-metric + div {border-left:0}\n"
                   "@media(max-width:730px) {.metrics-strip.metrics-own {grid-template-columns:repeat(2,minmax(0,1fr))}"
                   ".metrics-own > div:nth-child(3) {border-top:0;border-left:1px solid var(--line)}"
                   ".metrics-own > div:nth-child(4) {border-top:1px solid var(--line);border-left:0}"
                   ".metrics-own > div:nth-child(5) {border-top:1px solid var(--line);border-left:1px solid var(--line)}}\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plantilla", type=Path)
    parser.add_argument("destino", type=Path)
    parser.add_argument("--modelo", type=Path, required=True)
    args = parser.parse_args()
    if args.destino.exists():
        parser.error("El destino debe ser una carpeta nueva.")
    integrate(args.plantilla, args.destino.resolve(), args.modelo)


if __name__ == "__main__":
    main()
