<p align="center">
  <img src="Output%20Final/visor/encuadre-ascii.gif" width="132" height="132" alt="Animación del escaneo de un bache">
</p>

<h1 align="center">Chapa Tu Bache</h1>

<p align="center"><strong>Causa Asfáltica · CT-122 · ConstruThon 2026</strong></p>

<p align="center">Segmentación de baches, medición 3D y severidad ASTM para apoyar la inspección vial.</p>

<p align="center">
  <a href="https://demo-vercel-chi-wheat.vercel.app/"><strong>Probar el visor ↗</strong></a>
  &nbsp;·&nbsp;
  <a href="input-prueba">Descargar los casos peruanos A y B</a>
</p>

---

## Antes de entregar

- [x] El caso principal se puede ejecutar con los archivos de prueba indicados abajo.
- [x] Enlace público de prueba disponible.
- [ ] Confirmar que la cuenta de AECODE indicada en el correo tenga acceso al repositorio privado.
- [x] La entrega usa datos públicos y funciona sin claves.
- [x] IA, datos, componentes reutilizados y trabajo previo declarados.
- [ ] Enviar el formulario de entrega con el enlace a este repositorio.

## 1. Problema e impacto — criterio A

**El problema.** Para inventariar baches y calcular el Índice de Condición del Pavimento (PCI), los equipos de conservación deben identificar el contorno, medir la profundidad y asignar la severidad de cada bache. Es un trabajo repetitivo y la medición presencial puede exponer a los inspectores al tránsito.

**Usuarios.** Inspectores viales, equipos de conservación municipal e ingenieros que preparan levantamientos de PCI.

**Qué cambia.** Con una captura RGB y su nube XYZ, el inspector recibe un contorno propuesto, área, diámetro medio, profundidad máxima observada y una propuesta de severidad ASTM. Puede girar la nube 360°, revisar el contorno sobre la fotografía y decidir si acepta la lectura o si requiere volver al campo.

**Relación con la tesis.** Causa Asfáltica desarrolla una herramienta CAD propia para PCI que ya automatiza el procesamiento de grietas longitudinales y transversales. Chapa Tu Bache explora cómo incorporar la medición de baches en ese flujo. El CAD de tesis y su código se mantienen en un proyecto independiente. Esta entrega cubre la segmentación, medición y severidad del bache. El cálculo del PCI total por unidad de muestra queda para la integración posterior.

## 2. Cómo probar la solución — criterio B

