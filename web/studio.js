"use strict";
const $ = id => document.getElementById(id);
const all = selector => [...document.querySelectorAll(selector)];
const paths = {
  studio:"M3 4h7v7H3z M14 4h7v7h-7z M3 15h7v6H3z M14 15h7v6h-7z",
  chart:"M4 3v17h17 M9 15v-5 M14 15V5 M19 15V8",
  book:"M12 6c-4-3-8-2-10-1v14c3-1 7-1 10 1 3-2 7-2 10-1V5c-4-1-7-1-10 1v14",
  cpu:"M5 5h14v14H5z M9 9h6v6H9z M9 2v3 M15 2v3 M9 19v3 M15 19v3 M2 9h3 M2 15h3 M19 9h3 M19 15h3",
  moon:"M21 13A9 9 0 0 1 11 3a9.2 9.2 0 1 0 10 10Z",
  sun:"M16 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0 M12 2v2m0 16v2M2 12h2m16 0h2 M5 5l1.4 1.4M17.6 17.6 19 19M5 19l1.4-1.4M17.6 6.4 19 5",
  reset:"M3 11a9 9 0 1 1 2 7M3 5v6h6",
  download:"M12 3v12m-5-5 5 5 5-5 M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4",
  down:"m6 9 6 6 6-6",
  upload:"M12 16V3M7 8l5-5 5 5M4 14v5a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-5",
  move:"M3 12h18M12 3v18M6 9l-3 3 3 3M18 9l3 3-3 3M9 6l3-3 3 3M9 18l3 3 3-3",
  x:"M6 6l12 12M6 18 18 6",play:"M6 4.5a1 1 0 0 1 1.5-.9l13 7.5a1 1 0 0 1 0 1.8l-13 7.5a1 1 0 0 1-1.5-.9Z",
  pair:"M3 4h7v16H3zM14 4h7v16h-7z",split:"M12 2v20M8 5H3v14h5M16 5h5v14h-5",
  expand:"M8 4H4v4 M16 4h4v4 M8 20H4v-4 M16 20h4v-4",
  shrink:"M4 8h4V4M16 4v4h4M4 16h4v4M20 16h-4v4",
  image:"M3 4h18v16H3zM4 17l5-5 4 4 3-3 5 5M17 9a1.5 1.5 0 1 1-3 0 1.5 1.5 0 1 1 3 0",
  eye:"M2 12q10-16 20 0-10 16-20 0M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0",
  arrows:"M9 8l-4 4 4 4M15 8l4 4-4 4", clock:"M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 7v5l3 2",
  arrow:"M4 12h16m-6-6 6 6-6 6"
};
function icon(name) {
  return `<svg viewBox="0 0 24 24" fill="${name==="play"?"currentColor":"none"}" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${paths[name]}"/></svg>`;
}
all("[data-icon]").forEach(el=>el.innerHTML=icon(el.dataset.icon));
const names={lama:"LaMa",telea:"Telea",ns:"Navier–Stokes"};
const keys=Object.keys(names);
const fmt=(x,n=3)=>x==="inf"?"∞":x==null?"—":Number(x).toFixed(n).replace(".",",");
const state={
  photo:null,file:null,maskFile:null,maskSrc:null,maskShare:null,invert:false,
  pct:25,radius:3,method:"all",key:"lama",view:"pair",show:0,region:"mask",reference:true,
  box:null,results:{},saved:false,locked:false
};
let data, expPct=25, expRegion="mask", maskImage=null;
const pathFor=(id,pct,label)=>`/foto/${id}/${pct}/${label}.png`;
const sourceFor=p=>p.src || pathFor(p.id,25,"acuan");
function press(attr,value) {
  all(`[data-${attr}]`).forEach(b=>b.setAttribute("aria-pressed",b.dataset[attr]===String(value)));
}
function notice(message="") {
  $("notice").textContent=message;
  $("notice").hidden=!message;
}
function defaultBox(photo,pct) {
  const saved=photo.cases?.[pct];
  if(saved) return {x:saved.x,y:saved.y,side:saved.side};
  const side=Math.round(Math.sqrt(photo.w*photo.h*pct/100));
  return {side,x:Math.floor((photo.w-side)/2),y:Math.floor((photo.h-side)/2)};
}
function fits(photo,pct) {
  return defaultBox(photo,pct).side<=Math.min(photo.w,photo.h);
}
function choose(photo,pct=25,file=null) {
  if(state.locked) return;
  const valid=[pct,10,25,40].find(n=>fits(photo,n));
  if(!valid && !file) return;
  Object.assign(state,{photo,file,pct:valid || 10,maskFile:null,maskSrc:null,maskShare:null,
    box:defaultBox(photo,valid || 10),invert:false,key:"lama",reference:true,
    view:"pair",show:0,method:"all",radius:3});
  maskImage=null;
  $("thumb").src=$("original").src=sourceFor(photo);
  $("photoName").textContent=photo.name;
  $("fileInfo").textContent=`${photo.id?"Foto "+photo.id+" · ":""}${photo.w} × ${photo.h} px`;
  $("method").value="all";
  $("radius").value="3";
  $("reference").checked=true;
  $("scrub").value=50;
  $("slide").style.setProperty("--split","50%");
  refresh();
}
function refresh() {
  const s=state, c=s.photo.cases?.[s.pct];
  s.results={};
  s.saved=!!(c && !s.maskFile && c.x===s.box.x && c.y===s.box.y && s.radius===3);
  if(s.saved) {
    for(const key of keys) s.results[key]={src:pathFor(s.photo.id,s.pct,key),...c.scores[key]};
  } else {
    s.view="pair";
  }
  notice(!s.maskFile && !fits(s.photo,s.pct)?"Foto terlalu memanjang untuk mask persegi. Unggah mask yang sesuai.":"");
  render();
}
function settings() {
  const s=state;
  $("settings").disabled=s.locked;
  $("reset").disabled=s.locked;
  $("example").disabled=s.locked;
  $("sizes").hidden=!!s.maskFile;
  $("customMask").hidden=!s.maskFile;
  $("uploadmask").innerHTML=icon("upload")+(s.maskFile?"Ganti mask":"Unggah mask");
  $("maskName").textContent=s.maskFile?.name || "";
  $("invert").checked=s.invert;
  $("referenceRow").hidden=!!s.maskFile || !s.file;
  $("maskHint").innerHTML=s.maskFile?`Mask unggahan · ${fmt(s.maskShare,1)}% area`
    :s.view==="slide"?"Pilih tampilan berdampingan untuk menggeser mask."
    :s.show===1?"Hitam menandai bagian yang diisi."
    :s.show===2?"Tampilkan mask untuk menggesernya."
    :icon("move")+"Geser mask pada gambar kiri.";
  $("run").disabled=!s.maskFile && !fits(s.photo,s.pct);
  $("radius").style.setProperty("--value",`${(s.radius-1)/6*100}%`);
  $("radiusValue").textContent=s.radius+" px";
  $("radius").disabled=s.method==="lama";
  all("[data-radius]").forEach(b=>b.disabled=s.method==="lama");
  all("[data-pct]").forEach(b=>b.disabled=!fits(s.photo,+b.dataset.pct));
  press("pct",s.pct);press("radius",s.radius);
}
function layout() {
  if(!state.photo) return;
  const {w,h}=state.photo, stage=$("stage");
  const width=stage.clientWidth,height=stage.clientHeight;
  const pad=width<550?10:22, gap=parseFloat(getComputedStyle($("pair")).gap);
  function resize(id,space) {
    const scale=Math.min(space/w,(height-2*pad)/h);
    $(id).style.width=`${Math.max(1,Math.round(scale*w))}px`;
    $(id).style.height=`${Math.max(1,Math.round(scale*h))}px`;
  }
  resize("sourceframe",(width-2*pad-gap)/2);resize("outframe",(width-2*pad-gap)/2);
  resize("slide",width-pad*2);
}
new ResizeObserver(layout).observe($("stage"));

