"""Inferencia a escala 1× con visualización 2D, nube RGB y mediciones locales."""

import argparse
import csv
import json
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from scipy.io import loadmat
from scipy.optimize import linear_sum_assignment
import torch

from geometria_fan import fit_plane, footprint, ray_calibration
from potholebaf.model import PotholeBAFNet

MODEL = Path(__file__).resolve().parent
ROOT = MODEL.parent
SOURCES = ROOT/"Dataset 3D para testear el modelo/Fan"
OUTPUT = ROOT/"Resultados Dataset 3d/Fan"
SEQUENCES = {1:22,2:40,3:5}
OMITIR_ARTICULO = {6,7,8,13,14,15,21,22,23,37,38,39}
SIZE = 572
MEAN = np.array([.485, .456, .406],np.float32)
STD = np.array([.229, .224, .225],np.float32)
MIN_REF_PIXELS = 64
YELLOW = (255,189,50)
CYAN = (27,225,234)


def predict(model,rgb,threshold,*,scale=1.0):
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("La escala debe ser positiva y finita.")
    if scale > 1:
        return _predict_windows(model, rgb, scale) > threshold
    h,w = rgb.shape[:2]
    factor = SIZE*scale/max(h,w)
    sh,sw = max(1, round(h*factor)),max(1, round(w*factor))
    y,x = (SIZE-sh)//2,(SIZE-sw)//2
    canvas = np.zeros((SIZE,SIZE,3),np.uint8)
    canvas[y:y+sh,x:x+sw] = cv2.resize(rgb,(sw,sh),interpolation=cv2.INTER_AREA)
    data = (canvas.astype(np.float32)/255-MEAN)/STD
    with torch.inference_mode():
        prob = model(torch.from_numpy(data.transpose(2,0,1).copy())[None])[0,0].sigmoid().numpy()
    return cv2.resize(prob[y:y+sh,x:x+sw],(w,h),interpolation=cv2.INTER_LINEAR)>threshold


def _window_origins(length):
    last = length - SIZE
    intervals = max(1, int(np.ceil(last / (SIZE / 2))))
    return np.unique(np.rint(np.linspace(0, last, intervals + 1)).astype(int))


def _predict_windows(model, rgb, scale):
    """Amplía el RGB y combina probabilidades de ventanas solapadas antes de umbralizar."""
    h, w = rgb.shape[:2]
    factor = SIZE * scale / max(h, w)
    sh, sw = max(1, round(h * factor)), max(1, round(w * factor))
    ph, pw = max(sh, SIZE), max(sw, SIZE)
    top, left = (ph - sh) // 2, (pw - sw) // 2
    crop = np.s_[top:top + sh, left:left + sw]
    canvas = np.zeros((ph, pw, 3), dtype=np.uint8)
    canvas[crop] = cv2.resize(rgb, (sw, sh), interpolation=cv2.INTER_AREA)
    totals = np.zeros((ph, pw), dtype=np.float32)
    weights_sum = np.zeros_like(totals)
    smooth = np.maximum(np.hanning(SIZE).astype(np.float32), .1)
    weights = np.outer(smooth, smooth)
    with torch.inference_mode():
        for y in _window_origins(ph):
            for x in _window_origins(pw):
                region = np.s_[y:y + SIZE, x:x + SIZE]
                data = (canvas[region].astype(np.float32) / 255 - MEAN) / STD
                tensor = torch.from_numpy(data.transpose(2, 0, 1).copy())[None]
                totals[region] += model(tensor)[0, 0].sigmoid().numpy() * weights
                weights_sum[region] += weights
    return cv2.resize((totals / weights_sum)[crop], (w, h), interpolation=cv2.INTER_LINEAR)


def metrics(mask,pred):
    tp,fp,fn = (int(m.sum()) for m in (mask&pred,~mask&pred,mask&~pred))
    count=tp+fp+fn
    return dict(VP=tp,FP=fp,FN=fn,VN=mask.size-count,IoU=tp/count if count else None,
                Dice=2*tp/(2*tp+fp+fn) if count else None,precision=tp/(tp+fp) if tp+fp else None,
                sensibilidad=tp/(tp+fn) if tp+fn else None)


