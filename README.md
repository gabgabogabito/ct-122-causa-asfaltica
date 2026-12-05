<a name="chapa-tu-bache"></a>
<p align="center">
  <img src="docs/banner-chapa-tu-bache.gif" width="1140" alt="Chapa Tu Bache · Causa Asfáltica, CT-122, ConstruThon 2026. Detección de baches y medición 3D para evaluar la severidad del pavimento.">
</p>

<p align="center">
  <a href="https://demo-vercel-chi-wheat.vercel.app/"><strong>Probar el visor ↗</strong></a>
  &nbsp;·&nbsp;
  <a href="input-prueba">Descargar los casos peruanos A y B</a>
</p>

---

## Antes de entregar

- [x] El caso principal se puede ejecutar con los archivos de prueba indicados abajo.
- [x] Enlace público de prueba disponible.
- [x] Confirmar que la cuenta de AECODE indicada en el correo tenga acceso al repositorio privado.
- [x] La entrega usa datos públicos y funciona sin claves.
- [x] IA, datos, componentes reutilizados y trabajo previo declarados.
- [x] Enviar el formulario de entrega con el enlace a este repositorio.

## 1. Problema e impacto — criterio A

Para decidir dónde intervenir, los equipos de conservación necesitan registrar **dónde está cada bache, cuánto mide y qué tan profundo es**. El **Índice de Condición del Pavimento (PCI)** resume la condición superficial de una unidad de muestra a partir de su inventario de deterioros. Para los baches, la tabla X1.1 de ASTM D6433-18 combina el **diámetro medio** y la **profundidad máxima**. Un bache de 300 mm de diámetro, por ejemplo, pasa de severidad baja a media al cruzar de 25 a 26 mm de profundidad. La evaluación manual requiere personal entrenado y puede variar entre evaluadores. [ASTM D6433-18, tabla X1.1](https://store.astm.org/d6433-18.html) · [Qureshi et al. (2023), Automation in Construction](https://doi.org/10.1016/j.autcon.2023.104945)

### El problema en las vías peruanas

A diciembre de 2024, el Sistema Nacional de Carreteras tenía **175 853 km de vías existentes**, de los cuales **34 007 km** estaban pavimentados. En el indicador del MEF, el **41,5 % de la red vial nacional definitiva pavimentada no concesionada** estaba en buen estado. En los **83,861 km de tramos evaluados de la PE-3ND**, se reportó **28,79 % en estado pésimo y 68,14 % en estado malo**. En Lima y Callao, la Defensoría del Pueblo reportó baches y grietas en **35 de 49 puntos críticos** supervisados para su informe de 2019. Cada cifra corresponde a la red o a los tramos que evaluó su fuente. [MTC, Anuario Estadístico 2024](https://spwgm.proviasnac.gob.pe/WebMap/Content/Files/Resumen_%20AE_2024.pdf#page=3) · [MEF, indicador de condición vial, p. 90](https://www.mef.gob.pe/contenidos/presu_publ/sectr_publ/proy_2026/EM_PL_Presupuesto_SP_2026.pdf#page=90) · [MTC, R.M. 455-2025-MTC/01.02](https://busquedas.elperuano.pe/api/visor_html/2416939-1) · [Defensoría del Pueblo, informe de 2019, p. 17](https://www.defensoria.gob.pe/wp-content/uploads/2019/03/Informe-de-adjunt%C3%ADa-N-001-2019-DPAMASPPI.SP_.pdf#page=17)

![Superficie pavimentada por jerarquía vial y resultados de evaluaciones específicas de condición en el Perú. Cada barra indica el conjunto de vías al que corresponde.](docs/evidencia/red-vial-peru.png)

### El deterioro del pavimento es no lineal

El pavimento puede perder poca condición al comienzo y degradarse más rápido conforme se acumula el daño. El tránsito somete la estructura a cargas repetidas. Si el agua entra por las fisuras, puede debilitar las capas de apoyo y favorecer el avance del agrietamiento y la formación de baches. El MTC incluye el sellado de grietas para limitar esa infiltración y retardar el deterioro. El ritmo depende del tránsito, el drenaje, los materiales y el estado de cada vía. [MTC, Manual de Carreteras, sección 401](https://portal.mtc.gob.pe/transportes/caminos/normas_carreteras/MTC%20NORMAS/ARCH_PDF/MAN_9%20MCV-2014_2016.pdf#page=288) · [FHWA, capítulo 1, figuras 8 y 10](https://www.fhwa.dot.gov/publications/research/infrastructure/pavements/13038/011.cfm)

![Curva cualitativa que desciende suavemente al inicio y cae más rápido al final. Ubica la preservación, la rehabilitación y la reconstrucción a lo largo de ese deterioro.](docs/deterioro-pavimento.png)

*Curva ilustrativa de elaboración propia. Los puntos ilustran intervenciones posibles. Su elección requiere evaluar el tramo.*

**Cuánto puede costar postergar.** Si el daño alcanza capas inferiores, una intervención de conservación superficial puede dar paso a rehabilitación o reconstrucción. El Banco Mundial señala que, cuando el deterioro lleva a la falla completa del tramo, reconstruir puede costar en promedio **tres veces o más** que mantener. La misma nota identifica costos indirectos para los usuarios, como mayor consumo de combustible y reparaciones de vehículos. La cifra corresponde a la referencia internacional y sirve para explicar el mecanismo de sobrecosto. Para presupuestar un tramo en Lima se necesitan sus cantidades de obra y precios unitarios. [Burningham y Stankevich (2005), Banco Mundial, §1.2–1.3](https://documents1.worldbank.org/curated/en/971161468314094302/pdf/339250rev.pdf#page=1)

### Cómo se mide un bache en campo

1. **Ubicar el deterioro y medir su abertura.** El inspector identifica el borde y registra las dimensiones en planta para estimar el diámetro medio.
2. **Tomar la profundidad.** Se apoya una regla rígida sobre el pavimento a ambos lados de la abertura. Con una regla graduada o cinta se mide desde la cara inferior de la regla rígida hasta el fondo en varios puntos y se registra la lectura máxima.
3. **Registrar la severidad.** Se anotan la ubicación, las dimensiones y la profundidad máxima. Con el diámetro medio y esa profundidad se consulta la tabla X1.1. [Intact Public Entities, procedimiento de medición en campo, p. 3](https://www.intactpublicentities.ca/storage/media/files/COE/Risk_Management_Considerations/Risk_Management_Considerations_for_Potholes_0525.pdf#page=3) · [ASTM D6433-18, tabla X1.1](https://store.astm.org/d6433-18.html)

![Ingeniero agachado en la calzada que señala un deterioro visible junto a una junta.](docs/evidencia/inspeccion-ingeniero.jpg)

*Inspección visual a ras de la calzada. El ingeniero señala el deterioro junto a una junta para examinarlo de cerca.*

### Tiempo en calzada y exposición del inspector

En los casos documentados por Lane y Cheng en California, el mapeo manual de una sección podía tomar **una hora o más** y requería cierre de carril y control de tránsito. El vuelo se completaba en **menos de 10 minutos**. Ese intervalo mide la captura aérea. Preparar el levantamiento, reconstruir la geometría y revisar los resultados añade tiempo. [Lane y Cheng (2023), Mineta Transportation Institute](https://rosap.ntl.bts.gov/view/dot/67845/dot_67845_DS1.pdf#page=2)

Como referencia del riesgo de trabajar cerca de vehículos, NIOSH registró **1 462 muertes laborales en obras viales de EE. UU. entre 2011 y 2022**. En **650 casos (44 %)** el trabajador fue atropellado por un vehículo en la zona de trabajo. La cifra abarca a todo el personal de obras viales de ese país. [NIOSH (2024), datos del BLS](https://www.cdc.gov/niosh/bulletin/2024/struck-by.html)

![NIOSH registró 1 462 muertes laborales en obras viales de Estados Unidos entre 2011 y 2022. De ellas, 650 involucraron un atropello en la zona de trabajo.](docs/evidencia/riesgo-zonas-trabajo.png)

### Validación de la necesidad con Gestión y Desarrollo Vial Perú

<p align="center">
  <img src="docs/evidencia/logo-gdv.png" width="235" alt="Logo de Gestión y Desarrollo Vial Perú (GDV).">
</p>

Para **Gestión y Desarrollo Vial Perú (GDV)**, la prioridad es poder **volver al lugar exacto de cada deterioro** y repetir la medición con los mismos parámetros. En el levantamiento de sus necesidades, GDV señaló dificultades de georreferenciación con sus equipos de auscultación y planteó tres objetivos para su operación.

- **Ubicar cada bache.** Asociar el registro con la posición GPS y la distancia recorrida, de modo que el equipo pueda localizarlo de nuevo para inspección o reparación.
- **Estandarizar la captura.** Mantener fija la distancia entre la cámara y el pavimento y orientar la cámara perpendicularmente a la calzada. GDV propuso combinar GPS y odómetro y usar unidades de inspección de **4 × 50 m**.
- **Registrar el bache con evidencia visual y medidas comparables.** Conservar la imagen y el contorno del deterioro, y reportar el área, el diámetro medio, la profundidad máxima y la severidad para que el inspector pueda revisar el registro.

<p align="center">
  <img src="docs/evidencia/medicion-regla-campo.png" width="460" alt="El ingeniero Jhon Peña Loza y Alex Salhua durante la medición de un bache con regla y cinta en la calzada.">
</p>
<p align="center">
  <em>El ingeniero Jhon Peña Loza y Alex Salhua durante una medición de campo. La regla recta sirve de referencia para medir la profundidad respecto a la superficie de la calzada.</em>
</p>

La demo ya usa el par **RGB + XYZ alineado y calibrado en milímetros** para entregar el contorno y medidas con un criterio común. Asociar cada detección con coordenadas GPS y con su posición a lo largo del tramo queda para el piloto de campo.

**Qué aporta Chapa Tu Bache.** La demo delimita el bache con una máscara sobre la foto RGB y usa los puntos XYZ de la misma captura para medirlo respecto al pavimento circundante y proponer una severidad que el inspector puede verificar. Fan et al. documentan cómo la geometría estéreo permite identificar depresiones respecto a un modelo de la superficie vial. [Fan et al. (2020), IEEE Transactions on Image Processing](https://doi.org/10.1109/TIP.2019.2933750)

**Usuarios.** Inspectores viales, equipos de conservación municipal e ingenieros que preparan levantamientos de PCI.

**Qué cambia.** Con una captura RGB y su nube XYZ, el inspector recibe un contorno propuesto, área, diámetro medio, profundidad máxima observada y una propuesta de severidad ASTM. Puede girar la nube 360°, revisar el contorno sobre la fotografía y decidir si acepta la lectura o si requiere volver al campo.

## 2. Cómo probar la solución — criterio B

**[Abrir Chapa Tu Bache en Vercel](https://demo-vercel-chi-wheat.vercel.app/)**. La demo abre en el navegador, sin instalación ni cuenta.

### Opción 1. Explorar los casos de Fan

1. En la portada, pulsa **Ver casos de prueba**.
2. Elige uno de los diez fotogramas. Recomendamos **Fan 2-38** para ver un ejemplo **L · Baja**.
3. Alterna RGB y máscara, gira el relieve 3D y abre **Ver tabla X1.1**. La sección **Referencia manual** muestra la etiqueta de Fan y permite revisar el IoU y los errores de medición.

### Opción 2. Analizar los casos peruanos A y B

**[Abrir la carpeta input-prueba](input-prueba)**. A y B son pares RGB + XYZ del conjunto de prueba propio de los Pantanos de Villa, Chorrillos de Causa Asfáltica. Cada par está alineado sobre una cuadrícula de **1730 × 1028**.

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

**Qué automatiza.** La herramienta obtiene el contorno y propone la clase de severidad conforme a ASTM D6433-18. Para una captura de prueba con etiqueta asociada, compara la predicción píxel a píxel con la referencia y muestra su IoU. El área y la profundidad de referencia usan la máscara manual sobre la misma nube, por lo que el error compara las dos estimaciones geométricas.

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

### Arquitectura de segmentación

La **segmentación** asigna a cada píxel una probabilidad de pertenecer a un bache. Así obtenemos un contorno y podemos asociarlo con puntos XYZ de la misma zona. La figura muestra la arquitectura publicada de PotholeBAF-Net. [Alghamdi y Qasim (2026), sección 3.5](https://doi.org/10.3390/s26154796)

![Figura 3 original. El RGB pasa por EfficientNet-B3 y un puente Transformer. El decodificador BAF recupera información de los bordes y la etapa final produce una máscara por píxel.](docs/potholebaf-net-figura-3.png)

*Figura 3 de Maha Mesfer Alghamdi y Yakoop Qasim, Sensors, 26(15), 4796 (2026). Imagen original de la editorial, reproducida sin cambios bajo CC BY 4.0.* [Figura original](https://mdpi-res.com/sensors/sensors-26-04796/article_deploy/html/images/sensors-26-04796-g003.png) · [Licencia CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

1. **Codificador EfficientNet-B3.** Lee la foto y extrae señales a distintas escalas. Las primeras capas conservan detalles de textura y borde. Las capas profundas resumen regiones más grandes.
2. **Puente Transformer.** Relaciona regiones distantes en la representación más pequeña de la imagen. Ese contexto ayuda a interpretar partes de una misma zona dañada.
3. **Decodificador BAF.** Recupera resolución por etapas. Combina el contexto del Transformer con los detalles que llegan por las conexiones S1–S4 y usa información de borde para delimitar el bache.
4. **Refinamiento de borde.** Ajusta el contorno y produce una probabilidad por píxel. Un umbral convierte esas probabilidades en una máscara de bache.

La figura muestra la entrada de **384 × 384 px** del paper. Nuestra implementación usa un lienzo de **572 × 572 px** y devuelve la máscara a la cuadrícula del RGB original. El modelo recibe los tres canales de la foto. El XYZ se usa después, en la medición física.

### Del archivo a la severidad, paso a paso

1. **Cargar un par alineado.** El RGB muestra cómo se ve el pavimento. La nube XYZ guarda tres coordenadas para los puntos válidos del mismo fotograma, en milímetros.
2. **Dibujar el bache.** El visor ajusta la foto para el modelo. PotholeBAF-Net genera una máscara y el visor la devuelve al tamaño original para encontrar los puntos XYZ correspondientes.
3. **Medir la depresión.** A partir de los puntos alrededor del bache, el sistema estima el plano del pavimento circundante. En ese plano calcula el área proyectada y el diámetro medio. La profundidad máxima es la mayor separación observada por debajo del plano entre los puntos válidos de la máscara.
4. **Consultar la tabla ASTM.** El visor cruza diámetro medio y profundidad máxima. Por ejemplo, **A** mide **203,46 mm** de diámetro y **16,65 mm** de profundidad y clasifica **L · Baja**. **B** queda fuera de la tabla por sus **12,09 mm** de profundidad. [Casos peruanos A y B](#opción-2-analizar-los-casos-peruanos-a-y-b)
5. **Revisar antes de inventariar.** El inspector puede comprobar la máscara sobre la foto, girar la nube y revisar la severidad sugerida. Si hay etiqueta manual, el IoU muestra qué fracción de la unión de ambas máscaras comparten. Para calcular el PCI de una unidad se necesita además revisar el inventario completo de deterioros, severidades y cantidades.

**Verificación.** El checkpoint se entrenó con 40 épocas, semilla 42 y batch 2. En la prueba interna de Pothole Videos obtuvo **86,34 % de IoU** y **92,67 % de Dice**. Para la demo se compararon seis escalas de entrada por fotograma y se eligieron los diez con mayor coincidencia con la etiqueta manual. Sus IoU de **80,54 % a 88,78 %** describen esa selección. La escala se eligió con la misma anotación que se muestra en la comparación. [Métricas internas](resultados/metricas.json) · [Evaluación externa](resultados/fan_escala_1x.json) · [Selección de la demo](resultados/seleccion_demo.json)

**Decisión profesional.** La persona responsable de la inspección confirma el contorno, determina si la captura es apta para medir y valida la severidad antes de incorporarla al inventario. La comparación manual de prueba (dataset de Fan) comprueba la segmentación mediante su etiqueta. La precisión física requiere un contraste con mediciones de campo.

## 4. Viabilidad — criterio D

- **Costo.** La ejecución local tiene un costo incremental de **US$0 en licencias de software y llamadas API** si ya se dispone de un equipo compatible. El levantamiento de datos y el tiempo de revisión tienen costos propios. Un servicio web con inferencia en vivo requiere memoria y cómputo en el servidor.
- **Datos.** RGB en PNG y nube MATLAB con `xyzPoints` de dimensiones H × W × 3, registrada píxel a píxel, en milímetros y con Z de cámara positiva. Un piloto podría obtenerlas de visión estéreo calibrada o reconstrucción 3D validada.
- **Límites.** Sombras, bordes débiles, falta de puntos, errores de registro y cambios de escala pueden afectar el contorno o las medidas. Para pares nuevos se usa escala 0,80×; la selección por IoU está disponible en los diez ejemplos con referencia. Cuando una medida cae fuera de la tabla, el visor enseña la causa. Una profundidad menor a 1 cm se identifica explícitamente y el mínimo tabulado para diámetros de 100 a 750 mm es 13 mm.
- **Piloto.** Primero, levantar un tramo peruano con RGB, nube calibrada y mediciones independientes de campo. Segundo, evaluar detección, error geométrico y concordancia de severidad con un conjunto reservado. Tercero, contrastar las mediciones y la severidad con la ficha de inspección y evaluar cómo incorporar esos registros a un inventario PCI.

## 5. Componentes reutilizados y licencias

| Componente | Origen y licencia | ¿Existía antes del 5 de diciembre? |
|---|---|---|
| Pothole Videos v2 | Muhammad Ihsan, Agus Harjoko y Muhammad Alfian Amrizal. Videos y máscaras públicas para entrenar y evaluar el modelo. **CC BY 4.0**. La portada del visor usa un fotograma redimensionado y superpone la predicción. [Dataset y licencia](https://doi.org/10.17632/5bwfg4v4cd.2) · [Identificador de la portada](resultados/fuente_portada.txt) | Sí |
| Pothole Detection Datasets de Fan | Capturas públicas de Rui (Ranger) Fan para evaluación RGB + XYZ. El repositorio publica **MIT** para software y documentación. La fuente no presenta una licencia separada para los archivos de datos. El script obtiene los archivos originales desde la fuente de Fan. El visor incluye imágenes WebP y resultados derivados de la selección. [Dataset](https://github.com/ruirangerfan/stereo_pothole_datasets) · [Licencia del repositorio](https://github.com/ruirangerfan/stereo_pothole_datasets/blob/master/LICENSE) | Sí |
| PotholeBAF-Net | Maha Mesfer Alghamdi y Yakoop Qasim. Arquitectura descrita en un artículo **CC BY 4.0**. El código de esta entrega es la implementación de Causa Asfáltica y el checkpoint procede de su entrenamiento. [Artículo y licencia](https://doi.org/10.3390/s26154796) | Sí |
| EfficientNet-B3 y pesos iniciales | Arquitectura de Mingxing Tan y Quoc V. Le. Se inicializó con `IMAGENET1K_V1` de TorchVision, cuyos pesos se atribuyen a Ross Wightman y sus colaboradores. TorchVision publica su código bajo **BSD-3-Clause** y señala que los pesos preentrenados pueden tener términos propios de sus datos. [EfficientNet](https://proceedings.mlr.press/v97/tan19a.html) · [TorchVision y términos de pesos](https://github.com/pytorch/vision) | Sí |
| Dependencias | [PyTorch](https://github.com/pytorch/pytorch/blob/main/LICENSE), [NumPy](https://github.com/numpy/numpy/blob/main/LICENSE.txt) y [SciPy](https://github.com/scipy/scipy/blob/main/LICENSE.txt) bajo **BSD-3-Clause**. [OpenCV](https://github.com/opencv/opencv/blob/4.x/LICENSE) bajo **Apache-2.0**. [Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) bajo **HPND**. [Albumentations 2.0.8](https://albumentations.ai/docs/license/) bajo **MIT**. [Matplotlib](https://matplotlib.org/stable/project/license.html) bajo su licencia basada en la **PSF**. [Python](https://docs.python.org/3/license.html) bajo la **PSF License**. | Sí |
| Base experimental de Chapa Tu Bache | Trabajo previo propio de Causa Asfáltica en el código de segmentación, el entrenamiento y la primera versión del visor. | No |
| Entrega CT-122 | Documentación, empaquetado reproducible y preparación de la demo de Chapa Tu Bache para el hackathon. | No |
| ONNX, ONNX Runtime Web y Pyodide | [ONNX (Apache-2.0)](https://github.com/onnx/onnx/blob/main/LICENSE), [ONNX Runtime Web (MIT)](https://github.com/microsoft/onnxruntime/blob/main/LICENSE) y [Pyodide (MPL-2.0)](https://github.com/pyodide/pyodide/blob/main/LICENSE). Ejecutan la segmentación y el análisis de XYZ dentro del navegador. | Sí |
| Space Grotesk | [Space Grotesk](https://github.com/floriankarsten/space-grotesk), de Florian Karsten y colaboradores. **SIL Open Font License 1.1**. El sitio incluye el aviso de licencia distribuido junto con la fuente. | Sí |

**Créditos adicionales de Fan.** Rui Fan, Umar Ozgunalp, Brett Hosking, Ming Liu e Ioannis Pitas, *Pothole Detection Based on Disparity Transformation and Road Surface Modeling*. Rui Fan, Xiao Ai y Naim Dahnoun, *Road Surface 3D Reconstruction Based on Dense Subpixel Disparity Map Estimation*. [Artículo de detección](https://doi.org/10.1109/TIP.2019.2933750) · [Citas solicitadas por los autores](https://github.com/ruirangerfan/stereo_pothole_datasets)

La regla de severidad se basa en ASTM D6433-18, tabla X1.1 y apartado X1.17.1.2. [Referencia ASTM D6433](https://store.astm.org/standards/d6433)

## 6. Equipo

**Causa Asfáltica · CT-122**

| Integrante | Aporte a Chapa Tu Bache |
|---|---|
| **Christian Perez** | **Documentación y fotogrametría.** Organiza las fuentes y explica el método para que se pueda seguir desde la inspección en campo hasta la lectura de los resultados. También maneja las herramientas fotogramétricas para trabajar con las imágenes y la geometría del pavimento. |
| **Gabriel Muñoz** | **Entrenamiento del modelo.** Entrena y ajusta el modelo de segmentación que delimita el bache píxel a píxel. El contorno que genera sirve de base para medir el deterioro en 3D. |
| **Alex Salhua** | **Preparación de los casos de prueba peruanos.** Organiza los pares de fotografía RGB y nube XYZ de los casos A y B, de modo que cualquiera pueda cargarlos en el visor y explorar la medición y la severidad estimadas. |
| **Yoshua Silvera** | **Despliegue del prototipo web.** Publica el visor en Vercel y deja disponible la demo para que el jurado pueda probar los ejemplos y cargar sus propios archivos desde el navegador. |

**Contacto del repositorio** · [@gabgabogabito](https://github.com/gabgabogabito)

## 7. Demo

**https://drive.google.com/drive/folders/1_0XxTgRcSKiXpc864_LdbkHqsH6f1bz3?usp=drive_link
<!-- Insertar aquí el enlace al video de demostración. -->
