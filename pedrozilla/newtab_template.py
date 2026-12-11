"""Plantilla HTML de la nueva pestaña, generada con los tokens del tema."""

TEMPLATE = r"""
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Nueva pestaña · __BRAND__</title>
<style>
__CSS_VARS__
*{box-sizing:border-box}
html,body{margin:0;min-height:100%;font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--text)}
body{min-height:100vh;overflow-x:hidden;background:var(--bg)}
button,input{font:inherit}
button{cursor:pointer}

/* --- Fondo ------------------------------------------------------------- */
.wallpaper{position:fixed;inset:0;z-index:-2;background:var(--wallpaper);background-size:cover;background-position:center;transform:scale(1.02)}
.wallpaper:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 40%,var(--shadow-color))}

/* --- Barra superior translúcida ---------------------------------------- */
.topbar{width:min(960px,calc(100% - var(--space-4) * 2));height:54px;margin:var(--space-3) auto 0;display:flex;align-items:center;gap:var(--space-2);position:relative}
.pill,.searchbox,.toolbtn{
  border:1px solid var(--glass-border);background:var(--glass);
  backdrop-filter:blur(18px) saturate(1.15);-webkit-backdrop-filter:blur(18px) saturate(1.15);
  box-shadow:var(--shadow);color:var(--text);
}
.pill{height:38px;border-radius:var(--radius-md);padding:0 var(--space-3);display:flex;align-items:center;gap:var(--space-2);font-size:13px;font-weight:650;white-space:nowrap}
.work-menu{position:relative}
.work-options{display:none;position:absolute;top:45px;left:0;min-width:180px;padding:var(--space-2);background:var(--surface-elevated);border:1px solid var(--border);border-radius:var(--radius-md);box-shadow:var(--shadow);z-index:5}
.work-options.open{display:block;animation:pop .13s ease-out}
.work-options button{display:block;width:100%;border:0;background:transparent;text-align:left;padding:9px 10px;border-radius:var(--radius-sm);color:var(--text);font-size:13px}
.work-options button:hover{background:var(--hover)}
.searchbox{height:38px;border-radius:var(--radius-pill);display:flex;align-items:center;gap:var(--space-2);padding:0 var(--space-3);flex:1;min-width:80px}
.searchbox:focus-within{border-color:var(--accent);box-shadow:0 0 0 3px var(--focus-ring)}
.searchbox span{color:var(--text-muted);font-size:16px}
.searchbox input{border:0;outline:0;background:transparent;width:100%;font-size:13px;color:var(--text)}
.searchbox input::placeholder{color:var(--text-muted)}
.tools{display:flex;gap:var(--space-1);align-items:center}
.toolbtn{width:34px;height:34px;border:0;border-radius:var(--radius-sm);color:var(--text-muted);background:var(--glass);font-size:16px}
.toolbtn:hover,.pill:hover{background:var(--surface-elevated);color:var(--text)}
.avatar{width:34px;height:34px;border-radius:var(--radius-pill);border:2px solid var(--glass-border);background:transparent;display:grid;place-items:center;overflow:hidden;margin-left:var(--space-1)}
.avatar img{width:100%;height:100%;object-fit:contain;display:block}

/* --- Contenido --------------------------------------------------------- */
main{width:min(960px,calc(100% - var(--space-4) * 2));margin:var(--space-5) auto 60px}
.hero{display:flex;justify-content:center;padding:0 0 var(--space-5)}
.hero-panel{
  text-align:center;padding:var(--space-4) var(--space-5);
  background:var(--glass);border:1px solid var(--glass-border);
  border-radius:var(--radius-lg);box-shadow:var(--shadow);
  backdrop-filter:blur(20px) saturate(1.15);-webkit-backdrop-filter:blur(20px) saturate(1.15);
}
.clock{font-size:clamp(48px,6vw,58px);font-weight:650;letter-spacing:-3px;line-height:1.12;color:var(--text);text-shadow:0 2px 22px var(--shadow-color)}
.date-line{margin-top:var(--space-1);font-size:12px;color:var(--text-muted);font-weight:500}
.greeting{margin-top:var(--space-2);font-size:13px;color:var(--text)}
.weather{display:inline-flex;gap:6px;align-items:center;margin-left:var(--space-2);color:var(--text-muted)}
.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:var(--space-3);align-items:start}
.card{
  background:var(--glass);border:1px solid var(--glass-border);border-radius:var(--radius-lg);
  box-shadow:var(--shadow);backdrop-filter:blur(19px) saturate(1.15);-webkit-backdrop-filter:blur(19px) saturate(1.15);
  padding:var(--space-3);display:flex;flex-direction:column;overflow:hidden;
}
.card-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:var(--space-2);color:var(--text-muted)}
.card-title{display:flex;align-items:center;gap:7px;font-size:10px;letter-spacing:.045em;font-weight:750}
.count{font-size:10px;color:var(--text-muted)}
.item-list{display:flex;flex-direction:column;gap:3px}
.note-item,.reminder-item,.link-item{display:flex;align-items:center;gap:var(--space-2);min-height:29px;padding:4px 5px;border-radius:var(--radius-sm);font-size:12px;color:var(--text)}
.note-item:hover,.reminder-item:hover,.link-item:hover{background:var(--hover)}
.note-item .txt,.reminder-item .txt{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1}
.note-item.done .txt,.reminder-item.done .txt{text-decoration:line-through;color:var(--text-muted)}
.meta{font-size:9px;color:var(--text-muted);white-space:nowrap;max-width:96px;overflow:hidden;text-overflow:ellipsis}
.check{width:13px;height:13px;border:1px solid var(--border);border-radius:4px;flex:none;display:grid;place-items:center;color:var(--accent-text);font-size:9px;background:var(--surface-elevated);padding:0}
.done .check{background:var(--accent);border-color:var(--accent)}
.remove{opacity:0;border:0;background:transparent;color:var(--text-muted);padding:2px 4px;font-size:14px}
.remove.always{opacity:1}
.note-item:hover .remove,.reminder-item:hover .remove,.link-item:hover .remove{opacity:1}
.add-row{display:flex;align-items:center;gap:6px;border:0;background:transparent;color:var(--text-muted);font-size:11px;padding:var(--space-2) 4px 2px;width:100%;text-align:left}
.add-row:hover{color:var(--accent)}
.link-item{min-height:39px;text-decoration:none;color:var(--text)}
.site-icon{width:19px;height:19px;border-radius:6px;background:var(--surface-elevated);display:grid;place-items:center;font-size:11px;font-weight:800;flex:none;color:var(--accent)}
.link-meta{display:flex;flex-direction:column;min-width:0;flex:1;gap:1px}
.link-name{font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.link-url{font-size:10px;color:var(--text-muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.section-add{grid-column:1/-1;text-align:left;margin-top:var(--space-1)}
.section-add button{border:1px solid var(--glass-border);background:var(--glass);color:var(--text);padding:8px 12px;border-radius:var(--radius-sm);font-size:12px;box-shadow:var(--shadow);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px)}
.section-add button:hover{background:var(--surface-elevated)}
.empty{font-size:11px;color:var(--text-muted);padding:8px 4px}

/* --- Modales y avisos -------------------------------------------------- */
.modal-backdrop{position:fixed;inset:0;background:var(--shadow-color);backdrop-filter:blur(5px);-webkit-backdrop-filter:blur(5px);display:none;align-items:center;justify-content:center;padding:20px;z-index:20}
.modal-backdrop.open{display:flex}
.modal{width:min(390px,100%);background:var(--surface-elevated);border:1px solid var(--border);border-radius:var(--radius-lg);padding:var(--space-5);box-shadow:var(--shadow);animation:pop .14s ease-out}
.modal h2{font-size:17px;margin:0 0 var(--space-3);color:var(--text)}
.modal label{display:block;font-size:11px;color:var(--text-muted);margin:10px 0 5px}
.modal input{width:100%;padding:10px 11px;border:1px solid var(--border);border-radius:var(--radius-sm);outline:0;background:var(--bg);color:var(--text);font-size:13px}
.modal input:focus{border-color:var(--accent);box-shadow:0 0 0 3px var(--focus-ring)}
.modal-actions{display:flex;justify-content:flex-end;gap:var(--space-2);margin-top:var(--space-3)}
.modal-actions button{border:1px solid transparent;border-radius:var(--radius-sm);padding:9px 13px;font-size:12px}
.cancel{background:var(--hover);color:var(--text)}
.save{background:var(--accent);color:var(--accent-text);font-weight:650}
.toast{position:fixed;bottom:22px;left:50%;transform:translate(-50%,15px);opacity:0;pointer-events:none;background:var(--surface-elevated);color:var(--text);border:1px solid var(--border);padding:10px 15px;border-radius:var(--radius-md);font-size:12px;transition:.22s;z-index:30;box-shadow:var(--shadow)}
.toast.show{opacity:1;transform:translate(-50%,0)}
@keyframes pop{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:translateY(0)}}
@media(max-width:850px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.tools .optional{display:none}}
@media(max-width:520px){.topbar{gap:6px}.pill{padding:0 9px}.tools{gap:0}.toolbtn{width:29px}.avatar{display:none}.grid{grid-template-columns:1fr}.hero{padding-top:var(--space-4)}.hero-panel{padding:var(--space-3)}.section-add{grid-column:1}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
</head>
<body>
<div class="wallpaper"></div>
<header class="topbar">
  <div class="work-menu">
    <button class="pill" id="workBtn">🗂 <span id="workspaceName">__WORKSPACE__</span> <span style="font-size:10px">⌄</span></button>
    <div class="work-options" id="workOptions">
      <button data-work="Work">💼 Work</button><button data-work="Personal">🏡 Personal</button><button data-work="Study">📚 Study</button><button data-work="Create">＋ Nuevo espacio…</button>
    </div>
  </div>
  <div class="searchbox"><span>⌕</span><input id="search" placeholder="Buscar en la web o filtrar accesos…" autocomplete="off"></div>
  <div class="tools">
    <button class="toolbtn optional" title="Deshacer" id="undoBtn">↶</button>
    <button class="toolbtn optional" title="Rehacer" id="redoBtn">↷</button>
    <button class="toolbtn" title="Historial" id="historyBtn">◷</button>
    <button class="toolbtn optional" title="Atajos" id="shortcutsBtn">⌘</button>
    <button class="toolbtn" title="Ajustes" id="settingsBtn">⚙</button>
  </div>
  <div class="avatar" title="PedroZilla"><img src="__AVATAR__" alt="Pedrozilla"></div>
</header>

<main>
  <section class="hero">
    <div class="hero-panel">
      <div class="clock" id="clock">09:41</div>
      <div class="date-line"><span id="date">Lunes, 23 de noviembre</span><span class="weather">☁ <span id="weatherText">Tu espacio personal</span></span></div>
      <div class="greeting" id="greeting">Buenos días.</div>
    </div>
  </section>
  <section class="grid" id="grid">
    <article class="card" data-section="notes">
      <div class="card-head"><div class="card-title">♧ NOTAS</div><span class="count" id="notesCount">0</span></div>
      <div class="item-list" id="notesList"></div>
      <button class="add-row" data-add="note">＋ Añadir una nota</button>
    </article>
    <article class="card" data-section="reminders">
      <div class="card-head"><div class="card-title">♧ RECORDATORIOS</div><span class="count" id="remindersCount">0</span></div>
      <div class="item-list" id="remindersList"></div>
      <button class="add-row" data-add="reminder">＋ Añadir recordatorio</button>
    </article>
    <article class="card" data-section="build">
      <div class="card-head"><div class="card-title">◆ BUILD</div><span class="count" id="buildCount">0</span></div>
      <div class="item-list" id="buildList"></div>
      <button class="add-row" data-add="build">＋ Añadir enlace</button>
    </article>
    <article class="card" data-section="daily">
      <div class="card-head"><div class="card-title">✦ DAILY</div><span class="count" id="dailyCount">0</span></div>
      <div class="item-list" id="dailyList"></div>
      <button class="add-row" data-add="daily">＋ Añadir enlace</button>
    </article>
    <div class="section-add"><button id="newSection">＋ Nueva sección</button></div>
  </section>
</main>

<div class="modal-backdrop" id="modalBackdrop">
  <div class="modal" role="dialog" aria-modal="true">
    <h2 id="modalTitle">Añadir elemento</h2>
    <div id="modalFields"></div>
    <div class="modal-actions"><button class="cancel" id="cancelModal">Cancelar</button><button class="save" id="saveModal">Guardar</button></div>
  </div>
</div>
<div class="toast" id="toast"></div>
<script>
__QWEBCHANNEL_JS__
window.pedrozilla = undefined;
if (typeof qt !== 'undefined' && qt.webChannelTransport) {
  new QWebChannel(qt.webChannelTransport, function(channel){
    window.pedrozilla = channel.objects.pedrozilla;
    try { hydrateFromBridge(); } catch(e) {}
  });
}
</script>
<script>
/* Diseño de la nueva pestaña integrado con el puente de Pedrozilla. */
const $ = s => document.querySelector(s);
const PZ = __CONFIG_JSON__;
const defaults = {
  notes:[{text:"Lanzamiento: terminar la lista de comprobación",done:true},{text:"Objetivos semanales: revisar el progreso",done:false},{text:"Ideas de contenido: preparar borradores",done:false},{text:"Actualizar PedroZilla",done:false}],
  reminders:[{text:"Reunión de equipo",meta:"Cada lunes a las 10:00",done:false},{text:"Publicar entrada del blog",meta:"Esta semana",done:true},{text:"Revisar analíticas",meta:"Viernes",done:true},{text:"Preparar próxima versión",meta:"Mañana",done:false}],
  build:(PZ.shortcuts.length ? PZ.shortcuts : [{name:"GitHub",url:"https://github.com",icon:"●"},{name:"Linear",url:"https://linear.app",icon:"◆"},{name:"Vercel",url:"https://vercel.com",icon:"▲"},{name:"Loom",url:"https://loom.com",icon:"▣"},{name:"Figma",url:"https://figma.com",icon:"✿"}]),
  daily:(PZ.recent.length ? PZ.recent : [{name:"Gmail",url:"https://mail.google.com",icon:"M"},{name:"Calendar",url:"https://calendar.google.com",icon:"▦"},{name:"Slack",url:"https://slack.com",icon:"✣"},{name:"Notion",url:"https://notion.so",icon:"N"}]),
  sections:[]
};
let state = load();
let pending = null;
let undoStack = [], redoStack = [];
function load(){
  try{
    const saved = PZ.prefs && PZ.prefs["dashboard"];
    if (saved) return {...defaults,...(typeof saved === "string" ? JSON.parse(saved) : saved)};
  }catch(e){}
  try{
    const raw = localStorage.getItem("pedrozilla-dashboard");
    if (raw) return {...defaults,...JSON.parse(raw)};
  }catch(e){}
  return JSON.parse(JSON.stringify(defaults));
}
function hydrateFromBridge(){
  if (!window.pedrozilla || !window.pedrozilla.getDashboard) return;
  try{
    window.pedrozilla.getDashboard(function(raw){
      if (!raw) return;
      try{
        const data = typeof raw === "string" ? JSON.parse(raw) : raw;
        if (data && typeof data === "object" && Object.keys(data).length){
          state = {...defaults, ...data};
          render();
        }
      }catch(e){}
    });
  }catch(e){}
}
function persist(){
  if (!PZ.prefs || typeof PZ.prefs !== "object") PZ.prefs = {};
  PZ.prefs["dashboard"] = JSON.stringify(state);
  if (window.pedrozilla && window.pedrozilla.setNewTabPrefs) {
    try{ window.pedrozilla.setNewTabPrefs(JSON.stringify(PZ.prefs)); }catch(e){}
  }
  if (window.pedrozilla && window.pedrozilla.setDashboard) {
    try{ window.pedrozilla.setDashboard(JSON.stringify(state)); return; }catch(e){}
  }
  try{
    localStorage.setItem("pedrozilla-newtab-prefs", JSON.stringify(PZ.prefs));
    localStorage.setItem("pedrozilla-dashboard", JSON.stringify(state));
  }catch(e){}
}
function snapshot(){undoStack.push(JSON.stringify(state));if(undoStack.length>30)undoStack.shift();redoStack=[]}
function toast(msg){const t=$("#toast");t.textContent=msg;t.classList.add("show");setTimeout(()=>t.classList.remove("show"),1800)}
function escapeHTML(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
function renderList(type){
 const list=$("#"+type+"List"),items=state[type]||[];
 $("#"+type+"Count").textContent=items.length;
 list.innerHTML=items.length?"":"<div class='empty'>Todavía no hay elementos</div>";
 items.forEach((item,i)=>{
  if(type==="notes"||type==="reminders"){
   const el=document.createElement("div");el.className=(type==="notes"?"note-item":"reminder-item")+(item.done?" done":"");
   el.innerHTML=`<button class="check" aria-label="Marcar">${item.done?"✓":""}</button><span class="txt" title="${escapeHTML(item.text)}">${escapeHTML(item.text)}</span>${type==="reminders"&&item.meta?`<small class="meta" title="${escapeHTML(item.meta)}">${escapeHTML(item.meta)}</small>`:""}<button class="remove" aria-label="Eliminar">×</button>`;
   el.querySelector(".check").onclick=()=>{snapshot();item.done=!item.done;persist();render()};
   el.querySelector(".remove").onclick=()=>{snapshot();state[type].splice(i,1);persist();render()};
   list.append(el);
  }else{
   const a=document.createElement("a");a.className="link-item";a.href=item.url;a.target="_blank";a.rel="noopener noreferrer";
   a.innerHTML=`<span class="site-icon">${escapeHTML(item.icon||item.name.slice(0,1).toUpperCase())}</span><span class="link-meta"><span class="link-name" title="${escapeHTML(item.name)}">${escapeHTML(item.name)}</span><span class="link-url" title="${escapeHTML(item.url)}">${escapeHTML(item.url.replace(/^https?:\/\//,""))}</span></span><button class="remove" aria-label="Eliminar">×</button>`;
   a.querySelector(".remove").onclick=e=>{e.preventDefault();e.stopPropagation();snapshot();state[type].splice(i,1);persist();render()};
   list.append(a);
  }
 });
}
function render(){
 ["notes","reminders","build","daily"].forEach(renderList);
 const grid=$("#grid");
 grid.querySelectorAll(".custom-card").forEach(e=>e.remove());
 (state.sections||[]).forEach((s,i)=>{
  const card=document.createElement("article");card.className="card custom-card";
  card.innerHTML=`<div class="card-head"><div class="card-title">${escapeHTML(s.icon||"✧")} ${escapeHTML(s.name.toUpperCase())}</div><button class="remove always" aria-label="Eliminar sección">×</button></div><div class="item-list"></div><button class="add-row">＋ Añadir enlace</button>`;
  card.querySelector(".remove").onclick=()=>{snapshot();state.sections.splice(i,1);persist();render()};
  card.querySelector(".add-row").onclick=()=>openModal("link",`Enlace para ${s.name}`,item=>{snapshot();s.items=s.items||[];s.items.push(item);persist();render()});
  const list=card.querySelector(".item-list");
  (s.items||[]).forEach((it,j)=>{const a=document.createElement("a");a.className="link-item";a.href=it.url;a.target="_blank";a.rel="noopener noreferrer";a.innerHTML=`<span class="site-icon">${escapeHTML(it.icon||"↗")}</span><span class="link-meta"><span class="link-name" title="${escapeHTML(it.name)}">${escapeHTML(it.name)}</span><span class="link-url" title="${escapeHTML(it.url)}">${escapeHTML(it.url)}</span></span>`;list.append(a)});
  grid.insertBefore(card,grid.querySelector(".section-add"));
 });
}
function tick(){
 const d=new Date(),h=d.getHours(),m=String(d.getMinutes()).padStart(2,"0");
 $("#clock").textContent=String(h).padStart(2,"0")+":"+m;
 $("#date").textContent=new Intl.DateTimeFormat("es-ES",{weekday:"long",day:"numeric",month:"long"}).format(d);
 $("#greeting").textContent=(h<12?"Buenos días":h<20?"Buenas tardes":"Buenas noches")+".";
}
tick();setInterval(tick,10000);render();
function openModal(kind,title,callback){
 pending={kind,callback};$("#modalTitle").textContent=title;
 let fields="";
 if(kind==="note")fields='<label>Nota</label><input id="fText" placeholder="Escribe tu nota…" maxlength="180" autofocus>';
 if(kind==="reminder")fields='<label>Recordatorio</label><input id="fText" placeholder="¿Qué necesitas recordar?" maxlength="120"><label>Cuándo (opcional)</label><input id="fMeta" placeholder="Mañana, viernes, 15:00…">';
 if(kind==="link")fields='<label>Nombre</label><input id="fName" placeholder="Nombre del sitio"><label>Dirección web</label><input id="fUrl" placeholder="https://ejemplo.com"><label>Icono o inicial (opcional)</label><input id="fIcon" placeholder="↗" maxlength="3">';
 if(kind==="section")fields='<label>Nombre de la sección</label><input id="fName" placeholder="Por ejemplo: DESIGN"><label>Icono (opcional)</label><input id="fIcon" placeholder="✧" maxlength="3">';
 $("#modalFields").innerHTML=fields;$("#modalBackdrop").classList.add("open");
 setTimeout(()=>$("#modalFields input")?.focus(),50);
}
function closeModal(){$("#modalBackdrop").classList.remove("open");pending=null}
$("#cancelModal").onclick=closeModal;
$("#modalBackdrop").onclick=e=>{if(e.target.id==="modalBackdrop")closeModal()};
$("#saveModal").onclick=()=>{
 if(!pending)return;const k=pending.kind,cb=pending.callback;
 if(k==="note"||k==="reminder"){const text=$("#fText").value.trim();if(!text)return toast("Escribe algo primero");cb(k==="note"?{text,done:false}:{text,meta:$("#fMeta").value.trim(),done:false})}
 else if(k==="link"){const name=$("#fName").value.trim();let url=$("#fUrl").value.trim();if(!name||!url)return toast("Completa el nombre y la dirección");if(!/^[a-zA-Z][a-zA-Z\d+.-]*:/.test(url))url="https://"+url;try{new URL(url)}catch(e){return toast("La dirección no parece válida")}cb({name,url,icon:$("#fIcon").value.trim()||name[0].toUpperCase()})}
 else if(k==="section"){const name=$("#fName").value.trim();if(!name)return toast("Escribe un nombre");cb({name,icon:$("#fIcon").value.trim()||"✧",items:[]})}
 closeModal();render();toast("Guardado");
};
document.querySelectorAll("[data-add]").forEach(b=>b.onclick=()=>{const t=b.dataset.add;openModal(t,t==="note"?"Añadir nota":t==="reminder"?"Nuevo recordatorio":"Añadir enlace",item=>{snapshot();if(t==="build"||t==="daily")state[t].push(item);else state[t].push(item);persist()})});
$("#newSection").onclick=()=>openModal("section","Crear sección",s=>{snapshot();state.sections.push(s);persist()});
$("#workspaceName").textContent = PZ.workspace || "Personal";
$("#workOptions").innerHTML = "";
(PZ.workspaces||[]).forEach(function(name){
  const b=document.createElement("button"); b.dataset.work=name;
  b.textContent=name === PZ.workspace ? "✓ "+name : name;
  $("#workOptions").append(b);
});
const createWork=document.createElement("button");
createWork.dataset.work="create"; createWork.textContent="＋ Gestionar espacios…";
$("#workOptions").append(createWork);
$("#workBtn").onclick=()=>$("#workOptions").classList.toggle("open");
function bindWorkButtons(){
  document.querySelectorAll("[data-work]").forEach(b=>b.onclick=()=>{
    const val = b.dataset.work || "";
    if ((val === "create" || val.toLowerCase()==="create") && window.pedrozilla && window.pedrozilla.openWorkspaces){
      try{window.pedrozilla.openWorkspaces(); $("#workOptions").classList.remove("open"); return;}catch(e){}
    }
    toast("Cambia de espacio desde el menú de PedroZilla.");
    $("#workOptions").classList.remove("open");
  });
}
bindWorkButtons();
document.addEventListener("click",e=>{if(!e.target.closest(".work-menu"))$("#workOptions").classList.remove("open")});
function runSearch(q){
  q=(q||"").trim(); if(!q) return;
  const looksLikeUrl=/^https?:\/\//i.test(q)||(/^[\w-]+(\.[\w-]+)+(\/.*)?$/i.test(q)&&!q.includes(" "));
  const target=looksLikeUrl?(/^https?:\/\//i.test(q)?q:"https://"+q):PZ.searchTemplate.replace("{query}",encodeURIComponent(q));
  if (window.pedrozilla && window.pedrozilla.search) { try { window.pedrozilla.search(q); return; } catch(e) {} }
  location.href = target;
}
$("#search").addEventListener("keydown",e=>{if(e.key==="Enter"){ runSearch(e.target.value); }});
$("#search").addEventListener("input",e=>{const q=e.target.value.toLowerCase();document.querySelectorAll(".link-item").forEach(el=>{el.style.display=!q||el.textContent.toLowerCase().includes(q)?"":"none"})});
$("#undoBtn").onclick=()=>{if(!undoStack.length)return toast("Nada que deshacer");redoStack.push(JSON.stringify(state));state=JSON.parse(undoStack.pop());persist();render();toast("Cambio deshecho")};
$("#redoBtn").onclick=()=>{if(!redoStack.length)return toast("Nada que rehacer");undoStack.push(JSON.stringify(state));state=JSON.parse(redoStack.pop());persist();render();toast("Cambio restaurado")};
$("#historyBtn").onclick=()=>{ if(window.pedrozilla&&window.pedrozilla.openHistory){try{window.pedrozilla.openHistory();return;}catch(e){}} toast("El historial completo está disponible desde PedroZilla."); };
$("#shortcutsBtn").onclick=()=>{ $("#search").focus(); toast("Escribe y pulsa Enter para buscar."); };
$("#settingsBtn").onclick=()=>{ if(window.pedrozilla&&window.pedrozilla.openSettings){try{window.pedrozilla.openSettings();return;}catch(e){}} toast("Ajustes: menú Pedrozilla → HERRAMIENTAS → Ajustes"); };
document.addEventListener("keydown",e=>{if(e.key==="Escape")closeModal();if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="k"){e.preventDefault();$("#search").focus()}});
</script>
</body>
</html>
"""