def associate(manual, pred):
    connectivity=np.ones((3,3),bool)
    labels,n=ndi.label(manual,connectivity)
    raw_counts=np.bincount(labels.ravel())
    keep=np.flatnonzero(raw_counts[1:]>=MIN_REF_PIXELS)+1
    encoded=np.zeros(n+1,np.int32)
    encoded[keep]=np.arange(1,len(keep)+1)
    reference=encoded[labels]
    k=len(keep)
    guessed,m=ndi.label(pred,connectivity)
    if not k or not m:
        return reference,guessed,k,{}
    hits=(reference>0)&(guessed>0)
    combination=(reference[hits]*(m+1)+guessed[hits])
    overlap=np.bincount(combination,minlength=(k+1)*(m+1)).reshape(k+1,m+1)[1:,1:]
    areas=np.bincount(guessed.ravel(),minlength=m+1)[1:]
    union=raw_counts[keep,None]+areas[None,:]-overlap
    a,b=linear_sum_assignment(overlap/union,maximize=True)
    matches={int(i+1):int(j+1) for i,j in zip(a,b) if overlap[i,j]}
    return reference,guessed,k,matches


def validate_units(xyz,disp,ref_baseline):
    ray,error=ray_calibration(xyz)
    z=xyz[::7,::9,2]
    disparity=disp[::7,::9]
    good=np.isfinite(z)&(z>0)&np.isfinite(disparity)&(disparity>0)
    if good.sum()<30 or error>1e-7:
        return ray,False,None
    x=(1/ray[0,0])/z[good]
    b,off=np.linalg.lstsq(np.column_stack((x,np.ones_like(x))),disparity[good],rcond=None)[0]
    residual=float(np.percentile(abs(disparity[good]-b*x-off),99))
    compatible=bool(residual<.01 and abs(b/ref_baseline-1)<.005)
    return ray,compatible,dict(base_xyz=float(b),offset_px=float(off),residuo_p99_px=residual)


def measure(mask,xyz,valid,ray,center,normal):
    if not mask.any():
        return {}
    ins=mask&valid
    depth=(center-xyz[ins])@normal
    result=dict(area_cm2=None,p50_mm=None,p95_mm=None,
                cobertura_xyz=float(ins.sum()/mask.sum()))
    try:
        result["area_cm2"]=float(footprint(mask,0,0,ray,center,normal)/100)
    except ValueError:
        pass
    if depth.size:
        result.update(p50_mm=float(np.median(depth)),p95_mm=float(np.percentile(depth,95)))
    return result


def masks_and_geometry(case,ref,pred,xyz,ray,scale_ok):
    refs, guesses,count,matches=associate(ref,pred)
    valid=np.isfinite(xyz).all(axis=2)&(xyz[...,2]>0)
    results=[]
    depth_view=np.full(ref.shape,np.nan,np.float32)
    for index in range(1,count+1):
        manual=refs==index
        candidate=guesses==matches[index] if index in matches else np.zeros(ref.shape,bool)
        d=ndi.distance_transform_edt(~manual)
        ring=(d>8)&(d<=40)&valid&~ref
        data=dict(caso=case,bache=index,pareado=index in matches,pixeles_manuales=int(manual.sum()),
                  pixeles_modelo=int(candidate.sum()),iou_asociada=metrics(manual,candidate)["IoU"],
                  muestra_xyz_valida=int((manual&valid).sum()),p95_variacion_firme_mm=None,
                  manual={},modelo={})
        if scale_ok and ring.sum()>=30:
            center,normal,_,res=fit_plane(xyz[ring])
            data["p95_variacion_firme_mm"]=float(res)
            for key,mask in (("manual",manual),("modelo",candidate)):
                data[key]=measure(mask,xyz,valid,ray,center,normal)
            near=(d<=15)&valid&(~ref|manual)
            depth_view[near]=((center-xyz[near])@normal).astype(np.float32)
        results.append(data)
    return results,valid,depth_view


def write_ply(path,xyz,rgb,valid,ref,pred,depth):
    # En el PLY se conserva el paso completo alrededor de las máscaras y se aligera el fondo.
    select=(ref|pred).copy() & valid
    select[::4,::4]|=valid[::4,::4]
    coords=xyz[select]
    points=np.empty(len(coords),dtype=[("x","<f4"),("y","<f4"),("z","<f4"),
                    ("red","u1"),("green","u1"),("blue","u1"),("manual","u1"),
                    ("prediccion","u1"),("depresion_mm","<f4")])
    for i,b in enumerate("xyz"):
        points[b]=coords[:,i]
    cols=rgb[select]
    for i,b in enumerate(("red","green","blue")):
        points[b]=cols[:,i]
    points["manual"],points["prediccion"]=ref[select],pred[select]
    points["depresion_mm"]=depth[select]
    head=["ply","format binary_little_endian 1.0","comment Fan original camera XYZ; see metricas.json for scale",
          f"element vertex {len(points)}"]
    for name in points.dtype.names:
        head.append(f"property {'float' if points.dtype[name].itemsize==4 else 'uchar'} {name}")
    with path.open("wb") as f:
        f.write(("\n".join(head+["end_header",""])).encode("ascii"))
        points.tofile(f)
    return len(points)