**[Abrir Chapa Tu Bache en Vercel](https://demo-vercel-chi-wheat.vercel.app/)**. La demo abre en el navegador, sin instalación ni cuenta.

### Opción 1. Explorar los casos de Fan

1. En la portada, pulsa **Ver casos de prueba**.
2. Elige uno de los diez fotogramas. Recomendamos **Fan 2-38** para ver un ejemplo **L · Baja**.
3. Alterna RGB y máscara, gira el relieve 3D y abre **Ver tabla X1.1**. La sección **Referencia manual** muestra la etiqueta de Fan y permite revisar el IoU y los errores de medición.

### Opción 2. Analizar los casos peruanos A y B

**[Abrir la carpeta input-prueba](input-prueba)**. A y B son pares RGB + XYZ del conjunto de prueba propio peruano de Causa Asfáltica. Cada par está alineado sobre una cuadrícula de **1730 × 1028**.

| Caso | Imagen RGB | Nube XYZ | Resultado esperado en la demo |
|---|---|---|---|
| [A](input-prueba/A) | [rgb.png](input-prueba/A/rgb.png) | [xyz.mat](input-prueba/A/xyz.mat) | **L · Baja**. Diámetro de 203,46 mm y profundidad de 16,65 mm. |
| [B](input-prueba/B) | [rgb.png](input-prueba/B/rgb.png) | [xyz.mat](input-prueba/B/xyz.mat) | **Fuera de tabla**. Profundidad estimada de 12,09 mm, inferior a 13 mm. |

1. Elige A o B y descarga sus dos archivos desde GitHub con **Download raw file**. Guarda ambos en la misma carpeta. Para cambiar de caso, descarga el otro par completo.
2. Regresa al [visor de Vercel](https://demo-vercel-chi-wheat.vercel.app/) y baja a **Archivos de entrada**. Selecciona `rgb.png` en **Imagen RGB** y `xyz.mat` en **Nube de puntos XYZ**.
3. Pulsa **Analizar bache**. En la primera ejecución, el navegador descarga el modelo y las bibliotecas de análisis. Los archivos de entrada se procesan en el navegador.
4. Revisa la máscara, las medidas y el relieve. En **Ver tabla X1.1** verás la celda de severidad o el motivo por el que la medida queda fuera. A y B se entregan sin máscara manual, por lo que esta vista presenta las estimaciones del modelo.

**Copia local de la interfaz de Vercel.** Desde la raíz del repositorio ejecuta:

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory "Output Final/visor"
```

Abre [127.0.0.1:8765](http://127.0.0.1:8765/) en Chrome. El visor lleva las diez muestras precalculadas y el modelo ONNX. La carga de archivos propios requiere Internet para obtener los runtimes ONNX y Pyodide. Para reproducir la evaluación o usar la API de Python, instala `Modelo/requirements.txt` en un entorno Python 3.11 y usa `scripts/preparar_demo.py` para obtener los pares originales, o `scripts/preparar_demo.py --todos` para preparar los diez.

**Qué automatiza.** La herramienta obtiene el contorno y propone la clase de severidad conforme a ASTM D6433-18. Para una captura de Fan con etiqueta asociada, compara la predicción píxel a píxel con la referencia y muestra su IoU. El área y la profundidad de referencia usan la máscara manual sobre la misma nube, por lo que el error compara las dos estimaciones geométricas.

<details>
<summary>Regenerar el sitio estático</summary>

```sh
.venv/bin/python -m pip install onnx
.venv/bin/python scripts/exportar_onnx.py /tmp/ct122-potholebaf.onnx
.venv/bin/python scripts/integrar_visor_equipo.py "/ruta/ChapaTuBache-CT122-Vercel-bucle" /tmp/ct122-sitio --modelo /tmp/ct122-potholebaf.onnx
```

La carpeta de plantilla es el paquete web del equipo con la portada, la animación, las miniaturas y el catálogo de Fan. El sitio exportado se sirve por HTTP o HTTPS. Vercel aloja los archivos estáticos y el navegador obtiene los runtimes ONNX y Pyodide desde jsDelivr.
</details>

## 3. Uso de IA — criterio C

| Herramienta o modelo | Uso | Dónde corre |
|---|---|---|
| PotholeBAF-Net, arquitectura de Alghamdi y Qasim | Segmentación binaria del bache. Adaptación a 572 × 572 y checkpoint entrenado por Causa Asfáltica | PyTorch en modo local y ONNX Runtime Web en el navegador |
| Codex / ChatGPT de OpenAI | Apoyo para implementar, probar y documentar el prototipo | Durante el desarrollo |

**Flujo automatizado.** El flujo de ejecución es una cadena de visión por computador con revisión humana. PotholeBAF-Net segmenta el RGB. La geometría ajusta un plano al pavimento alrededor del contorno y estima área, diámetro y profundidad a partir de XYZ. Las reglas de ASTM asignan severidad según diámetro y profundidad. La interfaz enseña las entradas y los resultados intermedios para revisarlos. La orquestación por agentes no aplica a este flujo.

**Verificación.** El checkpoint se entrenó con 40 épocas, semilla 42 y batch 2. En la prueba interna de Pothole Videos obtuvo **86,34 % de IoU** y **92,67 % de Dice**. En 67 fotogramas de Fan, la inferencia a escala fija 1× obtuvo **49,00 % de IoU promedio por fotograma**. Para la demo se compararon seis escalas de entrada por fotograma y se eligieron los diez con mayor coincidencia con la etiqueta manual. Sus IoU de **80,54 % a 88,78 %** describen esa selección. La escala se eligió con la misma anotación que se muestra en la comparación. [Métricas internas](resultados/metricas.json) · [Evaluación externa](resultados/fan_escala_1x.json) · [Selección de la demo](resultados/seleccion_demo.json)

**Decisión profesional.** La persona responsable de la inspección confirma el contorno, determina si la captura es apta para medir y valida la severidad antes de incorporarla al inventario. La comparación manual en Fan comprueba la segmentación mediante su etiqueta. La precisión física requiere un contraste con mediciones de campo.

## 4. Viabilidad — criterio D

- **Costo.** La ejecución local tiene un costo incremental de **US$0 en licencias de software y llamadas API** si ya se dispone de un equipo compatible. El levantamiento de datos y el tiempo de revisión tienen costos propios. Un servicio web con inferencia en vivo requiere memoria y cómputo en el servidor.
- **Datos.** RGB en PNG y nube MATLAB con `xyzPoints` de dimensiones H × W × 3, registrada píxel a píxel, en milímetros y con Z de cámara positiva. Un piloto podría obtenerlas de visión estéreo calibrada o reconstrucción 3D validada.
- **Límites.** Sombras, bordes débiles, falta de puntos, errores de registro y cambios de escala pueden afectar el contorno o las medidas. Para pares nuevos se usa escala 0,80×; la selección por IoU está disponible en los diez ejemplos con referencia. Cuando una medida cae fuera de la tabla, el visor enseña la causa. Una profundidad menor a 1 cm se identifica explícitamente y el mínimo tabulado para diámetros de 100 a 750 mm es 13 mm.
- **Piloto.** Primero, levantar un tramo peruano con RGB, nube calibrada y mediciones independientes de campo. Segundo, evaluar detección, error geométrico y concordancia de severidad con un conjunto reservado. Tercero, integrar la salida de baches con el inventario del CAD y contrastar el PCI calculado frente al procedimiento de inspección.

## 5. Componentes reutilizados y licencias

| Componente | Origen y licencia | ¿Existía antes del 5 de diciembre? |
|---|---|---|
| Pothole Videos v2 | Muhammad Ihsan, Agus Harjoko y Muhammad Alfian Amrizal. Videos y máscaras públicas para entrenar y evaluar el modelo. **CC BY 4.0**. La portada del visor usa un fotograma redimensionado y superpone la predicción. [Dataset y licencia](https://doi.org/10.17632/5bwfg4v4cd.2) · [Identificador de la portada](resultados/fuente_portada.txt) | Sí |
| Pothole Detection Datasets de Fan | Capturas públicas de Rui (Ranger) Fan para evaluación RGB + XYZ. El repositorio publica **MIT** para software y documentación. La fuente no presenta una licencia separada para los archivos de datos. El script obtiene los archivos originales desde la fuente de Fan. El visor incluye imágenes WebP y resultados derivados de la selección. [Dataset](https://github.com/ruirangerfan/stereo_pothole_datasets) · [Licencia del repositorio](https://github.com/ruirangerfan/stereo_pothole_datasets/blob/master/LICENSE) | Sí |
| PotholeBAF-Net | Maha Mesfer Alghamdi y Yakoop Qasim. Arquitectura descrita en un artículo **CC BY 4.0**. El código de esta entrega es la implementación de Causa Asfáltica y el checkpoint procede de su entrenamiento. [Artículo y licencia](https://doi.org/10.3390/s26154796) | Sí |
| EfficientNet-B3 y pesos iniciales | Arquitectura de Mingxing Tan y Quoc V. Le. Se inicializó con `IMAGENET1K_V1` de TorchVision, cuyos pesos se atribuyen a Ross Wightman y sus colaboradores. TorchVision publica su código bajo **BSD-3-Clause** y señala que los pesos preentrenados pueden tener términos propios de sus datos. [EfficientNet](https://proceedings.mlr.press/v97/tan19a.html) · [TorchVision y términos de pesos](https://github.com/pytorch/vision) | Sí |
| Dependencias | [PyTorch](https://github.com/pytorch/pytorch/blob/main/LICENSE), [NumPy](https://github.com/numpy/numpy/blob/main/LICENSE.txt) y [SciPy](https://github.com/scipy/scipy/blob/main/LICENSE.txt) bajo **BSD-3-Clause**. [OpenCV](https://github.com/opencv/opencv/blob/4.x/LICENSE) bajo **Apache-2.0**. [Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) bajo **HPND**. [Albumentations 2.0.8](https://albumentations.ai/docs/license/) bajo **MIT**. [Matplotlib](https://matplotlib.org/stable/project/license.html) bajo su licencia basada en la **PSF**. [Python](https://docs.python.org/3/license.html) bajo la **PSF License**. | Sí |
| CAD de tesis, módulo de grietas y base experimental del modelo | Trabajo previo propio de Causa Asfáltica. El CAD para PCI y su flujo de grietas longitudinales y transversales son un proyecto de tesis separado. El código de segmentación, el entrenamiento y la primera versión del visor ya tenían trabajo previo al 5 de diciembre. | Sí |
| Entrega CT-122 | Documentación, empaquetado reproducible y preparación de la demo de Chapa Tu Bache para el hackathon. | No |
| ONNX, ONNX Runtime Web y Pyodide | [ONNX (Apache-2.0)](https://github.com/onnx/onnx/blob/main/LICENSE), [ONNX Runtime Web (MIT)](https://github.com/microsoft/onnxruntime/blob/main/LICENSE) y [Pyodide (MPL-2.0)](https://github.com/pyodide/pyodide/blob/main/LICENSE). Ejecutan la segmentación y el análisis de XYZ dentro del navegador. | Sí |
| Space Grotesk | [Space Grotesk](https://github.com/floriankarsten/space-grotesk), de Florian Karsten y colaboradores. **SIL Open Font License 1.1**. El sitio incluye el aviso de licencia distribuido junto con la fuente. | Sí |

**Créditos adicionales de Fan.** Rui Fan, Umar Ozgunalp, Brett Hosking, Ming Liu e Ioannis Pitas, *Pothole Detection Based on Disparity Transformation and Road Surface Modeling*. Rui Fan, Xiao Ai y Naim Dahnoun, *Road Surface 3D Reconstruction Based on Dense Subpixel Disparity Map Estimation*. [Artículo de detección](https://doi.org/10.1109/TIP.2019.2933750) · [Citas solicitadas por los autores](https://github.com/ruirangerfan/stereo_pothole_datasets)

La regla de severidad se basa en ASTM D6433-18, tabla X1.1 y apartado X1.17.1.2. [Referencia ASTM D6433](https://store.astm.org/standards/d6433)

## 6. Equipo

| Equipo | Rol en la entrega |
|---|---|
| **Causa Asfáltica · CT-122** | Diseño de la propuesta PCI, adaptación y entrenamiento del modelo, geometría 3D, validación y visor |
| [@gabgabogabito](https://github.com/gabgabogabito) | Contacto del repositorio |
| Integrantes | Nombres y roles individuales pendientes de confirmación por el equipo |

## 7. Demo

**Video de hasta 3 minutos** · Enlace pendiente.
<!-- Insertar aquí el enlace al video de demostración. -->
