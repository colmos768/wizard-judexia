(function(){
  const path=(location.pathname||'/').replace(/\/+$/,'/')||'/';
  const isDash = (path==='/plantillas/'||path==='/plantillas');
  const $=(s,r=document)=>r.querySelector(s);
  const $$=(s,r=document)=>Array.from(r.querySelectorAll(s));

  if(!isDash){
    const stray = $('#jw-admin-cats'); if(stray) stray.remove();
    return;
  }

  // Quitar “Sin resultados” y “Mostrando: …” y cards con botón Usar
  $$('div,span,li,tr').forEach(n=>{
    const tt=(n.textContent||'').trim().toLowerCase();
    const hasUse = /(^|\s)usar(\s|$)/i.test(tt) || n.querySelector('a[href*="/plantillas/usar/"]');
    if (hasUse || tt.startsWith('mostrando:') || tt.startsWith('sin resultados')) n.remove();
  });

  const root = $('.container') || $('main') || document.body;

  let admin = $('#jw-admin-cats');
  if(!admin){
    admin=document.createElement('div');
    admin.id='jw-admin-cats';
    admin.className='card';
    admin.style.margin='12px 0 24px';
    admin.innerHTML='<div style="display:flex;align-items:center;gap:16px;padding:16px;"><div style="font-weight:700;font-size:1.1rem;">Gestión de categorías</div><a href="/categorias" class="btn btn-primary" style="margin-left:auto;">Administrar</a></div>';
    root.appendChild(admin);
  }

  let grid=$('#jw-cats-grid');
  if(!grid){ grid=document.createElement('div'); grid.id='jw-cats-grid'; root.appendChild(grid); }
  Object.assign(grid.style,{display:'grid',gap:'20px',gridTemplateColumns:'repeat(auto-fill, minmax(240px,1fr))',alignItems:'stretch'});
  grid.innerHTML='';

  fetch('/api/categorias',{headers:{'Cache-Control':'no-cache'}})
    .then(r=>r.ok?r.json():Promise.reject())
    .then(data=>{
      const raw=(data&&(data.categories||data.categorías))||[];
      const seen=new Set();
      const cats=raw.filter(c=>{const n=(c.name||c.nombre||'').trim(); if(!n||seen.has(n.toLowerCase())) return false; seen.add(n.toLowerCase()); return true;})
                    .sort((a,b)=>(a.name||a.nombre).localeCompare(b.name||b.nombre,'es',{sensitivity:'base'}));
      if(!cats.length){
        const d=document.createElement('div'); d.className='card'; d.style.padding='16px'; d.textContent='No hay categorías por el momento.'; grid.appendChild(d); return;
      }
      cats.forEach(c=>{
        const name=c.name||c.nombre||''; const count=c.count??c.contar??0; const k=name.toLowerCase();
        const icon=/famil/.test(k)?'👨‍👩‍👧':/civil/.test(k)?'⚖️':/labor/.test(k)?'🧳':/penal/.test(k)?'🚨':/contrat/.test(k)?'📄':/escrit/.test(k)?'✍️':'📁';
        const card=document.createElement('a');
        card.href='/categoria/'+encodeURIComponent(name);
        card.className='card';
        card.style.padding='18px'; card.style.textDecoration='none'; card.style.color='inherit';
        card.style.display='flex'; card.style.flexDirection='column'; card.style.justifyContent='space-between'; card.style.textAlign='center';
        card.innerHTML='<div style="font-size:36px;margin-bottom:8px">'+icon+'</div><div style="font-weight:700">'+name+'</div><div style="opacity:.7;margin:6px 0">'+count+' plantilla(s)</div><span class="btn">Abrir</span>';
        grid.appendChild(card);
      });
    })
    .catch(()=>{ const d=document.createElement('div'); d.className='card'; d.style.padding='16px'; d.textContent='No se pudieron cargar las categorías.'; grid.appendChild(d); });
})();
/* --- custom page title (blindado) --- */
document.addEventListener('DOMContentLoaded', function () {
  if (location.pathname.startsWith('/plantillas/')) {
    document.title = 'Judexia — Escritorio de Plantillas';
  }
});
/* --- end --- */
/* --- force title --- */
document.addEventListener('DOMContentLoaded', function () {
  if (location.pathname.startsWith('/plantillas/')) {
    document.title = 'judexia_wizard';
  }
});
/* --- end --- */
/* --- force category navigation --- */
document.addEventListener('DOMContentLoaded', () => {
  if (!location.pathname.startsWith('/plantillas/')) return;
  document.querySelectorAll('button, a').forEach(btn => {
    if (!/abrir/i.test(btn.textContent || '')) return;
    btn.addEventListener('click', (ev) => {
      ev.preventDefault();
      const card = btn.closest('[data-slug], .card, .categoria, div');
      let slug = card?.getAttribute?.('data-slug');
      if (!slug) {
        // fallback: toma el título dentro de la tarjeta
        const h = card?.querySelector?.('h3, h4, .title, .nombre, .name');
        slug = (h?.textContent || '').trim();
      }
      if (slug) {
        location.href = '/categoria/' + encodeURIComponent(slug);
      }
    }, { once:false });
  });
});
/* --- end --- */