def visualizations(folder,case,rgb,manual,pred,valid,depth,whole):
    union=manual|pred
    y,x=np.where(manual if manual.any() else union)
    h,w=manual.shape
    near=np.s_[max(0,y.min()-55):min(h,y.max()+56),max(0,x.min()-55):min(w,x.max()+56)] if y.size else np.s_[:,:]
    overlay=rgb.copy()
    for mask,color in ((pred,CYAN),(manual,YELLOW)):
        curves,_=cv2.findContours(mask.astype("uint8"),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(overlay,curves,-1,color,3)
    overview=rgb.copy()
    overview[pred]=np.rint(overview[pred]*.56+np.array(CYAN)*.44).astype(np.uint8)
    err=np.zeros_like(rgb)+29
    err[manual&pred]=(83,187,152)
    err[pred&~manual]=(49,158,236)
    err[manual&~pred]=(242,151,79)
    images=[overview,overlay[near],err[near]]
    titles=["Predicción en el fotograma completo","Manual (amarillo) y predicción (cian)",
            "Acierto / falso positivo / falso negativo"]
    sheet=Image.new("RGB",(1440,391),"#eef4f5")
    draw=ImageDraw.Draw(sheet)
    font="/Library/Fonts/DejaVuSans.ttf"
    small=ImageFont.truetype(font,17)
    headline=ImageFont.truetype("/Library/Fonts/DejaVuSans-Bold.ttf",25)
    score=whole["IoU"]
    draw.text((16,9),f"Fan {case}  ·  Escala 1×  ·  IoU {100*score:.1f} %" if score is not None else f"Fan {case} · Escala 1×",font=headline,fill="#183c49")
    for i,(array,title) in enumerate(zip(images,titles)):
        im=Image.fromarray(array)
        im.thumbnail((463,314),Image.Resampling.LANCZOS)
        draw.text((16+480*i,54),title,font=small,fill="#284b58")
        sheet.paste(im,(16+480*i,76))
    sheet.save(folder/"deteccion_2d.jpg",quality=92)
    sub=depth[near]
    has=np.isfinite(sub)
    if has.any():
        high=max(4.,np.percentile(sub[has],98))
        color=cv2.applyColorMap(np.uint8(np.nan_to_num(np.clip(sub/high,0,1))*255),cv2.COLORMAP_MAGMA)[...,::-1].copy()
        color[~has]=(39,55,62)
        color[~valid[near]]=(187,195,200)
        preview=Image.fromarray(color)
        preview.thumbnail((1100,660))
        pane=Image.new("RGB",(max(preview.width,540),preview.height+68),"#edf3f4")
        d=ImageDraw.Draw(pane)
        d.text((10,5),f"Fan {case} · Depresión en la nube estéreo",font=small,fill="#153a48")
        d.text((10,29),f"Escala de color 0–{high:.1f} mm. Gris claro: sin XYZ.",font=small,fill="#284b58")
        pane.paste(preview,(0,62))
        pane.save(folder/"relieve_observado.png")


def evaluate(model,threshold,case,base_baseline):
    original=SOURCES/case
    folder=OUTPUT/case
    folder.mkdir(parents=True,exist_ok=True)
    rgb=np.asarray(Image.open(original/"rgb.png").convert("RGB"))
    manual=np.asarray(Image.open(original/"label.png").convert("RGB"))[...,0]>0
    xyz=loadmat(original/"ptcloud.mat",variable_names=["xyzPoints"])["xyzPoints"]
    disp=loadmat(original/"disp.mat",variable_names=["disp"])["disp"]
    if not xyz.shape==rgb.shape or not disp.shape==manual.shape==rgb.shape[:2]:
        raise ValueError(f"Dimensiones incompatibles: {case}")
    ray,scale_ok,calibration=validate_units(xyz,disp,base_baseline)
    del disp
    pred=predict(model,rgb,threshold)
    result,valid,depth=masks_and_geometry(case,manual,pred,xyz,ray,scale_ok)
    whole=metrics(manual,pred)
    Image.fromarray(pred.astype(np.uint8)*255).save(folder/"prediccion.png")
    for name,source in (("rgb.png","rgb.png"),("manual.png","label.png"),("xyz.mat","ptcloud.mat")):
        target=folder/name
        if not target.exists():
            target.symlink_to(Path("../../../Dataset 3D para testear el modelo/Fan")/case/source)
    n=write_ply(folder/"nube_rgb_prediccion.ply",xyz,rgb,valid,manual,pred,depth)
    visualizations(folder,case,rgb,manual,pred,valid,depth,whole)
    seq,num=(int(x) for x in case.split("-"))
    entry=dict(caso=case,secuencia=seq,eval_paper=seq!=2 or num not in OMITIR_ARTICULO,
               baches_anotados=len(result),baches_asociados=sum(r["pareado"] for r in result),
               puntos_nube=n,escala_rgb=1.,umbral=threshold,**whole)
    doc=dict(fotograma=entry,escala_xyz_inferida_mm_por_unidad=1. if scale_ok else None,
             contraste_disparidad=calibration,baches=result)
    temp=folder/"metricas.json.tmp"
    temp.write_text(json.dumps(doc,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    temp.replace(folder/"metricas.json")
    return doc


def save_tables(docs):
    frames=[d["fotograma"] for d in docs]
    objects=[]
    for doc in docs:
        for row in doc["baches"]:
            flat={k:v for k,v in row.items() if k not in ("manual","modelo")}
            flat["eval_paper"]=doc["fotograma"]["eval_paper"]
            for s in ("manual","modelo"):
                for key in ("area_cm2","p50_mm","p95_mm","cobertura_xyz"):
                    flat[s+"_"+key]=row[s].get(key)
            objects.append(flat)
    for name,rows in (("metricas_por_fotograma.csv",frames),("mediciones_por_bache.csv",objects)):
        if rows:
            with (OUTPUT/name).open("w",newline="") as f:
                w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
    stats={}
    for key,subset in (("todos",frames),("protocolo_articulo",[f for f in frames if f["eval_paper"]])):
        if not subset:continue
        means={m:float(np.mean([f[m] for f in subset if f[m] is not None]))
               for m in ("IoU","Dice","precision","sensibilidad")
               if any(f[m] is not None for f in subset)}
        stats[key]=dict(fotogramas=len(subset),baches_anotados=sum(f["baches_anotados"] for f in subset),
                        baches_asociados=sum(f["baches_asociados"] for f in subset),**means)
    (OUTPUT/"resumen.json").write_text(json.dumps(stats,indent=2,ensure_ascii=False)+"\n")
    return stats


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--esperar-minutos",type=float,default=0,
                   help="Tiempo máximo de espera de archivos pendientes; 0 procesa lo disponible.")
    p.add_argument("--rehacer",action="store_true")
    args=p.parse_args()
    torch.set_num_threads(3)
    checkpoint=torch.load(MODEL/"pesos/PotholeBAF-Net_semilla42_mejor.pt",
                          map_location="cpu",weights_only=True)
    threshold=float(checkpoint["threshold"])
    model=PotholeBAFNet(pretrained=False).eval()
    model.load_state_dict(checkpoint["model"])
    base=json.loads((SOURCES/"calibracion_referencia.json").read_text())["baseline_mm"]
    cases=[f"{seq}-{num:02}" for seq,n in SEQUENCES.items() for num in range(1,n+1)]
    pending=cases.copy()
    docs={}
    end=time.monotonic()+60*args.esperar_minutos
    while pending:
        for case in pending.copy():
            met=OUTPUT/case/"metricas.json"
            if met.exists() and not args.rehacer:
                docs[case]=json.loads(met.read_text())
            elif all((SOURCES/case/file).exists() for file in ("rgb.png","label.png","ptcloud.mat","disp.mat")):
                docs[case]=evaluate(model,threshold,case,base)
                data=docs[case]["fotograma"]
                print(f"{case} · {data['baches_anotados']} anotaciones · IoU={data['IoU']}",flush=True)
            else:
                continue
            pending.remove(case)
        if docs:
            stats=save_tables([docs[c] for c in cases if c in docs])
        if not pending or time.monotonic()>end:
            break
        time.sleep(min(3,max(0,end-time.monotonic())))
    if not docs:
        raise SystemExit("Sin datos disponibles")
    print(json.dumps(stats,ensure_ascii=False),flush=True)
    if pending:
        print("Fotogramas pendientes:",", ".join(pending),flush=True)


if __name__=="__main__":
    main()