function drawMask() {
  const s=state,{w,h}=s.photo,canvas=$("overlay"),ctx=canvas.getContext("2d");
  canvas.width=w;canvas.height=h;
  canvas.style.cursor=(!s.maskFile && !s.locked && !s.show)?"move":"default";
  if(s.show===2) return;
  if(s.maskFile && maskImage) {
    ctx.drawImage(maskImage,0,0,w,h);
    const px=ctx.getImageData(0,0,w,h);
    for(let i=0;i<px.data.length;i+=4){
      const active=px.data[i]>127;
      px.data[i]=s.show?0:32;px.data[i+1]=s.show?0:90;px.data[i+2]=s.show?0:255;
      px.data[i+3]=active?(s.show?255:166):0;
    }
    ctx.putImageData(px,0,0);
    return;
  }
  if(!fits(s.photo,s.pct))return;
  const {x,y,side}=s.box;
  if(s.show===1) {ctx.fillStyle="black";ctx.fillRect(x,y,side,side);return}
  ctx.save();
  ctx.beginPath();ctx.rect(x,y,side,side);ctx.clip();
  ctx.fillStyle="rgba(35,92,245,.54)";ctx.fillRect(x,y,side,side);
  ctx.beginPath();
  for(let i=-side;i<side;i+=13){ctx.moveTo(x+i,y+side);ctx.lineTo(x+i+side,y)}
  ctx.lineWidth=1.3;ctx.strokeStyle="rgba(255,255,255,.23)";ctx.stroke();ctx.restore();
  ctx.strokeStyle="#fff";ctx.setLineDash([7,5]);ctx.lineWidth=2.3;ctx.strokeRect(x+1.5,y+1.5,side-3,side-3);
  ctx.setLineDash([]);ctx.save();ctx.translate(x+side/2,y+side/2);
  const scale=Math.min(1.85,side/40);
  ctx.scale(scale,scale);ctx.beginPath();ctx.arc(0,0,13,0,2*Math.PI);
  ctx.fillStyle="#184bdbde";ctx.fill();ctx.lineWidth=.65;ctx.strokeStyle="#ffffffaa";ctx.stroke();
  ctx.translate(-12,-12);ctx.strokeStyle="#fff";ctx.lineWidth=1.65;ctx.lineCap="round";ctx.lineJoin="round";
  ctx.stroke(new Path2D(paths.move));ctx.restore();
}
function setSrc(node,src) {
  if(!src) node.removeAttribute("src");
  else if(node.getAttribute("src")!==src) node.src=src;
}
function render() {
  const s=state, item=s.results[s.key], slide=s.view==="slide" && !!item;
  settings();
  press("key",s.key);
  press("view",slide?"slide":"pair");
  $("pair").hidden=slide;$("slide").hidden=!slide;
  $("output").hidden=$("afterlabel").hidden=!item;
  $("empty").hidden=!!item;
  if(!item) {
    const pending=s.locked && !$("working").hidden;
    $("empty").innerHTML=pending
      ? `<i class="spinner"></i><strong>Menunggu ${names[s.key]}</strong><span>${Object.keys(s.results).length?"Klik tab metode lain untuk melihat hasil yang sudah siap.":"Gambar sedang diproses di CPU."}</span>`
      : `${icon("image")}<strong>Belum ada hasil</strong><span>Jalankan inpainting untuk melihat hasil.</span>`;
  }
  $("beforelabel").textContent=s.show===0?(s.maskFile?"Mask unggahan":`Mask ${s.pct}%`):s.show===1?"Masukan":"Sumber";
  $("afterlabel").textContent="Hasil "+names[s.key];
  setSrc($("output"),item?.src);
  if(slide){
    setSrc($("oldslide"),sourceFor(s.photo));setSrc($("newslide"),item.src);
    $("slideleft").textContent=s.maskFile || !s.reference?"Sumber":"Acuan";
    $("slideright").textContent=names[s.key];
  }
  $("visibility").hidden=slide;
  $("visibility").innerHTML=icon("eye")+["Lihat masukan","Lihat sumber","Tampilkan mask"][s.show];
  $("resultInfo").innerHTML=item ?
    `${icon("clock")}<b>${fmt(item.seconds,3)} dtk</b><span class="sep"></span>${s.saved?"Hasil tersimpan":"Hasil demo"}`
    :s.locked?"Sedang diproses":"Menunggu proses";
  $("download").disabled=!Object.keys(s.results).length;
  document.querySelector('[data-view="slide"]').disabled=!item;
  for(const b of all("[data-key]")){
    b.disabled=(s.method!=="all" && s.method!==b.dataset.key && !s.results[b.dataset.key]) ||
               (s.locked && !s.results[b.dataset.key] && s.key!==b.dataset.key);
  }
  layout();drawMask();renderMetrics();downloads();
}
function moveTo(x,y) {
  const s=state, box=s.box;
  if(s.locked || s.maskFile || s.show || !fits(s.photo,s.pct)) return;
  const left=Math.round(Math.min(s.photo.w-box.side,Math.max(0,x)));
  const top=Math.round(Math.min(s.photo.h-box.side,Math.max(0,y)));
  if(left===box.x && top===box.y)return;
  box.x=left;box.y=top;
  if(Object.keys(s.results).length || s.photo.cases?.[s.pct]?.x===left) refresh();
  else drawMask();
}
let drag;
function coords(e) {
  const r=$("overlay").getBoundingClientRect(),p=state.photo;
  return [(e.clientX-r.left)*p.w/r.width,(e.clientY-r.top)*p.h/r.height];
}
$("overlay").onpointerdown=e=>{
  if(state.locked || state.maskFile || state.show) return;
  const [x,y]=coords(e),b=state.box;
  const inside=x>=b.x && y>=b.y && x<=b.x+b.side && y<=b.y+b.side;
  drag=inside?[x-b.x,y-b.y]:[b.side/2,b.side/2];
  $("overlay").setPointerCapture(e.pointerId);
  moveTo(x-drag[0],y-drag[1]);
};
$("overlay").onpointermove=e=>{
  if(!drag)return;
  const [x,y]=coords(e);
  moveTo(x-drag[0],y-drag[1]);
};
$("overlay").onlostpointercapture=()=>drag=null;
$("overlay").onkeydown=e=>{
  const d={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];
  if(d){e.preventDefault();const n=e.shiftKey?10:1;moveTo(state.box.x+d[0]*n,state.box.y+d[1]*n)}
};
$("visibility").onclick=()=>{state.show=(state.show+1)%3;render()};
$("scrub").oninput=e=>$("slide").style.setProperty("--split",e.target.value+"%");
function expand() {
  const enabled=$("preview").classList.toggle("expanded");
  $("expand").innerHTML=icon(enabled?"shrink":"expand");
  $("expand").title=enabled?"Keluar dari layar penuh":"Perbesar tampilan";
  $("expand").setAttribute("aria-label",$("expand").title);layout();
}
$("expand").onclick=expand;
document.addEventListener("keydown",e=>{
  if(e.key==="Escape"){
    if($("preview").classList.contains("expanded"))expand();
    closeDownloads();
  }
});
function setRadius(radius) {
  if(radius===state.radius) return;
  state.radius=radius;$("radius").value=radius;refresh();
}
$("radius").oninput=e=>setRadius(+e.target.value);
all("[data-radius]").forEach(b=>b.onclick=()=>setRadius(+b.dataset.radius));
all("[data-pct]").forEach(b=>b.onclick=()=>{
  state.pct=+b.dataset.pct;state.box=defaultBox(state.photo,state.pct);
  state.show=0;refresh();
});
$("method").onchange=e=>{
  state.method=e.target.value;
  if(state.method!=="all")state.key=state.method;
  if(!state.results[state.key])state.view="pair";
  render();
};
$("reference").onchange=e=>{state.reference=e.target.checked;refresh()};
$("reset").onclick=()=>choose(state.photo,25,state.file);
function selectMethod(key) {
  state.key=key;
  if(!state.results[key])state.view="pair";
  render();
}
all("[data-key]").forEach(b=>b.onclick=()=>selectMethod(b.dataset.key));
all("[data-view]").forEach(b=>b.onclick=()=>{state.view=b.dataset.view;render()});
function photoList(container, photos, pct) {
  container.replaceChildren();
  for(const photo of photos) {
    const b=document.createElement("button");
    b.innerHTML=`<img alt="" src="${sourceFor(photo)}"><small>${photo.id}</small><span></span>`;
    b.querySelector("span").textContent=photo.name;
    b.classList.toggle("active",photo.id===state.photo?.id);
    b.disabled=state.locked;
    b.onclick=()=>{
      $("picker").close();
      choose(photo,pct);location.hash="studio";window.scrollTo(0,0);
    };
    container.append(b);
  }
}
$("source").onclick=()=>{photoList($("photos"),data.photos,state.pct);$("picker").showModal()};
$("guide").onclick=()=>$("help").showModal();
all("[data-close]").forEach(b=>b.onclick=()=>b.closest("dialog").close());
all("dialog").forEach(d=>d.addEventListener("click",e=>{
  const r=d.getBoundingClientRect();
  if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close();
}));
$("example").onclick=()=>{
  $("help").close();location.hash="studio";choose(data.photos.find(p=>p.id==="02"),40);window.scrollTo(0,0);
};
function theme(mode){
  document.documentElement.dataset.theme=mode;
  $("theme").innerHTML=icon(mode==="dark"?"sun":"moon");
  localStorage.setItem("theme",mode);
}
theme(localStorage.getItem("theme") || "light");
$("theme").onclick=()=>theme(document.documentElement.dataset.theme==="dark"?"light":"dark");
function downloads() {
  const box=$("downloads");
  box.replaceChildren();
  for(const key of [state.key,...keys.filter(k=>k!==state.key)]) {
    const item=state.results[key];
    if(!item)continue;
    const a=document.createElement("a");
    a.href=item.src;
    a.download=`${state.photo.id || "foto"}_${state.maskFile?"mask":state.pct}_${key}${key==="lama"?"":"_r"+state.radius}.png`;
    a.textContent=names[key]+" · PNG";
    box.append(a);
  }
}
function closeDownloads(){
  $("downloads").hidden=true;$("download").setAttribute("aria-expanded","false");
}
$("download").onclick=()=>{
  $("downloads").hidden=!$("downloads").hidden;
  $("download").setAttribute("aria-expanded",!$("downloads").hidden);
};
document.addEventListener("click",e=>{if(!e.target.closest("#download")) closeDownloads()});

