"use strict";
const Graph=(()=>{
  const canvas=document.getElementById("graph"),ctx=canvas.getContext("2d");
  const controls=document.getElementById("graphControls"),legend=document.getElementById("graphLegend");
  const palette=["#a9b9ff","#f7a963","#7edbc3","#ed9dce","#e3d879"];
  let data=null,view=null,initial=null,az=.65,el=.7,drag=null,frame=0,progress=1;
  const w=canvas.width,h=canvas.height,p=50;
  function clear(){cancelAnimationFrame(frame);frame=0;data=null;drag=null;canvas.hidden=true;controls.hidden=true;legend.replaceChildren()}
  function set(result){
    clear();
    const curves=result.curves||(result.points?[{label:result.text,points:result.points}]:[]);
    if(!curves.length&&!result.surface)return;
    data={curves,mesh:result.surface,markers:result.markers||[],scatter:result.scatter||[],equalAxes:!!result.equalAxes,animated:!!result.animation};
    canvas.hidden=false;controls.hidden=false;az=.65;el=.7;progress=1;
    document.getElementById("replay").hidden=!data.animated;
    if(!data.mesh){
      const all=curves.flatMap(c=>c.points).concat(data.scatter,data.markers);
      const xs=all.map(p=>p[0]).filter(Number.isFinite),ys=all.map(p=>p[1]).filter(Number.isFinite);
      let xmin=Math.min(...xs),xmax=Math.max(...xs),ymin=ys.length?Math.min(...ys):-1,ymax=ys.length?Math.max(...ys):1;
      if(xmin===xmax){xmin-=1;xmax+=1}if(ymin===ymax){ymin-=1;ymax+=1}
      if(data.equalAxes){const cx=(xmin+xmax)/2,cy=(ymin+ymax)/2;const units=Math.max((xmax-xmin)/(w-2*p),(ymax-ymin)/(h-2*p))*1.15;initial={xmin:cx-units*(w-2*p)/2,xmax:cx+units*(w-2*p)/2,ymin:cy-units*(h-2*p)/2,ymax:cy+units*(h-2*p)/2}}else{const dy=(ymax-ymin)*.07;initial={xmin,xmax,ymin:ymin-dy,ymax:ymax+dy}}view={...initial};
      curves.forEach((c,i)=>{const label=document.createElement("span");label.textContent="● "+c.label;label.style.color=palette[i%palette.length];legend.append(label)});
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
    for(let i=0;i<=5;i++){const x=xmin+(xmax-xmin)*i/5,y=ymin+(ymax-ymin)*i/5;ctx.beginPath();ctx.moveTo(X(x),p);ctx.lineTo(X(x),h-p);ctx.moveTo(p,Y(y));ctx.lineTo(w-p,Y(y));ctx.stroke();ctx.fillText(x.toPrecision(3),X(x)-15,h-p+18);ctx.fillText(y.toPrecision(3),4,Y(y)+4)}
    ctx.save();ctx.beginPath();ctx.rect(p,p,w-2*p,h-2*p);ctx.clip();
    ctx.strokeStyle="#7e8eaa";ctx.beginPath();if(xmin<=0&&xmax>=0){ctx.moveTo(X(0),p);ctx.lineTo(X(0),h-p)}if(ymin<=0&&ymax>=0){ctx.moveTo(p,Y(0));ctx.lineTo(w-p,Y(0))}ctx.stroke();
    data.curves.forEach((c,i)=>{ctx.strokeStyle=palette[i%palette.length];ctx.lineWidth=2;ctx.beginPath();let last=null;
      for(const [x,y] of c.points){if(!Number.isFinite(y)){last=null;continue}if(last===null||(!data.equalAxes&&Math.abs(Y(y)-Y(last))>h*.65))ctx.moveTo(X(x),Y(y));else ctx.lineTo(X(x),Y(y));last=y}ctx.stroke()});
    ctx.fillStyle="#f7a963";for(const [x,y] of data.scatter){if(!Number.isFinite(x)||!Number.isFinite(y))continue;ctx.beginPath();ctx.arc(X(x),Y(y),4,0,Math.PI*2);ctx.fill()}
    const marks=[...data.markers];if(data.animated){const pts=data.curves[0].points;marks.push(pts[Math.round(progress*(pts.length-1))])}
    ctx.fillStyle="#fff";for(const [x,y] of marks){ctx.beginPath();ctx.arc(X(x),Y(y),5,0,Math.PI*2);ctx.fill()}ctx.restore();
    for(const [x,y] of data.markers){if(x>=xmin&&x<=xmax&&y>=ymin&&y<=ymax){ctx.fillStyle="#fff";ctx.fillText("("+x.toPrecision(4)+", "+y.toPrecision(4)+")",X(x)+8,Y(y)-8)}}
  }
  function render3d(){
    const m=data.mesh,zs=m.z.flat().filter(Number.isFinite);if(!zs.length)return;
    const low=Math.min(...zs),high=Math.max(...zs),scale=125*view.scale;
    function project(x,y,z){const u=x*Math.cos(az)-y*Math.sin(az),v=x*Math.sin(az)+y*Math.cos(az);return [w/2+scale*u,h/2+scale*(v*Math.sin(el)-z*Math.cos(el))]}
    const normalize=(v,min,max)=>max===min?0:2*(v-min)/(max-min)-1;
    function vertex(i,j){const z=m.z[j][i];return Number.isFinite(z)?project(normalize(m.x[i],m.x[0],m.x.at(-1)),normalize(m.y[j],m.y[0],m.y.at(-1)),normalize(z,low,high)):null}
    function line(indices,color){ctx.strokeStyle=color;ctx.beginPath();let active=false;for(const [i,j] of indices){const v=vertex(i,j);if(!v){active=false;continue}if(active)ctx.lineTo(...v);else ctx.moveTo(...v);active=true}ctx.stroke()}
    for(let j=0;j<m.y.length;j++)line(m.x.map((_,i)=>[i,j]),"#a9b9ff");
    for(let i=0;i<m.x.length;i++)line(m.y.map((_,j)=>[i,j]),"#7edbc3");
    ctx.fillStyle="#a9b5cf";ctx.fillText("x : "+m.x[0]+" à "+m.x.at(-1),12,20);ctx.fillText("y : "+m.y[0]+" à "+m.y.at(-1),12,38);ctx.fillText("z : "+low.toPrecision(4)+" à "+high.toPrecision(4),12,56);
  }
  function zoom(f){if(!data)return;if(data.mesh){view.scale=Math.max(.2,Math.min(5,view.scale/f))}else{const {xmin,xmax,ymin,ymax}=view,cx=(xmin+xmax)/2,cy=(ymin+ymax)/2;const dx=(xmax-xmin)*f/2,dy=(ymax-ymin)*f/2;if(dx<1e-12||dy<1e-12||dx>1e14||dy>1e14)return;view={xmin:cx-dx,xmax:cx+dx,ymin:cy-dy,ymax:cy+dy}}render()}
  function reset(){if(!data)return;if(data.mesh){view={scale:1};az=.65;el=.7}else view={...initial};render()}
  function replay(){if(!data?.animated)return;cancelAnimationFrame(frame);let begin;function tick(now){if(!data?.animated)return;if(begin===undefined)begin=now;progress=Math.min(1,(now-begin)/4000);render();if(progress<1)frame=requestAnimationFrame(tick)}frame=requestAnimationFrame(tick)}
  canvas.addEventListener("pointerdown",e=>{if(!data)return;drag={x:e.clientX,y:e.clientY};canvas.setPointerCapture(e.pointerId)});
  canvas.addEventListener("pointermove",e=>{if(!drag||!data)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;drag={x:e.clientX,y:e.clientY};if(data.mesh){az+=dx*.012;el=Math.max(-1.3,Math.min(1.3,el+dy*.012))}else{const rect=canvas.getBoundingClientRect(),sx=-dx/rect.width*(view.xmax-view.xmin)*w/(w-2*p),sy=dy/rect.height*(view.ymax-view.ymin)*h/(h-2*p);view.xmin+=sx;view.xmax+=sx;view.ymin+=sy;view.ymax+=sy}render()});
  for(const name of ["pointerup","pointercancel","lostpointercapture"])canvas.addEventListener(name,()=>{drag=null});
  canvas.addEventListener("wheel",e=>{if(!data)return;e.preventDefault();zoom(e.deltaY>0?1.18:.85)},{passive:false});
  document.getElementById("zoomIn").onclick=()=>zoom(.75);
  document.getElementById("zoomOut").onclick=()=>zoom(1.33);
  document.getElementById("graphReset").onclick=reset;
  document.getElementById("replay").onclick=replay;
  document.getElementById("graphExport").onclick=()=>{if(!data)return;canvas.toBlob(blob=>{if(!blob)return;const url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="graphique.png";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)},"image/png")};
  return {set,clear};
})();
