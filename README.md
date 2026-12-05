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

**En pocas palabras.** Un bache es un hueco en forma de tazón que aparece cuando el pavimento se rompe y pierde material. Casi nunca nace grande. Empieza como una fisura por la que entra agua, se agranda con el paso de los vehículos y termina dañando autos, provocando caídas de motociclistas y exigiendo reparaciones cada vez más caras. Para decidir qué reparar primero, un equipo de conservación necesita saber **dónde está cada bache, cuánto mide y qué tan profundo es**. Hoy esa medición se hace casi siempre a pie, con regla y cinta, agachado sobre la calzada, junto al tránsito y bajo el sol. Es lenta, depende del criterio de cada evaluador y expone a quien mide.

**Cómo lo evalúa la norma.** El **Índice de Condición del Pavimento (PCI)** es una nota de 0 a 100 que resume el estado superficial de un tramo a partir del inventario de sus deterioros. Para los baches, la tabla X1.1 de ASTM D6433-18 asigna una severidad baja (`L`), media (`M`) o alta (`H`) combinando dos medidas: el **diámetro medio** y la **profundidad máxima**. Por ejemplo, un bache de 300 mm de diámetro es `L` si su profundidad máxima está entre 13 y 25 mm, y pasa a `M` si supera los 25 mm. Un error de pocos milímetros cambia la severidad y, con ella, el PCI y la prioridad de reparación. Por eso una foto no basta: hay que medir en tres dimensiones. Usamos la edición D6433-18, la que aplicó la tesis del equipo; la vigente es D6433-24. Qureshi et al. documentan que la evaluación manual consume tiempo, requiere personal entrenado y puede variar entre evaluadores. [ASTM D6433-18, tabla X1.1](https://store.astm.org/d6433-18.html) · [Qureshi et al. (2023), Automation in Construction](https://doi.org/10.1016/j.autcon.2023.104945)

| Profundidad máxima | Diámetro 100–200 mm | 200–450 mm | 450–750 mm |
|---|---|---|---|
| 13 a ≤ 25 mm | L | L | M |
| > 25 a ≤ 50 mm | L | M | H |
| > 50 mm | M | M | H |

*Matriz de severidad de ASTM D6433-18, tabla X1.1. Para diámetros mayores de 750 mm, el apartado X1.17.1.2 asigna `M` hasta 25 mm de profundidad y `H` por encima. Diámetros menores de 100 mm o profundidades menores de 13 mm quedan fuera de la matriz.*

### Por qué un bache es más que un hueco: el deterioro es no lineal

El pavimento puede perder poca condición al comienzo y degradarse más rápido conforme se acumula el daño. El tránsito somete la estructura a cargas repetidas. Si el agua entra por las fisuras, puede debilitar las capas de apoyo y favorecer el avance del agrietamiento y la formación de baches. El MTC incluye el sellado de grietas para limitar esa infiltración y retardar el deterioro. El Banco Interamericano de Desarrollo (BID) resume el mismo mecanismo: la infraestructura «se deteriora de una manera no lineal» y escatimar en mantenimiento acelera la necesidad de intervenir después. El mismo informe advierte que los baches dañan los vehículos y aumentan la probabilidad de accidentes. El ritmo depende del tránsito, el drenaje, los materiales y el estado de cada vía. [MTC, Manual de Carreteras, sección 401](https://portal.mtc.gob.pe/transportes/caminos/normas_carreteras/MTC%20NORMAS/ARCH_PDF/MAN_9%20MCV-2014_2016.pdf#page=288) · [FHWA, capítulo 1, figuras 8 y 10](https://www.fhwa.dot.gov/publications/research/infrastructure/pavements/13038/011.cfm) · [Cavallo, Powell y Serebrisky (eds.), BID (2020), cap. 2, pp. 43–44](https://siip.produccion.gob.bo/noticias/files/2021-d2164-estructur.pdf#page=75)

![Curva cualitativa que desciende suavemente al inicio y cae más rápido al final. Ubica la preservación, la rehabilitación y la reconstrucción a lo largo de ese deterioro.](docs/deterioro-pavimento.png)

*Curva ilustrativa de elaboración propia. Los puntos ilustran intervenciones posibles. Su elección requiere evaluar el tramo.*

**Cuánto puede costar postergar.** Si el daño alcanza capas inferiores, una intervención de conservación superficial puede dar paso a rehabilitación o reconstrucción. El Banco Mundial señala que, cuando el deterioro lleva a la falla completa del tramo, reconstruir puede costar en promedio **tres veces o más** que mantener. La misma nota identifica costos indirectos para los usuarios, como mayor consumo de combustible y reparaciones de vehículos. La cifra corresponde a la referencia internacional y sirve para explicar el mecanismo de sobrecosto. Para presupuestar un tramo en Lima se necesitan sus cantidades de obra y precios unitarios. [Burningham y Stankevich (2005), Banco Mundial, §1.2–1.3](https://documents1.worldbank.org/curated/en/971161468314094302/pdf/339250rev.pdf#page=1)

### La dimensión del problema en el Perú y el mundo

**La red vial.** A diciembre de 2024, el mismo corte que usa Provías Nacional, el Sistema Nacional de Carreteras sumaba **175 853 km**, de los cuales **34 007 km** estaban pavimentados. La red nacional está pavimentada en su mayor parte, pero la departamental y la vecinal, que conectan a la mayoría de centros poblados, siguen mayormente sin pavimentar. Pavimentar no basta: al cierre de 2024, solo el **41,5 %** de la red vial nacional pavimentada no concesionada estaba en **buen estado**. En la ruta PE-3ND, el MTC evaluó 83,861 km de tramos discontinuos y encontró **28,79 % en estado pésimo y 68,14 % en estado malo** (96,93 % en conjunto). En Lima y Callao, la Defensoría del Pueblo supervisó 49 puntos críticos y halló **35 con pistas en mal estado**, porque presentaban «baches y grietas». [MTC/OGPP, red vial según superficie de rodadura (XLSX)](https://www.gob.pe/institucion/mtc/informes-publicaciones/344790-estadistica-infraestructura-de-transportes-infraestructura-vial) · [Provías Nacional, Informe N.° 2180-2025-MTC/20.4, p. 4](https://cdn.www.gob.pe/uploads/document/file/8121721/3600707-ficha-de-implementacion-aei01-01-pvn-con-memo-e-informe-de-aprobacion-2024-ii.pdf#page=4) · [MTC, R.M. 455-2025-MTC/01.02](https://busquedas.elperuano.pe/api/visor_html/2416939-1) · [Defensoría del Pueblo, Informe de Adjuntía N.° 001-2019-DP/AMASPPI.SP, p. 17](https://www.defensoria.gob.pe/wp-content/uploads/2019/03/Informe-de-adjunt%C3%ADa-N-001-2019-DPAMASPPI.SP_.pdf#page=17)

![Dos paneles. A la izquierda, el porcentaje pavimentado por red en diciembre de 2024: nacional 83,1 %, departamental 25,2 % y vecinal 3,4 %. A la derecha, tres barras independientes: ruta PE-3ND con 28,79 % pésimo, 68,14 % malo y 3,07 % regular; red nacional pavimentada no concesionada con 41,5 % en buen estado; y 35 de 49 puntos críticos de Lima y Callao en mal estado.](docs/evidencia/red-vial-peru.png)

*Gráfico de elaboración propia con cifras textuales de cada fuente. Los porcentajes de pavimentación se calcularon a partir de los kilómetros publicados por el MTC. Cada barra tiene su propio universo y no deben compararse entre sí. Código: [`docs/evidencia/generar_graficos.py`](docs/evidencia/generar_graficos.py).*

**El costo para quien circula.** En EE. UU., la Asociación Automovilística Estadounidense (AAA) estimó que los baches costaron a los conductores **26 500 millones de dólares en reparaciones solo en 2021**, con un costo medio cercano a **600 dólares por reparación**. En el Reino Unido, el Royal Automobile Club (RAC) atendió **25 758** averías por baches en los 12 meses hasta septiembre de 2025, un 11 % más que las **23 147** del año anterior. La encuesta ALARM 2026 estima en **18 620 millones de libras** el atraso acumulado de reparaciones de calzadas locales en Inglaterra y Gales. En Lima no encontramos una estadística oficial reciente del costo para conductores. Una nota de *El Comercio* de 2014 recogía estimaciones de mecánicos de **S/ 800 al año o más**, una cifra antigua que solo ilustra el orden de magnitud. [AAA (2022)](https://newsroom.aaa.com/2022/03/aaa-potholes-pack-a-punch-as-drivers-pay-26-5-billion-in-related-vehicle-repairs/) · [RAC (2025)](https://media.rac.co.uk/pothole-related-breakdowns-up-by-a-quarter-in-just-12-months) · [Asphalt Industry Alliance, ALARM 2026](https://www.asphaltuk.org/wp-content/uploads/ALARM-Survey-2026-Press-Release.pdf) · [El Comercio (2014)](https://elcomercio.pe/lima/choferes-gastan-s-800-reparar-autos-pistas-rotas-343435-noticia/)

**El costo humano: casos documentados.** Las notas de prensa y las investigaciones judiciales muestran cómo un bache puede contribuir a un siniestro, sobre todo en motocicleta. En casi todos los casos el bache aparece **junto con otros factores**, y la fuente lo atribuye a testigos o a una investigación en curso. Lo citamos con esa misma cautela.

| Lugar y fecha | Hecho documentado | Qué dice la fuente sobre la causa | Fuente |
|---|---|---|---|
| Comas, Lima · mar. 2022 | Un motociclista murió arrollado por un bus alimentador del Metropolitano en la Av. Revolución. | La nota relata que maniobró para esquivar un bache; un testigo menciona los baches de la pista. Los vecinos culpan al mal estado de la vía. | [Diario Correo](https://diariocorreo.pe/edicion/lima/comas-motociclista-fallecio-tras-ser-arrollado-por-bus-alimentador-del-metropolitano-rmmn-noticia/) |
| El Agustino, SJL y Rímac, Lima · dic. 2025 | Pistas destruidas en varias calles; en La Cantuta, los huecos han provocado caídas de motociclistas y tricicleros. | Reportaje vecinal, sin cifras oficiales. | [Panamericana, 24 Horas](https://panamericana.pe/24horas/locales/462233-pistas-destruidas-bermas-invadidas-basura-tres-distritos-lima) |
| Lima Norte · sep. 2024 | La Defensoría constató deterioro en las avenidas Canta Callao, Metropolitana, Gerardo Unger y Universitaria. | Supervisión oficial: «desniveles» que se han ido profundizando. | [Diario Correo](https://diariocorreo.pe/edicion/lima/lima-norte-vias-metropolitanas-estan-abandonadas-rafael-lopez-aliaga-defensoria-del-pueblo-noticia/) |
| Stoke-on-Trent, Reino Unido · mar. 2026 | La investigación judicial por la muerte de un motociclista concluyó que el bache contribuyó a su muerte. | Contribuyó junto con la velocidad y un adelantamiento. El bache se reparó 13 días después del choque. | [Highways News](https://highways-news.com/?p=51947) |
| Ciudad de México · nov. 2026 | Un motociclista murió y su hijo quedó hospitalizado; los vecinos habían reportado el bache cinco meses antes. | La Fiscalía investiga. El medio también reporta que perdió el control al rebasar por la derecha. | [N+](https://www.nmas.com.mx/ciudad-de-mexico/seguridad/accidentes/historia-del-motociclista-que-cae-a-bache-y-muere-en-cdmx-se-suma-a-otras-tragedias/) |

**Una advertencia necesaria.** En el informe de 2019 de la Defensoría, se atribuye a factores viales y del entorno (pista en mal estado, señalización defectuosa y factor ambiental) el **2,58 %** de los accidentes registrados en los últimos 20 años. Un bache rara vez es la única causa de un siniestro. Su peso está en que eleva el riesgo de forma evitable, daña vehículos y, si se repara tarde, encarece la intervención. [Defensoría del Pueblo (2019), p. 12](https://www.defensoria.gob.pe/wp-content/uploads/2019/03/Informe-de-adjunt%C3%ADa-N-001-2019-DPAMASPPI.SP_.pdf#page=12)

### El riesgo invisible para quien inspecciona

Medir un bache a mano significa caminar hasta él, colocar una regla recta sobre el hueco, tomar varias lecturas de profundidad y anotar. El protocolo de Intact Public Entities lo describe así y pide usar siempre control de tránsito. Esa rutina combina tres exposiciones. [Intact Public Entities (2025), pp. 3–4](https://www.intactpublicentities.ca/storage/media/files/COE/Risk_Management_Considerations/Risk_Management_Considerations_for_Potholes_0525.pdf#page=3)

1. **Tránsito.** La Administración Federal de Carreteras de EE. UU. (FHWA) señala el contacto con vehículos, objetos y equipos de obra como la principal causa de lesiones y muertes en el trabajo vial. Con datos de la Oficina de Estadísticas Laborales (BLS), el Instituto Nacional para la Seguridad y Salud Ocupacional de EE. UU. (NIOSH) contó **1 462 muertes laborales en obras viales de EE. UU. entre 2011 y 2022**, y **650 (44 %)** fueron trabajadores atropellados por un vehículo en la zona de obra. Solo en 2022 murieron **105 trabajadores a pie** en zonas de obra. Son datos de todos los trabajadores viales de EE. UU. No existe una estadística equivalente publicada para inspectores de pavimento en el Perú. [FHWA, Worker Safety](https://ops.fhwa.dot.gov/wz/workersafety/) · [NIOSH (2024)](https://www.cdc.gov/niosh/bulletin/2024/struck-by.html) · [NIOSH, Highway Work Zone Safety](https://www.cdc.gov/niosh/motor-vehicle/highway/index.html)
2. **Calor y sol.** NIOSH registra **285 muertes por calor en la construcción de EE. UU. entre 1992 y 2016**, más de un tercio de todas las muertes laborales por calor del país, y menciona expresamente el trabajo bajo sol directo en carreteras. En un estudio piloto en Arizona, la EPA midió en el asfalto convencional temperaturas superficiales de hasta **152 °F (unos 67 °C)** al mediodía. NIOSH recuerda que la radiación UV afecta a quienes trabajan al aire libre incluso en días nublados, como los de Lima. [NIOSH (2020)](https://www.cdc.gov/niosh/bulletin/2020/heat-stress-construction.html) · [EPA, Cool Pavements](https://www.epa.gov/heatislands/using-cool-pavements-reduce-heat-islands) · [NIOSH, Sun Exposure](https://www.cdc.gov/niosh/outdoor-workers/about/sun-exposure.html)
3. **Postura.** Medir a ras del suelo obliga a agacharse, arrodillarse y mantener el cuello y el tronco flexionados. No encontramos estudios específicos sobre inspectores de baches, así que citamos las tareas biomecánicas equivalentes. En una cohorte de 861 trabajadores seguida tres años, flexionar el tronco 60° o más durante más del 5 % de la jornada se asoció a un riesgo relativo de lumbalgia de **1,5** (IC 95 % 1,0–2,1). Un metaanálisis encontró que cada **5 000 horas acumuladas** de trabajo arrodillado o en cuclillas elevan el riesgo de artrosis de rodilla (OR **1,26**; IC 95 % 1,17–1,35). Para la flexión de cuello, una cohorte de 1 334 trabajadores solo halló una **tendencia** no significativa hacia más dolor cervical. Son exposiciones acumuladas a lo largo de años. [Hoogendoorn et al. (2000), Spine](https://doi.org/10.1097/00007632-200012010-00018) · [Verbeek et al. (2017), Safety and Health at Work](https://doi.org/10.1016/j.shaw.2017.02.001) · [Ariëns et al. (2001), Occup Environ Med](https://doi.org/10.1136/oem.58.3.200)

![Barras horizontales: 1 462 muertes laborales en obras viales de EE. UU. entre 2011 y 2022, y 650 de ellas, un 44 %, por atropello en la zona de obra.](docs/evidencia/riesgo-zonas-trabajo.png)

*Gráfico de elaboración propia con datos de NIOSH (2024) y BLS CFOI 2011–2022. Alcance: todos los trabajadores en obras viales de EE. UU.*

En el Perú, la Ley N.° 29783 de Seguridad y Salud en el Trabajo obliga a identificar y controlar estos riesgos. En la campaña de tesis del equipo en la vía auxiliar de Javier Prado, el criterio de **autonomía remota, sin personal en la calzada**, quedó como **PENDIENTE**, porque los baches y otras fallas todavía exigían la visita a pie. *Fuente: proyecto final de carrera, tabla 22 y §8.2.*

### La brecha operativa: jornada en campo frente a captura rápida y revisión en gabinete

En el proyecto final de carrera de **Muñoz Valiente y Salhua Vicuña (UTEC, 2026)**, dos pasadas de video generaron **4 849 fotogramas** y un mosaico con **16 unidades de muestra** delimitadas en San Borja. La comparación con la inspección de campo abarcó tres unidades consecutivas. El trabajo de campo a pie tomó **90 minutos** y transcribir los apuntes a Excel tomó **80 minutos**. La revisión con el visor de tesis, todavía en desarrollo y guiada por la ficha manual, tomó **320 minutos** en esas tres unidades, aparte del procesamiento de imágenes. Con el ritmo medido de unos 30 minutos por unidad, la tesis proyecta **7 h 30 min a pie** para 15 unidades, frente a **15 minutos** de pasada en vehículo (la tesis registró entre 10 y 15 minutos y adopta 15). Esa proyección solo compara el tiempo en calzada y excluye el gabinete. Los tiempos describen la campaña de tesis, centrada en grietas. Medir el tiempo total de Chapa Tu Bache requiere un piloto propio. *Fuente: proyecto final de carrera, tablas 17, 19, 20, 24 y 25, y §8.2–8.3.*

![Dos paneles. A la izquierda, los minutos medidos en la campaña de tesis: inspección a pie de 3 unidades, 90 min en calzada; toma en vehículo del tramo, 15 min en calzada; pase a Excel, 80 min en gabinete; revisión con visor, 320 min en gabinete. A la derecha, la proyección de tiempo en calzada: 7 h 30 min a pie para 15 unidades frente a 15 min de pasada en vehículo.](docs/evidencia/tiempos-campo-gabinete.png)

*Gráfico de elaboración propia con los tiempos de las tablas 24 y 25 del proyecto final de carrera. Los 320 min de visor no incluyen inferencia, extracción de fotogramas ni mosaico.*

| Etapa | Inspección a pie | Captura rápida con revisión en gabinete | Fuente y alcance |
|---|---|---|---|
| En calzada | **Hasta 1 h o más** para mapear una sección de evaluación en California, con carril cerrado y control de tránsito | **Menos de 10 min** de vuelo del dron en la misma sección | [Lane y Cheng (2023), MTI, p. 1](https://transweb.sjsu.edu/sites/default/files/2202-Cheng-Pavement-Condition-Survey-Drones.pdf#page=12). Tres casos en California. |
| En calzada, Lima | **90 min** para 3 unidades (≈ 250 m² cada una) | **15 min** de pasada para el tramo de 16 unidades | Proyecto final de carrera, tabla 24. Flujo de grietas y PCI. |
| Gabinete | **80 min** de pase de apuntes a Excel | Fotogrametría (reconstrucción 3D a partir de fotos) de **7 h 40 min** para 1 267 imágenes; análisis de **5 a 60 min** por unidad de muestra, según la densidad de deterioros | Tesis, tabla 24 · [FAA DOT/FAA/TC-22/48, pp. 9–10](https://rosap.ntl.bts.gov/view/dot/66182/dot_66182_DS1.pdf#page=19). Pavimento de aeródromo. |
| Variabilidad | Entre evaluadores, el coeficiente de variación del PCI fue de **2,0 % a 18,7 %** en talleres de acreditación | Requiere resolución y contraste suficientes para distinguir deterioros | [FHWA-RD-99-074, p. 18](https://www.fhwa.dot.gov/publications/research/infrastructure/pavements/ltpp/99074/99074.pdf#page=30) · [FHWA, guía de calidad de datos](https://www.fhwa.dot.gov/pavement/management/qm/data_qm_guide.pdf#page=57) |

**Lectura honesta de la tabla.** La captura rápida reduce sobre todo el **tiempo en la calzada**, que es donde está el riesgo. El trabajo de gabinete no desaparece: hay que descargar, reconstruir la geometría, ejecutar la inferencia y revisar. La Administración Federal de Aviación de EE. UU. (FAA) estimó dos días como el plazo más corto de procesamiento fotogramétrico para 2 000 a 3 000 imágenes en un solo computador, sin contar el análisis de deterioros. Lo que cambia es que ese trabajo ocurre en una oficina, puede repetirse y deja un registro que otra persona puede verificar.

![Visor de la tesis con la UM006 resaltada en el mapa de Javier Prado Este y la segmentación automática de grietas sobre el mosaico.](docs/javier-prado-um006-visor.webp)

*Visor de la tesis. El mapa ubica la UM006 y el panel lateral muestra la segmentación automática de grietas. Captura del proyecto final de carrera de Muñoz Valiente y Salhua Vicuña (UTEC, 2026). Mapa base © Esri.*

![Editor CAD de la tesis para la UM006. La barra de herramientas permite medir y editar sobre el mosaico y la capa activa muestra los contornos de piel de cocodrilo.](docs/javier-prado-um006-cad.png)

*Editor CAD de la tesis. El evaluador revisa los contornos, mide los deterioros y corrige el inventario por capas antes del cálculo del PCI.*

<img src="docs/ficha-pci-um001-avance-7.png" width="720" alt="Ficha de inspección y cálculo del PCI de la UM001. Incluye datos de la muestra, esquema, catálogo de fallas, cantidades, valores deducidos y condición del pavimento.">

*Ficha de inspección de la UM001, exportada durante el Avance 7 e incluida como ejemplo del formato. Muestra cómo se documentan las cantidades, los valores deducidos y el resultado del PCI. La comparación de campo usa los resultados finales de la tesis.*

**Qué faltó registrar.** En la **UM001**, el equipo anotó **un bache en campo y cero en el inventario digital**. En la **UM002**, el PCI de campo y el del software difirieron en solo **un punto**, aunque la longitud registrada de grietas fue de **49,11 m en campo y 4,51 m en el software**. Parte de una grieta de borde quedó fuera del mosaico. Ambos casos muestran por qué conviene verificar la cobertura y revisar las cantidades por tipo de deterioro, incluso cuando los valores globales de PCI son cercanos. El módulo de grietas entregaba máscaras de grietas y piel de cocodrilo, pero los baches y su severidad todavía se obtenían en la visita de campo. *Fuente: proyecto final de carrera, tablas 19 y 20, y §8.2.*

### Por qué Chapa Tu Bache y qué cambia

**Qué aporta Chapa Tu Bache.** La demo aborda la medición que faltó para los baches en el flujo digital de tesis. Usa la máscara RGB para delimitar el bache y los puntos XYZ de la misma captura para medirlo respecto al pavimento circundante y proponer una severidad revisable. Una **nube XYZ** es un conjunto de puntos con coordenadas en milímetros: permite medir la profundidad real en lugar de adivinarla por la sombra de una foto. Fan et al. documentan cómo la geometría estéreo permite identificar depresiones respecto a un modelo de la superficie vial. Con un sensor de profundidad, Kamal et al. midieron baches artificiales de dimensiones conocidas con un error medio de **2,58 %** en profundidad. [Fan et al. (2020), IEEE Transactions on Image Processing](https://doi.org/10.1109/TIP.2019.2933750) · [Kamal et al. (2018), International Journal of Pavement Engineering](https://doi.org/10.1080/10298436.2016.1187730)

**Usuarios.** Inspectores viales, equipos de conservación municipal e ingenieros que preparan levantamientos de PCI.

**Qué cambia.** Con una captura RGB y su nube XYZ, el inspector recibe un contorno propuesto, área, diámetro medio, profundidad máxima observada y una propuesta de severidad ASTM. Puede girar la nube 360°, revisar el contorno sobre la fotografía y decidir si acepta la lectura o si requiere volver al campo. La decisión final sigue siendo suya.

**Relación con la tesis.** Causa Asfáltica desarrolla una herramienta CAD propia para PCI que ya automatiza el procesamiento de grietas longitudinales y transversales. Chapa Tu Bache explora cómo incorporar la medición de baches en ese flujo. El CAD de tesis y su código se mantienen en un proyecto independiente. Esta entrega cubre la segmentación, medición y severidad del bache. El cálculo del PCI total por unidad de muestra queda para la integración posterior.

**Qué falta demostrar.** La evidencia anterior combina literatura internacional (EE. UU., Reino Unido y estudios ergonómicos), organismos peruanos (MTC, Provías Nacional y Defensoría), prensa y la campaña de tesis del equipo. Para Chapa Tu Bache quedan pendientes tres mediciones de piloto en un tramo peruano: la precisión de la profundidad y el diámetro 3D frente a la regla en campo, la reducción real del tiempo de exposición del equipo y el cálculo integrado del PCI por unidad de muestra.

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