function postBody(photo,file,mask,invert) {
  const form=new FormData();
  if(file)form.append("foto",file);
  else form.append("id",photo.id);
  if(mask)form.append("mask",mask);
  form.append("invert",invert?"1":"0");
  return form;
}
async function post(endpoint,form) {
  const r=await fetch("/api/"+endpoint,{method:"POST",body:form,headers:{"X-Inpaint":"studio"}});
  if(!r.ok){
    const body=await r.json().catch(()=>({}));
    throw Error(body.error || "Gagal memproses gambar. Periksa server lokal.");
  }
  return r;
}
async function preview(file,mask,invert=false) {
  if(state.locked) return;
  state.locked=true;settings();
  notice();
  try {
    const r=await post("pratinjau",postBody(state.photo,file,mask,invert));
    const info=await r.json();
    if(mask) {
      const im=new Image(); im.src=info.mask;await im.decode();
      maskImage=im;
      Object.assign(state,{maskFile:mask,maskSrc:info.mask,maskShare:info.share,
        invert,show:0,view:"pair"});
      refresh();
    } else {
      state.locked=false;
      choose({...info,name:file.name,id:""},25,file);
    }
  } catch(err){notice(err.message)}
  finally{state.locked=false;settings()}
}
$("fromDisk").onclick=()=>{$("picker").close();$("photoFile").click()};
$("upload").onclick=()=>$("photoFile").click();
$("uploadmask").onclick=()=>$("maskFile").click();
$("photoFile").onchange=e=>{
  const f=e.target.files[0];if(f)preview(f,null);e.target.value="";
};
$("maskFile").onchange=e=>{
  const f=e.target.files[0];if(f)preview(state.file,f);e.target.value="";
};
$("invert").onchange=e=>preview(state.file,state.maskFile,e.target.checked);
$("removeMask").onclick=()=>{
  Object.assign(state,{maskFile:null,maskSrc:null,invert:false,show:0});maskImage=null;refresh();
};

