"use strict";
const Graph=(()=>{
  const canvas=document.getElementById("graph"),ctx=canvas.getContext("2d");
  const controls=document.getElementById("graphControls"),legend=document.getElementById("graphLegend"),readout=document.getElementById("graphReadout");
  const palette=["#a9b9ff","#f7a963","#7edbc3","#ed9dce","#e3d879"];
  let data=null,view=null,initial=null,az=.65,el=.7,drag=null,frame=0,progress=1,solid=true;
  const w=canvas.width,h=canvas.height,p=50;
  let showGrid=true,showPoints=true,hiddenCurves=new Set();
  function clear(){cancelAnimationFrame(frame);frame=0;data=null;drag=null;hiddenCurves.clear();canvas.hidden=true;controls.hidden=true;legend.replaceChildren();if(readout)readout.textContent=""}
  function set(result){
    clear();
    const curves=result.curves||(result.points?[{label:result.text,points:result.points}]:[]);
    if(!curves.length&&!result.surface)return;
    data={curves,mesh:result.surface,markers:result.markers||[],scatter:result.scatter||[],equalAxes:!!result.equalAxes,animated:!!result.animation};
    canvas.hidden=false;controls.hidden=false;az=.65;el=.7;progress=1;
    document.getElementById("replay").hidden=!data.animated;surfaceMode.hidden=!data.mesh;gridToggle.hidden=pointsToggle.hidden=!!data.mesh;
    if(!data.mesh){
      const all=curves.flatMap(c=>c.points).concat(data.scatter,data.markers).filter(p=>Array.isArray(p)&&Number.isFinite(p[0]));
      const xs=all.map(p=>p[0]).filter(Number.isFinite),ys=all.map(p=>p[1]).filter(Number.isFinite);
      let xmin=xs.length?Math.min(...xs):-1,xmax=xs.length?Math.max(...xs):1,ymin=ys.length?Math.min(...ys):-1,ymax=ys.length?Math.max(...ys):1;
      if(Array.isArray(result.graphBounds)&&result.graphBounds.length===4&&result.graphBounds.every(Number.isFinite)){[xmin,xmax,ymin,ymax]=result.graphBounds;}
      if(xmin===xmax){xmin-=1;xmax+=1}if(ymin===ymax){ymin-=1;ymax+=1}
      if(data.equalAxes){const cx=(xmin+xmax)/2,cy=(ymin+ymax)/2;const units=Math.max((xmax-xmin)/(w-2*p),(ymax-ymin)/(h-2*p))*1.15;initial={xmin:cx-units*(w-2*p)/2,xmax:cx+units*(w-2*p)/2,ymin:cy-units*(h-2*p)/2,ymax:cy+units*(h-2*p)/2}}else{const dy=(ymax-ymin)*.07;initial={xmin,xmax,ymin:ymin-dy,ymax:ymax+dy}}view={...initial};
      curves.forEach((c,i)=>{const label=document.createElement("button");label.type="button";label.textContent="● "+c.label;label.style.color=palette[i%palette.length];label.setAttribute("aria-pressed","true");label.onclick=()=>{if(hiddenCurves.has(i))hiddenCurves.delete(i);else hiddenCurves.add(i);label.setAttribute("aria-pressed",String(!hiddenCurves.has(i)));label.style.opacity=hiddenCurves.has(i)?".5":"1";render();};legend.append(label)});
      if(data.scatter.length){const label=document.createElement("span");label.textContent="● Observations";label.style.color="#f7a963";legend.append(label)}
    }else{legend.textContent="Surface 3D · glisser pour tourner · axes normalisés";view={scale:1}}
    render();if(data.animated)replay();
  }
  function base(){ctx.fillStyle="#10182a";ctx.fillRect(0,0,w,h);ctx.font="13px system-ui";ctx.lineWidth=1}
  function render(){
    if(!data)return;base();if(data.mesh){render3d();return}
    const {xmin,xmax,ymin,ymax}=view;
    const X=x=>p+(x-xmin)/(xmax-xmin)*(w-2*p),Y=y=>h-p-(y-ymin)/(ymax-ymin)*(h-2*p);
    ctx.strokeStyle="#394661";ctx.fillStyle="#a9b5cf";
    for(let i=0;i<=5;i++){const x=xmin+(xmax-xmin)*i/5,y=ymin+(ymax-ymin)*i/5;ctx.beginPath();ctx.moveTo(X(x),p);ctx.lineTo(X(x),h-p);ctx.moveTo(p,Y(y));ctx.lineTo(w-p,Y(y));if(showGrid)ctx.stroke();ctx.fillText(x.toPrecision(3),X(x)-15,h-p+18);ctx.fillText(y.toPrecision(3),4,Y(y)+4)}
    ctx.save();ctx.beginPath();ctx.rect(p,p,w-2*p,h-2*p);ctx.clip();
    ctx.strokeStyle="#7e8eaa";ctx.beginPath();if(xmin<=0&&xmax>=0){ctx.moveTo(X(0),p);ctx.lineTo(X(0),h-p)}if(ymin<=0&&ymax>=0){ctx.moveTo(p,Y(0));ctx.lineTo(w-p,Y(0))}ctx.stroke();
    data.curves.forEach((c,i)=>{if(hiddenCurves.has(i))return;ctx.strokeStyle=palette[i%palette.length];ctx.lineWidth=2;ctx.beginPath();let last=null;
      for(const [x,y] of c.points){if(!Number.isFinite(x)||!Number.isFinite(y)){last=null;continue}if(last===null||(!data.equalAxes&&Math.abs(Y(y)-Y(last))>h*.65))ctx.moveTo(X(x),Y(y));else ctx.lineTo(X(x),Y(y));last=y}ctx.stroke()});
    ctx.fillStyle="#f7a963";for(const [x,y] of (showPoints?data.scatter:[])){if(!Number.isFinite(x)||!Number.isFinite(y))continue;ctx.beginPath();ctx.arc(X(x),Y(y),4,0,Math.PI*2);ctx.fill()}
    const marks=showPoints?[...data.markers]:[];if(data.animated&&showPoints&&!hiddenCurves.has(0)){const pts=data.curves[0].points;marks.push(pts[Math.round(progress*(pts.length-1))])}
    ctx.fillStyle="#fff";for(const [x,y] of marks){ctx.beginPath();ctx.arc(X(x),Y(y),5,0,Math.PI*2);ctx.fill()}ctx.restore();
    for(const [x,y] of (showPoints?data.markers:[])){if(x>=xmin&&x<=xmax&&y>=ymin&&y<=ymax){ctx.fillStyle="#fff";ctx.fillText("("+x.toPrecision(4)+", "+y.toPrecision(4)+")",X(x)+8,Y(y)-8)}}
  }
  function render3d(){
    const m=data.mesh,zs=m.z.flat().filter(Number.isFinite);if(!zs.length)return;
    const low=Math.min(...zs),high=Math.max(...zs),scale=125*view.scale;
    function project(x,y,z){const u=x*Math.cos(az)-y*Math.sin(az),v=x*Math.sin(az)+y*Math.cos(az);return [w/2+scale*u,h/2+scale*(v*Math.sin(el)-z*Math.cos(el))]}
    const normalize=(v,min,max)=>max===min?0:2*(v-min)/(max-min)-1;
    function vertex(i,j){const z=m.z[j][i];return Number.isFinite(z)?project(normalize(m.x[i],m.x[0],m.x.at(-1)),normalize(m.y[j],m.y[0],m.y.at(-1)),normalize(z,low,high)):null}
    function line(indices,color){ctx.strokeStyle=color;ctx.beginPath();let active=false;for(const [i,j] of indices){const v=vertex(i,j);if(!v){active=false;continue}if(active)ctx.lineTo(...v);else ctx.moveTo(...v);active=true}ctx.stroke()}
    if(solid){
      const faces=[];
      for(let j=0;j<m.y.length-1;j++)for(let i=0;i<m.x.length-1;i++){
        const corners=[[i,j],[i+1,j],[i+1,j+1],[i,j+1]],projected=corners.map(([a,b])=>vertex(a,b));
        if(projected.some(v=>!v))continue;
        let depth=0,average=0;
        for(const [a,b] of corners){const x=normalize(m.x[a],m.x[0],m.x.at(-1)),y=normalize(m.y[b],m.y[0],m.y.at(-1)),z=normalize(m.z[b][a],low,high);depth+=(x*Math.sin(az)+y*Math.cos(az))*Math.cos(el)+z*Math.sin(el);average+=z}
        faces.push({points:projected,depth:depth/4,level:(average/4+1)/2});
      }
      faces.sort((a,b)=>a.depth-b.depth);
      for(const face of faces){ctx.beginPath();face.points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();ctx.fillStyle="hsl("+(210-55*face.level)+" 54% "+(28+43*face.level)+"%)";ctx.fill();ctx.strokeStyle="rgba(13,22,32,.38)";ctx.lineWidth=.65;ctx.stroke()}
      ctx.lineWidth=1;
    }else{
      for(let j=0;j<m.y.length;j++)line(m.x.map((_,i)=>[i,j]),"#a9b9ff");
      for(let i=0;i<m.x.length;i++)line(m.y.map((_,j)=>[i,j]),"#7edbc3");
    }
    ctx.fillStyle="#a9b5cf";ctx.fillText("x : "+m.x[0]+" à "+m.x.at(-1),12,20);ctx.fillText("y : "+m.y[0]+" à "+m.y.at(-1),12,38);ctx.fillText("z : "+low.toPrecision(4)+" à "+high.toPrecision(4),12,56);
  }
  function zoom(f){if(!data)return;if(data.mesh){view.scale=Math.max(.2,Math.min(5,view.scale/f))}else{const {xmin,xmax,ymin,ymax}=view,cx=(xmin+xmax)/2,cy=(ymin+ymax)/2;const dx=(xmax-xmin)*f/2,dy=(ymax-ymin)*f/2;if(dx<1e-12||dy<1e-12||dx>1e14||dy>1e14)return;view={xmin:cx-dx,xmax:cx+dx,ymin:cy-dy,ymax:cy+dy}}render()}
  function reset(){if(!data)return;if(data.mesh){view={scale:1};az=.65;el=.7}else view={...initial};render()}
  function replay(){if(!data?.animated)return;cancelAnimationFrame(frame);let begin;function tick(now){if(!data?.animated)return;if(begin===undefined)begin=now;progress=Math.min(1,(now-begin)/4000);render();if(progress<1)frame=requestAnimationFrame(tick)}frame=requestAnimationFrame(tick)}
  canvas.addEventListener("pointerdown",e=>{if(!data)return;drag={x:e.clientX,y:e.clientY};canvas.setPointerCapture(e.pointerId)});
  canvas.addEventListener("pointermove",e=>{if(!drag||!data)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;drag={x:e.clientX,y:e.clientY};if(data.mesh){az+=dx*.012;el=Math.max(-1.3,Math.min(1.3,el+dy*.012))}else{const rect=canvas.getBoundingClientRect(),sx=-dx/rect.width*(view.xmax-view.xmin)*w/(w-2*p),sy=dy/rect.height*(view.ymax-view.ymin)*h/(h-2*p);view.xmin+=sx;view.xmax+=sx;view.ymin+=sy;view.ymax+=sy}render()});
  for(const name of ["pointerup","pointercancel","lostpointercapture"])canvas.addEventListener(name,()=>{drag=null});
  canvas.addEventListener("wheel",e=>{if(!data)return;e.preventDefault();zoom(e.deltaY>0?1.18:.85)},{passive:false});
  canvas.addEventListener("pointermove",e=>{if(!data||data.mesh||!readout||drag)return;const rect=canvas.getBoundingClientRect(),px=(e.clientX-rect.left)*w/rect.width,py=(e.clientY-rect.top)*h/rect.height;if(px<p||px>w-p||py<p||py>h-p){readout.textContent="";return}const x=view.xmin+(px-p)/(w-2*p)*(view.xmax-view.xmin),y=view.ymin+(h-p-py)/(h-2*p)*(view.ymax-view.ymin);readout.textContent="Coordonnées : x = "+x.toPrecision(5)+" ; y = "+y.toPrecision(5)});
  canvas.addEventListener("pointerleave",()=>{if(readout)readout.textContent=""});
  canvas.addEventListener("keydown",e=>{if(!data||!["+","-","=","ArrowLeft","ArrowRight","ArrowUp","ArrowDown","Home"].includes(e.key))return;e.preventDefault();if(e.key==="+"||e.key==="="){zoom(.8);return}if(e.key==="-"){zoom(1.25);return}if(e.key==="Home"){reset();return}const dx=e.key==="ArrowLeft"?-1:e.key==="ArrowRight"?1:0,dy=e.key==="ArrowDown"?-1:e.key==="ArrowUp"?1:0;if(data.mesh){az+=dx*.12;el=Math.max(-1.3,Math.min(1.3,el+dy*.12))}else{const sx=dx*(view.xmax-view.xmin)*.08,sy=dy*(view.ymax-view.ymin)*.08;view.xmin+=sx;view.xmax+=sx;view.ymin+=sy;view.ymax+=sy}render()});
  document.getElementById("zoomIn").onclick=()=>zoom(.75);
  document.getElementById("zoomOut").onclick=()=>zoom(1.33);
  document.getElementById("graphReset").onclick=reset;
  document.getElementById("replay").onclick=replay;
  document.getElementById("graphExport").onclick=()=>{if(!data)return;canvas.toBlob(blob=>{if(!blob)return;const url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="graphique.png";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)},"image/png")};
  function toggle(label,change){const b=document.createElement("button");b.type="button";b.textContent=label;b.setAttribute("aria-pressed","true");b.onclick=()=>{b.setAttribute("aria-pressed",String(change()));render();};controls.append(b);return b;}
  const gridToggle=toggle("Grille",()=>showGrid=!showGrid),pointsToggle=toggle("Marqueurs",()=>showPoints=!showPoints);
  const surfaceMode=document.createElement("button");surfaceMode.type="button";surfaceMode.textContent="Surface / maillage";surfaceMode.hidden=true;surfaceMode.setAttribute("aria-pressed","true");surfaceMode.onclick=()=>{solid=!solid;surfaceMode.setAttribute("aria-pressed",String(solid));render()};controls.append(surfaceMode);
  const csv=document.createElement("button");csv.type="button";csv.textContent="CSV";csv.onclick=()=>{if(!data)return;const rows=data.mesh?[["x","y","z"],...data.mesh.y.flatMap((y,j)=>data.mesh.x.map((x,i)=>[x,y,data.mesh.z[j][i]??""]))]:[["serie","x","y"],...data.curves.flatMap((c,i)=>c.points.map(([x,y])=>[i+1,x??"",y??""])),...data.scatter.map(([x,y])=>["observations",x,y])];const url=URL.createObjectURL(new Blob([rows.map(r=>r.join(",")).join("\n")],{type:"text/csv;charset=utf-8"})),a=document.createElement("a");a.href=url;a.download="graphique.csv";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};controls.append(csv);
  return {set,clear};
})();
