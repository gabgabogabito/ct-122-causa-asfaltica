/* El worker recibe archivos locales y devuelve únicamente resultados al visor. */
(() => {
  let worker;
  window.analizarArchivosPropios = (rgb,xyz,onStatus) => new Promise((resolve,reject)=>{
    try {
      worker ||= new Worker('./inferencia-worker.js');
      const timeout=setTimeout(()=>finish(new Error('El análisis excedió el tiempo de espera.'),null,true),240000);
      function finish(error,result,reset=false) {
        clearTimeout(timeout);
        worker.onmessage=null;
        worker.onerror=null;
        if(reset){worker.terminate();worker=null;}
        if(error) reject(error);
        else resolve(result);
      }
      worker.onmessage=({data})=>{
        if(data.status) onStatus(data.status);
        else if(data.error) finish(new Error(data.error));
        else finish(null,data.result);
      };
      worker.onerror=()=>finish(new Error('No se pudo iniciar el análisis en el navegador.'),null,true);
      worker.postMessage({rgb,xyz});
    }catch(error){reject(error);}
  });

  function format(value) {
    return new Intl.NumberFormat('es-PE',{maximumFractionDigits:2}).format(value);
  }
  window.explicarAstM = measure => {
    const table=document.querySelector('.astm-table');
    const marker=document.getElementById('astm-caso');
    for(const previous of table.querySelectorAll('.astm-active')) previous.classList.remove('astm-active');
    if (!measure) {
      marker.textContent='No hay un bache medible para ubicar en la tabla.';
      return;
    }
    const d=measure.diameter_mm,z=measure.depth_mm;
    const label={L:'L · Baja',M:'M · Media',H:'H · Alta'}[measure.severity];
    const measurements=[Number.isFinite(d)?'diámetro '+format(d)+' mm':'',Number.isFinite(z)?'profundidad '+format(z)+' mm':''].filter(Boolean).join(' y ');
    if(!label){
      const reason=(measure.severity_reason || 'Geometría insuficiente').replace(/^Fuera de tabla · /,'');
      marker.textContent='Modelo · '+(measure.severity_reason?.startsWith('Fuera de tabla')?'Fuera de tabla':'Sin asignar')+
        (measurements?' · '+measurements:'')+'. Motivo: '+reason+'.';
      return;
    }
    if(d>750){
      marker.textContent='Modelo · '+label+' · '+measurements+'. Aplica el apartado X1.17.1.2 por diámetro mayor de 750 mm. La profundidad '+(z<=25?'no supera':'supera')+' 25 mm.';
      return;
    }
    const col=d<200?0:d<450?1:2,row=z<=25?0:z<=50?1:2;
    table.tBodies[0].rows[row].cells[col+1].classList.add('astm-active');
    marker.textContent='Modelo · '+label+' · '+measurements+'. Corresponde a la celda resaltada.';
  };
})();