async function run() {
  const s=state;
  if(s.locked)return;
  const form=postBody(s.photo,s.file,s.maskFile,s.invert);
  for(const key of ["pct","radius","method"])form.append(key,s[key]);
  form.append("x",s.box.x);form.append("y",s.box.y);form.append("reference",s.reference?"1":"0");
  notice();
  const start=performance.now(),previous=s.results,oldSaved=s.saved;
  let progress=false,done=false;
  s.locked=true;s.results={};s.saved=false;s.view="pair";
  if(s.method!=="all") s.key=s.method;
  $("working").hidden=false;$("elapsed").textContent="";
  $("workText").textContent="Menyiapkan masukan";
  $("run").innerHTML='<i class="spinner"></i>Memproses…';
  const timer=setInterval(()=>{$("elapsed").textContent=Math.floor((performance.now()-start)/1000)+" dtk"},500);
  render();
  if(matchMedia("(max-width: 900px)").matches)$("preview").scrollIntoView({block:"start"});
  function receive(msg){
    if(msg.stage==="run")$("workText").textContent=`Menjalankan ${names[msg.method]}`;
    if(msg.stage==="image"){
      progress=true;
      s.results[msg.method]={src:msg.src,seconds:msg.seconds};
      render();
    }
    if(msg.stage==="score")$("workText").textContent="Menghitung metrik";
    if(msg.stage==="metrics"){
      Object.assign(s.results[msg.method],msg.scores);renderMetrics();
    }
    if(msg.stage==="warning")notice(msg.message);
    if(msg.stage==="done")done=true;
  }
  try{
    const r=await post("proses",form),reader=r.body.getReader(),decoder=new TextDecoder();
    let buffer="";
    while(true){
      const chunk=await reader.read();
      if(chunk.done) break;
      buffer+=decoder.decode(chunk.value,{stream:true});
      const lines=buffer.split("\n");buffer=lines.pop();
      for(const line of lines)if(line)receive(JSON.parse(line));
    }
    if(!done)throw Error("Proses terputus. Periksa terminal lalu coba kembali.");
  }catch(err){notice(err.message)}
  finally{
    if(!progress){s.results=previous;s.saved=oldSaved}
    if(!s.results[s.key] && Object.keys(s.results).length)s.key=Object.keys(s.results)[0];
    clearInterval(timer);s.locked=false;
    $("working").hidden=true;$("run").innerHTML=icon("play")+"Jalankan inpainting";
    render();if(location.hash==="#eksperimen")renderExperiment();
  }
}
$("run").onclick=run;

