"use strict";
const MoleculeView=(()=>{
  function layout(model){
    const atoms=model?.atoms,bonds=model?.bonds;
    if(!Array.isArray(atoms)||!Array.isArray(bonds)||atoms.length<1||atoms.length>40)throw Error("Structure hors limites.");
    const n=atoms.length,allowed=new Set(["C","N","O","F","Cl","Br","I"]);
    if(atoms.some(a=>!allowed.has(a.element)||!Number.isInteger(a.hydrogens)||a.hydrogens<0||a.hydrogens>4))throw Error("Atome non valide.");
    if(bonds.some(b=>!Array.isArray(b)||b.length!==3||!Number.isInteger(b[0])||!Number.isInteger(b[1])||b[0]<0||b[1]<0||b[0]>=n||b[1]>=n||b[0]===b[1]||![1,2,3].includes(b[2])))throw Error("Liaison non valide.");
    if(n===1)return [[0,0]];
    const radius=Math.max(1,n/6);
    let p=atoms.map((_,i)=>[radius*Math.cos(2*Math.PI*i/n),radius*Math.sin(2*Math.PI*i/n)]);
    for(let iter=0;iter<240;iter++){
      const force=p.map(()=>[0,0]);
      for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){
        const dx=p[i][0]-p[j][0],dy=p[i][1]-p[j][1],d2=Math.max(.02,dx*dx+dy*dy),k=.10/(d2*Math.sqrt(d2));
        force[i][0]+=k*dx;force[i][1]+=k*dy;force[j][0]-=k*dx;force[j][1]-=k*dy;
      }
      for(const [i,j] of bonds){
        const dx=p[j][0]-p[i][0],dy=p[j][1]-p[i][1],d=Math.max(.01,Math.hypot(dx,dy)),k=.9*(d-1)/d;
        force[i][0]+=k*dx;force[i][1]+=k*dy;force[j][0]-=k*dx;force[j][1]-=k*dy;
      }
      const dt=.10*(1-iter/300);
      p=p.map(([x,y],i)=>[x+dt*Math.max(-2,Math.min(2,force[i][0]-.01*x)),y+dt*Math.max(-2,Math.min(2,force[i][1]-.01*y))]);
    }
    return p;
  }
  function draw(model){
    const points=layout(model),ns="http://www.w3.org/2000/svg";
    const el=(name,attrs={})=>{const a=document.createElementNS(ns,name);for(const [k,v] of Object.entries(attrs))a.setAttribute(k,String(v));return a};
    const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]),minX=Math.min(...xs),maxX=Math.max(...xs),minY=Math.min(...ys),maxY=Math.max(...ys);
    const scale=Math.min(88,560/Math.max(1,maxX-minX),340/Math.max(1,maxY-minY)),w=(maxX-minX)*scale+100,h=(maxY-minY)*scale+100;
    const pos=points.map(([x,y])=>[(x-minX)*scale+50,(y-minY)*scale+50]);
    const svg=el("svg",{viewBox:"0 0 "+w+" "+h,role:"img","aria-label":"Schéma de connectivité moléculaire en deux dimensions",class:"molecule-svg"});
    const title=el("title");title.textContent="Schéma topologique : hydrogènes indiqués sur les atomes, géométrie non physique.";svg.append(title);
    for(const [i,j,order] of model.bonds){
      const [x,y]=pos[i],[u,v]=pos[j],dx=u-x,dy=v-y,len=Math.hypot(dx,dy)||1;
      for(let k=0;k<order;k++){
        const offset=(k-(order-1)/2)*5,ox=-dy/len*offset,oy=dx/len*offset;
        svg.append(el("line",{x1:x+ox,y1:y+oy,x2:u+ox,y2:v+oy,stroke:"currentColor","stroke-width":2,"stroke-linecap":"round"}));
      }
    }
    const colors={C:"#d4def2",N:"#91b8ff",O:"#ff9a9a",F:"#83dbaa",Cl:"#83dbaa",Br:"#ffc38b",I:"#c8a9ff"};
    model.atoms.forEach((a,i)=>{
      const [x,y]=pos[i],label=a.element+(a.hydrogens?"H"+(a.hydrogens>1?a.hydrogens:""):"");
      svg.append(el("rect",{x:x-label.length*5-5,y:y-12,width:label.length*10+10,height:24,rx:5,fill:"#10182a"}));
      const text=el("text",{x,y:y+5,"text-anchor":"middle","font-size":15,"font-family":"system-ui",fill:colors[a.element]});text.textContent=label;svg.append(text);
    });
    return svg;
  }
  return {layout,draw};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=MoleculeView;
