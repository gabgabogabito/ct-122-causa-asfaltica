/* Demo por doble clic. Las huellas identifican los archivos aunque se renombren. */
(() => {
  'use strict';
  const ejemplos = [
  {
    "case": "2-02",
    "rgb_sha256": "bbfb7bc7d3eeb86e47c4117594bdba067b390345d6982760e99e059939867526",
    "xyz_sha256": "36550e8e1ec78b13db09d390c8e6e13b70c5410566ae6df7601c5c209cdd2d20",
    "scale": 1.0,
    "rgb_size": 2469389,
    "xyz_size": 39246441
  },
  {
    "case": "2-03",
    "rgb_sha256": "1713c6b0c9bb182fcf8744eedffbd35dbf5271ff75c527c8545af3d5df95dc54",
    "xyz_sha256": "aabcf0a45fc7b2678ad69893d3312f0d0f407a027c257db0eda8f3d6b5fa0841",
    "scale": 1.5,
    "rgb_size": 2420126,
    "xyz_size": 39321390
  },
  {
    "case": "2-38",
    "rgb_sha256": "bf5bca71ae5110c005d6b2698216b0055268c2fe5edaddf799d20c4709f2e5f5",
    "xyz_sha256": "9111d86942b3a5f230fa35d137fbcd4c36d158c66ff1b3f33e7fe95e11f78c95",
    "scale": 0.75,
    "rgb_size": 2791342,
    "xyz_size": 39099536
  },
  {
    "case": "2-05",
    "rgb_sha256": "f9c276d74dbaaf7835abfdc722b1ea938d0ddd3382789685c0405db27fdf59fb",
    "xyz_sha256": "157240b26692f003468ca42bdc3cdf512d4fbdd44647ca19bde359690bde8c88",
    "scale": 2.0,
    "rgb_size": 2343631,
    "xyz_size": 39235494
  },
  {
    "case": "2-04",
    "rgb_sha256": "1eec06f9ddadd0b011200a5cf5612908ce884d7667692fc9f8984a2d0f0225d8",
    "xyz_sha256": "836c93d7763d6411b6ecfba922df791064f117e16daea81d5663acae5abcde27",
    "scale": 1.0,
    "rgb_size": 2328138,
    "xyz_size": 39319142
  },
  {
    "case": "1-04",
    "rgb_sha256": "cffffcce084d3831e15551f40343fc2b0193720336d44188fca57b0d146d5605",
    "xyz_sha256": "9145c8d6dbdc7982154e745a3a65bf92744012844894a40cd51176686fde584e",
    "scale": 1.5,
    "rgb_size": 3472217,
    "xyz_size": 39884262
  },
  {
    "case": "1-07",
    "rgb_sha256": "152b12feb7786ce1a90fae601c66a4823e85b81ea60294879bf6fc131aa978d3",
    "xyz_sha256": "69b77c79d3044c69397fcd63721c9afebfbadc71ccd8195ff7745514e6dd24cd",
    "scale": 2.0,
    "rgb_size": 3196742,
    "xyz_size": 39826219
  },
  {
    "case": "2-01",
    "rgb_sha256": "af97ab5ac30e1829a14dbe8de5f3044ef8566a6f7f6f56321d89d9880bb67d7c",
    "xyz_sha256": "fa27d27d266853bb275203e123ba69ee7783669fcba25f43b6624b6744f7ea57",
    "scale": 0.8,
    "rgb_size": 2496851,
    "xyz_size": 39283773
  },
  {
    "case": "1-03",
    "rgb_sha256": "60e98b3834e121a8bb915c5c43448b9089e2a6cb657dc9c83d17f895fc647787",
    "xyz_sha256": "1327da359d2606ec2b4b7df049318553c739332c1fa6319acc6bcba85ed6f8db",
    "scale": 1.5,
    "rgb_size": 3453036,
    "xyz_size": 39890934
  },
  {
    "case": "1-01",
    "rgb_sha256": "2c74076ee5b21b6ce8e66e797aa060c5873326d2c018658a5cc1d5136b338b44",
    "xyz_sha256": "1b4e2393741c53f9205454e2e74f09baedfa83e6d8dc15faa13d39eaa5e2f640",
    "scale": 1.5,
    "rgb_size": 3326394,
    "xyz_size": 39813055
  }
];
  const resultados = new Map();
  const cargas = new Map();

  async function huella(archivo) {
    if (!globalThis.crypto?.subtle) {
      throw new Error('Este navegador requiere el lanzador Iniciar visor.command para leer los archivos.');
    }
    const bytes = await crypto.subtle.digest('SHA-256', await archivo.arrayBuffer());
    return Array.from(new Uint8Array(bytes), x => x.toString(16).padStart(2, '0')).join('');
  }
  window.recibirResultadoFan = (id, resultado) => {
    const entry = ejemplos.find(e => e.case === id);
    if (entry && resultado.case === id && resultado.scale === entry.scale && resultado.scale_selection === 'manual_iou') {
      resultados.set(id, resultado);
    }
  };
  function leerResultado(id) {
    if (resultados.has(id)) return Promise.resolve(resultados.get(id));
    if (cargas.has(id)) return cargas.get(id);
    const peticion = new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = './muestras/' + id + '.js';
      script.onload = () => {
        script.remove();
        cargas.delete(id);
        if (resultados.has(id)) resolve(resultados.get(id));
        else reject(new Error('La muestra local no coincide con el caso elegido.'));
      };
      script.onerror = () => {
        script.remove();
        cargas.delete(id);
        reject(Object.assign(new Error('Prepara ese caso con scripts/preparar_demo.py para la demo estática.'), {muestraAusente: true}));
      };
      document.head.appendChild(script);
    });
    cargas.set(id, peticion);
    return peticion;
  }
  async function recurso(nombre, signal) {
    const response = await fetch('./muestras/' + nombre, {signal});
    if (!response.ok) throw new Error('No se pudo cargar la muestra. Vuelve a intentarlo.');
    return response;
  }
  window.listarCasosFan = async () => (await recurso('catalogo.json')).json();
  window.cargarNubeFan = async (id, signal) => (await recurso(id + '-nube.json', signal)).json();
  window.cargarDemoFan = async (id) => {
    const [result, response] = await Promise.all([leerResultado(id), recurso(id + '-rgb.webp')]);
    return {result, rgb: await response.blob()};
  };
  window.buscarEjemploLocal = async (rgb, xyz) => {
    if (!globalThis.crypto?.subtle) return null;
    const rgbCandidates = ejemplos.filter(e => e.rgb_size === rgb.size);
    const xyzCandidates = ejemplos.filter(e => e.xyz_size === xyz.size);
    if (!rgbCandidates.length || !xyzCandidates.length) return null;
    const [r, x] = await Promise.all([huella(rgb), huella(xyz)]);
    const foto = rgbCandidates.find(e => e.rgb_sha256 === r);
    const nube = xyzCandidates.find(e => e.xyz_sha256 === x);
    if (foto && nube && foto === nube) return leerResultado(foto.case);
    if (foto && nube) throw new Error('El RGB y el XYZ pertenecen a fotogramas distintos. Elige ambos desde la misma carpeta.');
    return null;
  };
})();