function compareTable(rows,region,clickable=false) {
  const columns=["psnr_"+region,"ssim_"+region,"lpips_"+region,"seconds"];
  const winners=columns.map((col,i)=>{
    const values=keys.map(k=>rows[k]?.[col]).filter(x=>x!=null).map(x=>x==="inf"?Infinity:+x);
    if(values.length!==3)return null;
    return (i<2?Math.max:Math.min)(...values);
  });
  return `<table><thead><tr><th>Metode</th><th>PSNR (dB) ↑</th><th>SSIM ↑</th><th>LPIPS ↓</th><th>Waktu (dtk) ↓</th></tr></thead><tbody>${keys.map(k=>{
    const row=rows[k];
    const style=clickable && row?`data-row="${k}" class="${state.key===k?"selected":""}"`:"";
    return `<tr ${style}><td><span><i class="dot ${k}"></i>${names[k]}</span></td>${columns.map((col,i)=>{
      const x=row?.[col],best=x!=null && winners[i]===(x==="inf"?Infinity:+x);
      return `<td class="${best?"best":""}">${fmt(x,i===0?2:3)}</td>`;
    }).join("")}</tr>`;
  }).join("")}</tbody></table>`;
}
function renderMetrics() {
  const s=state;
  press("region",s.region);
  $("scores").innerHTML=compareTable(s.results,s.region,true);
  all("[data-row]").forEach(row=>row.onclick=()=>selectMethod(row.dataset.row));
  $("scoreNote").textContent=s.maskFile || !s.reference?
    "Hanya durasi ditampilkan. Pengukuran kualitas memerlukan foto acuan utuh dan mask persegi buatan studio.":
    s.saved?"Angka berasal dari eksperimen tersimpan untuk satu foto pada CPU. Panah menunjukkan arah nilai yang lebih baik.":
    !Object.keys(s.results).length&&!s.locked?"Jalankan inpainting untuk menghitung hasil dengan pengaturan ini.":
    "Durasi demo dihitung tanpa waktu pemuatan model dan evaluasi kualitas. Tanda pisah berarti nilai belum tersedia.";
  $("regions").hidden=!!s.maskFile || !s.reference;
}
all("#regions button").forEach(b=>b.onclick=()=>{
  state.region=b.dataset.region;renderMetrics();
});
function renderExperiment() {
  const subset=$("subset").value;
  const photos=data.photos.filter(p=>subset==="semua" || p.pilot===(subset==="uji_awal"));
  const chosen=row=>row.kelompok===subset && Number(row.percent)===expPct;
  const rows=Object.fromEntries(data.summary.filter(chosen).map(r=>[r.method,r]));
  $("summary").innerHTML=compareTable(rows,expRegion);
  $("expCaption").textContent=`${photos.length} foto · Mask ${expPct}% · ${expRegion==="mask"?"Area mask":"Foto penuh"} · CPU · Uji sementara`;
  const radii=data.radii.filter(chosen);
  $("ablation").innerHTML=`<table><thead><tr><th>Radius</th><th>PSNR ↑</th><th>SSIM ↑</th><th>LPIPS ↓</th><th>Detik ↓</th></tr></thead><tbody>${radii.map(r=>
    `<tr><td>${r.radius} px</td><td>${fmt(r["psnr_"+expRegion],2)}</td><td>${fmt(r["ssim_"+expRegion])}</td><td>${fmt(r["lpips_"+expRegion])}</td><td>${fmt(r.seconds)}</td></tr>`
  ).join("")}</tbody></table>`;
  const count=data.votes.reduce((a,v)=>a+Number(v.respons),0);
  $("voteCaption").textContent=`Survei lengkap · ${data.votes[0].respons} respons × ${data.votes.length} soal · ${count} pilihan. Filter eksperimen tidak mengubah rekap survei.`;
  $("votes").innerHTML=keys.map(k=>{
    const n=data.votes.reduce((a,v)=>a+Number(v[k]),0),pct=100*n/count;
    return `<div class="vote"><span>${names[k]}</span><div class="track"><b class="dot ${k}" style="width:${pct}%"></b></div><span>${n} · ${fmt(pct,1)}%</span></div>`;
  }).join("");
  press("exp",expPct);press("region",expRegion);photoList($("gallery"),photos,expPct);
}
all("[data-exp]").forEach(b=>b.onclick=()=>{expPct=Number(b.dataset.exp);renderExperiment()});
all("#expregions button").forEach(b=>b.onclick=()=>{expRegion=b.dataset.region;renderExperiment()});
$("subset").onchange=renderExperiment;
$("back").onclick=()=>location.hash="studio";
function navigate() {
  if(!data)return;
  const exp=location.hash==="#eksperimen";
  $("navexp").removeAttribute("aria-current");$("navstudio").removeAttribute("aria-current");
  $(exp?"navexp":"navstudio").setAttribute("aria-current","page");
  $("experiment").hidden=!exp;$("workspace").hidden=exp;
  if(exp)renderExperiment();else render();
  window.scrollTo(0,0);
}
window.addEventListener("hashchange",navigate);
async function init(){
  try{
    const response=await fetch("/api/data");
    if(!response.ok) throw Error("Data tidak tersedia");
    data=await response.json();
    choose(data.photos.find(p=>p.id==="09")||data.photos[0],25);
    $("loading").hidden=true;
    navigate();
  }catch(err){
    console.error(err);
    $("loading").hidden=false;
    $("loading").textContent="Gagal membuka studio. Periksa server dan folder results/sementara, lalu muat ulang halaman.";
  }
}
init();
