/* Minispiele der Statistikseite – wird von index.html erst beim Öffnen von „Spiele“ geladen.
   Nutzt Hilfen aus index.html (el, $, n, head, recBox, tourBox, GSTOP, CTX, …). Neue Spiele: Funktion hier + GAMES.push + REC_GAMES/GNAME in index.html. */
// ---------- Redstone-Rätsel ----------
function gRedstone(root,done){let stop=0,lvl=0,solved=0;const T0=Date.now(),LIM=90;const rot=m=>((m<<1)|(m>>3))&15,DIR=[[-1,0,1,4],[0,1,2,8],[1,0,4,1],[0,-1,8,2]];
  const info=el("p","",root,"ex"),wrap=el("div","",root);let tm=setInterval(()=>{if(stop)return;const left=LIM-Math.floor((Date.now()-T0)/1000);info.textContent=`⏱️ ${Math.max(0,left)} s · gelöst: ${solved}`;if(left<=0){clearInterval(tm);stop=1;done(solved)}},250);
  const level=()=>{const N=Math.min(4+Math.floor(lvl/2),7),M=Array.from({length:N},()=>Array(N).fill(0));let path;
    for(let t=0;t<200&&!path;t++){const r0=Math.floor(Math.random()*N),seen=new Set([r0+",0"]),P=[[r0,0]];
      const dfs=()=>{const[r,c]=P[P.length-1];if(c===N-1&&P.length>=N+1)return true;for(const d of [...DIR].sort(()=>Math.random()-.5)){const R=r+d[0],C=c+d[1];if(R<0||C<0||R>=N||C>=N||seen.has(R+","+C))continue;seen.add(R+","+C);P.push([R,C]);if(dfs())return true;P.pop()}return false};
      if(dfs())path=P}
    const onP=new Set(path.map(p=>p+""));path.forEach(([r,c],i)=>{let m=0;const pr=i?path[i-1]:[r,c-1],nx=i<path.length-1?path[i+1]:[r,c+1];for(const q of [pr,nx])DIR.forEach(d=>{if(q[0]===r+d[0]&&q[1]===c+d[1])m|=d[2]});M[r][c]=m});
    const P3=[5,10,3,6,12,9,7,11,13,14];for(let r=0;r<N;r++)for(let c=0;c<N;c++){if(!onP.has(r+","+c))M[r][c]=P3[Math.floor(Math.random()*P3.length)];for(let k=Math.floor(Math.random()*4);k--;)M[r][c]=rot(M[r][c])}
    const src=path[0][0],lamp=path[path.length-1][0];
    const draw=()=>{wrap.replaceChildren();const pw=new Set(),q=[];if(M[src][0]&8){pw.add(src+",0");q.push([src,0])}
      while(q.length){const[r,c]=q.shift();DIR.forEach(d=>{if(!(M[r][c]&d[2]))return;const R=r+d[0],C=c+d[1];if(R<0||C<0||R>=N||C>=N||pw.has(R+","+C)||!(M[R][C]&d[3]))return;pw.add(R+","+C);q.push([R,C])})}
      const win=pw.has(lamp+","+(N-1))&&(M[lamp][N-1]&2),g=el("div","",wrap);g.style.cssText=`display:grid;grid-template-columns:28px repeat(${N},minmax(0,1fr)) 28px;gap:3px;max-width:${N*58+60}px;margin:8px auto`;
      for(let r=0;r<N;r++){el("div",r===src?"🔋":"",g).style.cssText="display:flex;align-items:center;justify-content:center;font-size:20px";
        for(let c=0;c<N;c++){const m=M[r][c],on=pw.has(r+","+c),b=el("button","",g);b.style.cssText="aspect-ratio:1;padding:0;border:1px solid var(--ln);border-radius:6px;background:var(--pn);cursor:pointer";b.setAttribute("aria-label","Leitung drehen");
          const col=on?"#ff3b30":"#5a2a2a",L=[["M50 50 L50 0",1],["M50 50 L100 50",2],["M50 50 L50 100",4],["M50 50 L0 50",8]].filter(x=>m&x[1]).map(x=>`<path d="${x[0]}" stroke="${col}" stroke-width="16" stroke-linecap="round"/>`).join("");
          b.innerHTML=`<svg viewBox="0 0 100 100" width="100%" height="100%">${L}<circle cx="50" cy="50" r="10" fill="${col}"/></svg>`;b.onclick=()=>{if(stop||win)return;M[r][c]=rot(M[r][c]);draw()}}
        el("div",r===lamp?(win?"💡":"⚫"):"",g).style.cssText="display:flex;align-items:center;justify-content:center;font-size:20px"}
      if(win){solved++;lvl++;setTimeout(()=>{if(!stop)level()},500)}};draw()};
  el("p","Drehe die Leitungen (antippen), bis der Strom von der Batterie 🔋 die Lampe erreicht. Löse so viele Rätsel wie möglich in 90 Sekunden!",root,"hmi");level();
  return()=>{stop=1;clearInterval(tm)}}
// ---------- Lore-Snake ----------
function gSnake(root,done){let stop=0;const W=16,cv=el("canvas","",root),x=cv.getContext("2d"),info=el("p","Punkte: 0",root,"ex");cv.width=cv.height=480;cv.style.cssText="width:100%;max-width:420px;display:block;margin:8px auto;border-radius:10px;touch-action:none;background:#1b2a1b";
  const ORE=[["🪨",1,"#444"],["⚙️",2,"#c9b29a"],["🟨",3,"#e8c547"],["💎",5,"#4ee2ec"]];let S=[[8,8],[7,8],[6,8]],dir=[1,0],nd=[1,0],pts=0,ore,spd=170,t;
  const place=()=>{let p;do p=[Math.floor(Math.random()*W),Math.floor(Math.random()*W)];while(S.some(s=>s[0]===p[0]&&s[1]===p[1]));const r=Math.random();ore=[...p,ORE[r<.5?0:r<.8?1:r<.95?2:3]]};place();
  const setD=d=>{if(d[0]===-dir[0]&&d[1]===-dir[1])return;nd=d};
  const key=e=>{const m={ArrowUp:[0,-1],w:[0,-1],ArrowDown:[0,1],s:[0,1],ArrowLeft:[-1,0],a:[-1,0],ArrowRight:[1,0],d:[1,0]}[e.key];if(m){e.preventDefault();setD(m)}};addEventListener("keydown",key);
  let sx,sy;cv.onpointerdown=e=>{sx=e.clientX;sy=e.clientY};cv.onpointerup=e=>{const dx=e.clientX-sx,dy=e.clientY-sy;if(Math.abs(dx)+Math.abs(dy)<20)return;setD(Math.abs(dx)>Math.abs(dy)?[Math.sign(dx),0]:[0,Math.sign(dy)])};
  const pad=el("div","",root);pad.style.cssText="display:grid;grid-template-columns:repeat(3,56px);gap:6px;justify-content:center";[["",0],["▲",[0,-1]],["",0],["◀",[-1,0]],["▼",[0,1]],["▶",[1,0]]].forEach(([l,d])=>{const b=el("button",l,pad,"fnb");if(!d)b.style.visibility="hidden";else b.onclick=()=>setD(d)});
  const c=cv.width/W,draw=()=>{x.fillStyle="#1b2a1b";x.fillRect(0,0,cv.width,cv.height);x.strokeStyle="rgba(255,255,255,.05)";for(let i=1;i<W;i++){x.beginPath();x.moveTo(i*c,0);x.lineTo(i*c,cv.height);x.moveTo(0,i*c);x.lineTo(cv.width,i*c);x.stroke()}
    x.font=`${c*.8}px serif`;x.textAlign="center";x.textBaseline="middle";x.fillText(ore[2][0],ore[0]*c+c/2,ore[1]*c+c/2+2);
    S.forEach(([a,b],i)=>{x.fillStyle=i?"#8a6a3f":"#b0b0b0";x.fillRect(a*c+3,b*c+3,c-6,c-6);if(!i){x.fillStyle="#555";x.fillRect(a*c+6,b*c+c-10,c-12,4)}else{x.fillStyle="#c9a227";x.fillRect(a*c+c/2-2,b*c+3,4,c-6)}})};
  const step=()=>{if(stop)return;dir=nd;const h=[S[0][0]+dir[0],S[0][1]+dir[1]];if(h[0]<0||h[1]<0||h[0]>=W||h[1]>=W||S.some(s=>s[0]===h[0]&&s[1]===h[1])){stop=1;removeEventListener("keydown",key);return done(pts)}
    S.unshift(h);if(h[0]===ore[0]&&h[1]===ore[1]){pts+=ore[2][1];info.textContent=`Punkte: ${pts}`;place();spd=Math.max(70,spd-4)}else S.pop();draw();t=setTimeout(step,spd)};
  el("p","Steuere die Lore mit Pfeiltasten, Wischen oder den Knöpfen. Kohle 1, Eisen 2, Gold 3, Diamant 5 Punkte. Nicht gegen die Wand oder die eigenen Schienen fahren!",root,"hmi");draw();t=setTimeout(step,600);
  return()=>{stop=1;clearTimeout(t);removeEventListener("keydown",key)}}
// ---------- Craftle ----------
const CI={P:["Brett","#b8945f"],S:["Stock","#8a6a3f"],C:["Bruchstein","#7d7d7d"],I:["Eisen","#d8d8d8"],G:["Gold","#f1c40f"],D:["Diamant","#4ee2ec"],K:["Kohle","#333333"],F:["Faden","#eeeeee"],R:["Redstone","#d62e2e"],
  L:["Glas","#a9e4f5"],W:["Wolle","#f7f7f7"],B:["Buch","#8b3a2f"],T:["Stein","#9a9a9a"],A:["Papier","#f5f0dc"],Z:["Zuckerrohr","#7cc36b"],H:["Weizen","#d9b44a"],E:["Ei","#f3e5c9"],M:["Milch","#ffffff"],U:["Zucker","#fafafa"],N:["Feuerstein","#555555"],X:["Feder","#dddddd"],O:["Obsidian","#2b1d3d"]};
const CR=[["Werkbank",["PP","PP"]],["Fackel",["K","S"]],["Truhe",["PPP","P.P","PPP"]],["Ofen",["CCC","C.C","CCC"]],["Holzspitzhacke",["PPP",".S.",".S."]],["Steinschwert",["C","C","S"]],["Eisenschwert",["I","I","S"]],
  ["Diamantspitzhacke",["DDD",".S.",".S."]],["Eisenaxt",["II","IS",".S"],1],["Bogen",[".SF","S.F",".SF"],1],["Angel",["..S",".SF","S.F"],1],["Eimer",["I.I",".I."]],["Schere",[".I","I."],1],["Kompass",[".I.","IRI",".I."]],["Uhr",[".G.","GRG",".G."]],
  ["Bett",["WWW","PPP"]],["Bücherregal",["PPP","BBB","PPP"]],["Papier",["ZZZ"]],["Brot",["HHH"]],["Kuchen",["MMM","UEU","HHH"]],["Pfeil",["N","S","X"]],["Kolben",["PPP","CIC","CRC"]],["Redstone-Fackel",["R","S"]],["Glasscheibe",["LLL","LLL"]],
  ["Schild",["PIP","PPP",".P."]],["Leiter",["S.S","SSS","S.S"]],["Zaun",["PSP","PSP"]],["Holztür",["PP","PP","PP"]],["Eisenhelm",["III","I.I"]],["Eisenbrustpanzer",["I.I","III","III"]],["Steinziegel",["TT","TT"]],["Zaubertisch",[".B.","DOD","OOO"]],["Goldhelm",["GGG","G.G"]],["Stöcke",["P","P"]]];
const cNorm=g=>{let r0=3,c0=3;g.forEach((v,i)=>{if(v){r0=Math.min(r0,Math.floor(i/3));c0=Math.min(c0,i%3)}});const o=Array(9).fill("");g.forEach((v,i)=>{if(v)o[(Math.floor(i/3)-r0)*3+(i%3-c0)]=v});return o};
const cGrid=rows=>{const g=Array(9).fill("");rows.forEach((row,r)=>[...row].forEach((ch,c)=>{if(ch!==".")g[r*3+c]=ch}));return g};
const cMirror=g=>cNorm([0,1,2].flatMap(r=>[g[r*3+2],g[r*3+1],g[r*3]]));
function gCraftle(root,done){const today=vYMD(0),idx=[...today].reduce((a,ch)=>(a*31+ch.charCodeAt(0))>>>0,7)%CR.length,[name,rows,mir]=CR[idx],T=cNorm(cGrid(rows)),TM=mir?cMirror(T):null;
  const KEY="craftle:"+today;let saved=null;try{saved=JSON.parse(localStorage.getItem(KEY)||"null")}catch{}
  el("h2",`Heute gesucht: ${name}`,root).style.margin="0";el("p",`Lege das Rezept in die Werkbank. Das Rezept belegt ${T.filter(Boolean).length} Felder. 🟩 richtig · 🟨 gehört rein, aber woanders hin · ⬛ gehört nicht rein. 6 Versuche, jeden Tag ein neues Rezept.`,root,"hmi");
  const hist=el("div","",root),cur=Array(9).fill("");let sel="P",guesses=saved?saved.g:[],over=!!saved;
  const tile=(code,size)=>{const s=el("span",code?CI[code][0]:"");const[bgc]=[code?CI[code][1]:"transparent"],dark=code&&["K","O","N","R","B","S"].includes(code);s.style.cssText=`display:flex;align-items:center;justify-content:center;text-align:center;width:${size}px;height:${size}px;border-radius:6px;font-size:${size>50?11:9}px;line-height:1.1;background:${bgc};color:${dark?"#fff":"#111"};overflow:hidden;padding:2px`;return s};
  const judge=g=>{const tryT=t=>{const res=Array(9).fill(""),left={};t.forEach((v,i)=>{if(v&&g[i]!==v)left[v]=(left[v]||0)+1});g.forEach((v,i)=>{if(!v)return;if(t[i]===v)res[i]="🟩"});g.forEach((v,i)=>{if(!v||res[i])return;if(left[v]){res[i]="🟨";left[v]--}else res[i]="⬛"});return res};
    const a=tryT(T);if(!TM)return a;const b=tryT(TM);return b.filter(x=>x==="🟩").length>a.filter(x=>x==="🟩").length?b:a};
  const same=(a,b)=>a.every((v,i)=>v===b[i]),win=g=>same(g,T)||(TM&&same(g,TM));
  const drawHist=()=>{hist.replaceChildren();const H=el("div","",hist);H.style.cssText="display:flex;gap:10px;flex-wrap:wrap;margin:10px 0";guesses.forEach(g=>{const res=judge(g),b=el("div","",H);b.style.cssText="display:grid;grid-template-columns:repeat(3,34px);gap:2px";
    g.forEach((v,i)=>{const c=el("span",res[i]||"",b);c.style.cssText=`width:34px;height:34px;border-radius:5px;display:flex;align-items:center;justify-content:center;font-size:${v?16:10}px;background:${v?"var(--pn)":"var(--bg)"};border:1px solid var(--ln)`;c.title=v?CI[v][0]:"leer"})})};
  const finish=ok=>{over=true;const score=ok?7-guesses.length:null;localStorage.setItem(KEY,JSON.stringify({g:guesses,ok}));
    const txt=`Craftle ${today.slice(8)}.${today.slice(5,7)}. ${ok?guesses.length:"X"}/6\n`+guesses.map(g=>judge(g).map(x=>x||"⬜").join("").match(/.{3}/gu).join("\n")).join("\n\n");
    const sh=el("div","",root);el("p",ok?`🎉 Geschafft in ${guesses.length} ${guesses.length===1?"Versuch":"Versuchen"}!`:`Leider nicht geschafft – gesucht war: ${name}.`,sh).style.fontWeight="700";
    el("button","📋 Ergebnis teilen",sh,"fnb").onclick=e=>navigator.clipboard&&navigator.clipboard.writeText(txt).then(()=>e.target.textContent="Kopiert ✓");done(score)};
  drawHist();if(over){el("p",saved.ok?`Heute schon geschafft (${guesses.length}/6). Morgen gibt es ein neues Rezept!`:"Heute schon gespielt. Morgen gibt es ein neues Rezept!",root,"ex");return()=>{}}
  const g=el("div","",root);g.style.cssText="display:grid;grid-template-columns:repeat(3,64px);gap:4px;margin:8px 0";
  const drawGrid=()=>{g.replaceChildren();cur.forEach((v,i)=>{const b=el("button","",g);b.style.cssText="width:64px;height:64px;padding:0;border:2px solid var(--ln);border-radius:8px;background:var(--bg);cursor:pointer;display:flex;align-items:center;justify-content:center";
    if(v)b.append(tile(v,58));b.setAttribute("aria-label",v?CI[v][0]:"leeres Feld");b.onclick=()=>{cur[i]=cur[i]===sel?"":sel;drawGrid()}})};
  const pal=el("div","",root);pal.style.cssText="display:flex;flex-wrap:wrap;gap:4px;margin:8px 0;max-width:520px";
  const drawPal=()=>{pal.replaceChildren();Object.keys(CI).forEach(k=>{const b=el("button","",pal);b.style.cssText=`padding:0;border:2px solid ${k===sel?"var(--ac)":"transparent"};border-radius:8px;background:none;cursor:pointer`;b.append(tile(k,46));b.setAttribute("aria-label",CI[k][0]);b.onclick=()=>{sel=k;drawPal()}})};
  const bar=el("div","",root);bar.style.cssText="display:flex;gap:8px";el("button","Prüfen",bar,"fnb").onclick=()=>{const n0=cNorm(cur);if(!n0.some(Boolean))return;guesses.push(n0);drawHist();
    if(win(n0)){g.remove();pal.remove();bar.remove();finish(true)}else if(guesses.length>=6){g.remove();pal.remove();bar.remove();finish(false)}else{cur.fill("");drawGrid()}};
  el("button","Leeren",bar,"fnb").onclick=()=>{cur.fill("");drawGrid()};drawGrid();drawPal();return()=>{}}
// ---------- Wer hat's gebaut? ----------
function gWhoBuilt(root,done){let stop=0;(async()=>{const L=(await galLoad()).filter(g=>g.by&&g.image),B=[...new Set(L.map(g=>g.by))];
  if(L.length<3||B.length<2){el("p","Dafür braucht es mindestens 3 Galeriebilder mit Erbauer (Feld „Von“) von mindestens 2 verschiedenen Leuten. Im Admin unter „Galerie“ eintragen!",root,"ex");return}
  const Q=shuf(L).slice(0,Math.min(10,L.length));let i=0,score=0;
  const next=()=>{if(stop)return;if(i>=Q.length)return done(score);const q=Q[i++];root.replaceChildren();el("p",`Bild ${i} von ${Q.length} · ${score} richtig`,root,"ex");
    const im=document.createElement("img");im.src=q.image;im.alt="Wer hat das gebaut?";im.style.cssText="width:100%;max-width:520px;border-radius:10px;display:block;margin:8px 0";root.append(im);
    el("p","Wer hat das gebaut?",root).style.fontWeight="700";const opts=shuf([q.by,...shuf(B.filter(b=>b!==q.by)).slice(0,3)]),bx=el("div","",root,"gqo");
    opts.forEach(o=>{const bt=el("button",o,bx,"fnb");bt.onclick=()=>{bx.querySelectorAll("button").forEach(z=>z.disabled=true);const ok=o===q.by;if(ok)score++;bt.classList.add(ok?"ok":"bad");bx.children[opts.indexOf(q.by)].classList.add("ok");
      el("p",(ok?"Richtig! ":"Leider falsch – ")+`„${q.title||"Ohne Titel"}“ ist von ${q.by}.`,root);setTimeout(next,1800)}})};next()})();return()=>{stop=1}}
// ---------- Pixel-Nachbau: Block-Bild kurz merken, dann aus dem Gedächtnis nachbauen ----------
// Jede Stufe: Bild wird ein paar Sekunden gezeigt, dann 25 s zum Nachbauen. Punkte = richtige Felder + Zeitbonus.
// Fehlerfrei → nächste Stufe wird größer/bunter. Mit Fehlern → 1 Herz weniger (3 Herzen).
function gPixel(root,done){const BL=[["Luft","#141c2b"],["Gras","#5aa646"],["Stein","#8a8a8a"],["Holz","#a0773f"],["Wasser","#3a76d8"],["Sand","#e3d29b"],["Redstone","#c92a2a"],["Gold","#f0c63c"],["Diamant","#4ee2ec"]];
  let lvl=1,hearts=3,score=0,T=[],pick=1,phase="",grid=[],tgt=[],N=3,end=0,iv=null,paint=false;const clr=()=>{T.forEach(clearTimeout);T=[];clearInterval(iv)};
  const top=el("div","",root);top.style.cssText="display:flex;justify-content:space-between;align-items:center;max-width:380px;margin:0 auto 8px;font-weight:700";
  const hd=el("span","",top),sc=el("span","",top),info=el("p","",root,"ex");info.style.cssText="text-align:center;min-height:1.4em;margin:4px 0 8px";
  const bar=el("div","",root);bar.style.cssText="height:6px;max-width:380px;margin:0 auto 10px;border-radius:3px;background:var(--ln);overflow:hidden";const bf=el("div","",bar);bf.style.cssText="height:100%;width:100%;background:var(--ac)";
  const gw=el("div","",root);gw.style.cssText="display:grid;gap:3px;max-width:380px;margin:0 auto;touch-action:none;user-select:none";
  const pal=el("div","",root);pal.style.cssText="display:flex;flex-wrap:wrap;gap:6px;justify-content:center;max-width:380px;margin:12px auto 0";
  const ok=el("button","✓ Fertig",root,"fnb");ok.style.cssText="display:none;margin:12px auto 0";
  const hud=()=>{hd.textContent="❤️".repeat(hearts)+"🖤".repeat(3-hearts);sc.textContent=`Stufe ${lvl} · ${score} Punkte`};
  const timer=(ms,fn)=>{const t0=Date.now();clearInterval(iv);bf.style.width="100%";iv=setInterval(()=>{const f=Math.max(0,1-(Date.now()-t0)/ms);bf.style.width=(f*100)+"%";if(f<=0){clearInterval(iv);fn()}},50);end=t0+ms};
  const cells=[];const draw=(arr,mark)=>{gw.replaceChildren();cells.length=0;gw.style.gridTemplateColumns=`repeat(${N},1fr)`;
    arr.forEach((v,i)=>{const c=el("div","",gw);c.style.cssText=`aspect-ratio:1;border-radius:4px;background:${BL[v][1]};box-shadow:inset 0 -3px 0 #0003;position:relative;cursor:${phase==="build"?"pointer":"default"}`;
      if(mark&&mark[i]){c.textContent="✕";c.style.cssText+=";display:flex;align-items:center;justify-content:center;color:#fff;font-weight:900;font-size:18px;outline:3px solid #f2677a;outline-offset:-3px"}
      const put=()=>{if(phase!=="build")return;grid[i]=pick;c.style.background=BL[pick][1]};
      c.onpointerdown=e=>{e.preventDefault();paint=true;put()};c.onpointerenter=()=>{if(paint)put()};cells.push(c)})};
  gw.onpointerdown=e=>{if(e.target===gw)paint=true};addEventListener("pointerup",()=>paint=false);
  gw.addEventListener("pointermove",e=>{if(!paint||phase!=="build")return;const t=document.elementFromPoint(e.clientX,e.clientY);const i=cells.indexOf(t);if(i>=0&&grid[i]!==pick){grid[i]=pick;t.style.background=BL[pick][1]}});
  const palette=k=>{pal.replaceChildren();for(let j=0;j<=k;j++){const b=el("button","",pal);b.title=BL[j][0];b.setAttribute("aria-label",BL[j][0]);
      b.style.cssText=`width:40px;height:40px;border-radius:8px;cursor:pointer;background:${BL[j][1]};border:3px solid ${j===pick?"#fff":"transparent"};box-shadow:inset 0 -3px 0 #0003`;if(!j)b.textContent="🧽";b.onclick=()=>{pick=j;palette(k)}}};
  const round=()=>{clr();hud();N=Math.min(7,3+Math.floor((lvl-1)/2));const k=Math.min(8,2+Math.floor(lvl/2)),fill=.45+Math.min(.2,lvl*.02);
    tgt=Array.from({length:N*N},()=>Math.random()<fill?1+(Math.random()*k|0):0);if(tgt.every(v=>!v))tgt[0]=1;
    phase="show";const ms=Math.max(1800,4200-lvl*250);info.textContent=`Merk dir das Bild! (${(ms/1000).toFixed(1).replace(".",",")} s)`;draw(tgt);pal.replaceChildren();ok.style.display="none";
    timer(ms,()=>{phase="build";grid=tgt.map(()=>0);pick=1;draw(grid);palette(k);ok.style.display="block";info.textContent="Jetzt nachbauen! Farbe wählen, dann Felder antippen oder darüberwischen.";timer(25000,check)})};
  const check=()=>{if(phase!=="build")return;phase="res";clearInterval(iv);ok.style.display="none";const bad=tgt.map((v,i)=>v!==grid[i]),nb=bad.filter(Boolean).length,good=tgt.filter((v,i)=>v&&v===grid[i]).length,tb=Math.max(0,Math.round((end-Date.now())/1000));
    if(!nb){const pts=good*3+tb+lvl*2;score+=pts;info.textContent=`🎉 Perfekt! +${pts} (${good} Blöcke × 3, ${tb} s Zeitbonus, Stufe ${lvl})`;lvl++}
    else{score+=good*3;hearts--;info.textContent=`${nb} ${nb===1?"Feld":"Felder"} falsch – ein Herz weg. +${good*3} Punkte. Hier war das Original:`;draw(tgt,bad)}
    hud();T.push(setTimeout(()=>hearts>0?round():(info.textContent=`Vorbei! ${score} Punkte bis Stufe ${lvl}.`,done(score)),nb?2600:1300))};
  ok.onclick=check;round();return()=>{clr();phase="x"}}
// ---------- Neue Skill-Spiele (Dezember 2026) ----------
const hrt=n=>"❤️".repeat(Math.max(0,n))+"🖤".repeat(Math.max(0,3-n));
const kKey=(fn)=>{const h=e=>{if(["ArrowLeft","ArrowRight","ArrowUp","ArrowDown"," "].includes(e.key))e.preventDefault();fn(e)};addEventListener("keydown",h);return()=>removeEventListener("keydown",h)};

// 🛡️ Schild-Block: Pfeile von links und rechts – Schild rechtzeitig auf die richtige Seite
function gShield(root,done){const W=360,H=300,{c,x}=cv(root,W,H);let side=0,arr=[],sc=0,hp=3,t=0,sp=1,fl=0;
  const un=kKey(e=>{if(e.key==="ArrowLeft"||e.key==="a")side=-1;if(e.key==="ArrowRight"||e.key==="d")side=1});
  c.onpointerdown=e=>{const r=c.getBoundingClientRect();side=e.clientX<r.left+r.width/2?-1:1};
  const stop=loop(dt=>{t+=dt;sp-=dt;fl=Math.max(-1,fl-dt*Math.sign(fl||1));
    if(sp<=0){arr.push({s:Math.random()<.5?-1:1,d:0,v:150+t*5});sp=Math.max(.32,1.25-t*.022)*(.65+Math.random()*.7)}
    arr.forEach(a=>a.d+=a.v*dt);
    arr=arr.filter(a=>{if(a.d>=W/2-44){if(a.s===side){sc++;fl=.15}else{hp--;fl=-.3}return false}return true});
    x.fillStyle=fl<0?"#3a1418":"#0d1424";x.fillRect(0,0,W,H);x.fillStyle="#3d6b34";x.fillRect(0,H-40,W,40);
    x.font="54px serif";x.textAlign="center";x.fillText("🧍",W/2,H-48);x.font="34px serif";if(side)x.fillText("🛡️",W/2+side*30,H-70);
    arr.forEach(a=>{const ax=a.s<0?a.d:W-a.d,y=H-82;x.save();x.translate(ax,y);if(a.s>0)x.scale(-1,1);x.fillStyle="#6b4a2a";x.fillRect(-26,-2,26,4);x.fillStyle="#ccc";
      x.beginPath();x.moveTo(6,0);x.lineTo(-2,-6);x.lineTo(-2,6);x.fill();x.fillStyle="#eee";x.fillRect(-30,-5,6,10);x.restore()});
    x.textAlign="left";x.font="16px system-ui";x.fillStyle="#fff";x.fillText(`🛡️ ${sc}   ${hrt(hp)}`,10,24);x.font="12px system-ui";x.fillStyle="#8fa0b8";x.fillText("← / → oder links/rechts tippen",10,44);
    if(hp<=0){stop();done(sc)}});
  return()=>{stop();un()}}

// 💥 Creeper-Entschärfen: je länger du wartest, desto mehr Punkte – aber wann er hochgeht, weiß niemand
function gCreeper(root,done){const W=320,H=300,{c,x}=cv(root,W,H);let n=0,st="wait",t=0,T=0,tot=0,last="",stopL=null,to=null;const N=5;
  const pts=t=>Math.floor(10*(Math.exp(t*.85)-1));
  const btn=el("button","✋ Entschärfen",root,"fnb");btn.style.cssText="display:block;margin:12px auto 0;font-size:18px;padding:12px 28px";
  const info=el("p","",root,"ex");info.style.textAlign="center";
  const next=()=>{n++;if(n>N){btn.disabled=true;info.textContent=`Geschafft! ${tot} Punkte aus ${N} Creepern.`;to=setTimeout(()=>done(tot),900);return}
    st="wait";t=0;T=1.1+Math.random()*4.6;info.textContent=`Creeper ${n} von ${N} – er zischt gleich los …`;to=setTimeout(()=>{st="fuse";btn.disabled=false;info.textContent="Er zischt! Je länger du wartest, desto mehr Punkte …"},900)};
  const defuse=()=>{if(st!=="fuse")return;st="ok";const p=pts(t);tot+=p;last=`+${p}`;btn.disabled=true;info.textContent=`Entschärft nach ${t.toFixed(2).replace(".",",")} s: +${p} Punkte`;to=setTimeout(next,1300)};
  btn.onclick=defuse;btn.disabled=true;const un=kKey(e=>{if(e.key===" "||e.key==="Enter")defuse()});
  stopL=loop(dt=>{if(st==="fuse"){t+=dt;if(t>=T){st="boom";btn.disabled=true;last="💥 0";info.textContent=`BOOM! Nach ${T.toFixed(2).replace(".",",")} s ist er explodiert – keine Punkte für diesen.`;to=setTimeout(next,1600)}}
    x.fillStyle=st==="boom"?"#5a2a10":"#0d1424";x.fillRect(0,0,W,H);
    const sw=st==="fuse"?1+Math.min(.25,t*.05)*(.5+.5*Math.sin(t*(6+t*5))):1,flash=st==="fuse"&&Math.sin(t*(6+t*5))>.2;
    if(st!=="boom"){x.save();x.translate(W/2,150);x.scale(sw,sw);x.fillStyle=flash?"#e8ffe8":"#5aa646";x.fillRect(-60,-70,120,140);x.fillStyle="#1d2b14";
      [[-40,-40,28,28],[12,-40,28,28],[-12,-12,24,30],[-28,6,16,34],[12,6,16,34]].forEach(([a,b,w,h])=>x.fillRect(a,b,w,h));x.restore()}
    else{x.font="120px serif";x.textAlign="center";x.fillText("💥",W/2,190)}
    x.textAlign="center";x.fillStyle="#fff";x.font="bold 30px system-ui";if(st==="fuse")x.fillText(`${pts(t)} Punkte`,W/2,285);else if(last)x.fillText(last,W/2,285);
    x.textAlign="left";x.font="15px system-ui";x.fillText(`Gesamt: ${tot}`,10,22);x.textAlign="right";x.fillText(`${Math.min(n,N)} / ${N}`,W-10,22)});
  next();return()=>{stopL();clearTimeout(to);un()}}

// ⚔️ Kritischer Treffer: im höchsten Moment zuschlagen – der Treffer-Bereich wird kleiner, das Tempo höher
function gCrit(root,done){const W=300,H=380,{c,x}=cv(root,W,H);let y=0,dir=1,sp=260,zone=70,sc=0,hp=3,msg="Tippen oder Leertaste, wenn der Pfeil im grünen Feld ist",fl=0,cool=0;
  const hit=()=>{if(cool>0)return;cool=.18;const top=40,inZone=y<=top+zone;if(inZone){const perfect=y<=top+zone*.3;sc+=perfect?3:1;msg=perfect?"⭐ Kritisch! +3":"Treffer! +1";fl=.2;sp+=18;zone=Math.max(16,zone-3.5)}else{hp--;msg="Daneben!";fl=-.3}};
  c.onpointerdown=hit;const un=kKey(e=>{if(e.key===" ")hit()});
  const stop=loop(dt=>{cool-=dt;fl=fl>0?Math.max(0,fl-dt):Math.min(0,fl+dt);y+=dir*sp*dt;if(y<40){y=40;dir=1}if(y>H-40){y=H-40;dir=-1}
    x.fillStyle=fl<0?"#3a1418":"#0d1424";x.fillRect(0,0,W,H);const bx=W/2-30;x.fillStyle="#1b2433";x.fillRect(bx,40,60,H-80);x.fillStyle="#2f8a4a";x.fillRect(bx,40,60,zone);x.fillStyle="#52e585";x.fillRect(bx,40,60,zone*.3);
    x.fillStyle="#fff";x.beginPath();x.moveTo(bx-8,y);x.lineTo(bx-26,y-10);x.lineTo(bx-26,y+10);x.fill();x.fillRect(bx,y-2,60,4);
    x.font="40px serif";x.textAlign="center";x.fillText(fl>0?"✨":"⚔️",W/2+90,H/2);x.font="14px system-ui";x.fillText(msg,W/2,H-12);
    x.textAlign="left";x.font="16px system-ui";x.fillText(`⚔️ ${sc}   ${hrt(hp)}`,10,24);if(hp<=0){stop();done(sc)}});
  return()=>{stop();un()}}

// 🗡️ Angriffs-Cooldown: nur mit vollem Schwert-Balken töten – wer zu früh schlägt, verliert Zeit
function gCooldown(root,done){const W=360,H=300,{c,x,pos}=cv(root,W,H);let en=[],cd=1,sc=0,hp=3,t=0,sp=1.2,msg="Tippe auf Zombies, wenn der Balken voll ist",fl=0;
  c.onpointerdown=e=>{const[px,py]=pos(e);const z=en.find(z=>Math.hypot(z.x-px,z.y-py)<30);if(!z)return;
    if(cd>=1){z.hp--;if(z.hp<=0){en=en.filter(q=>q!==z);sc++;msg="Erledigt! +1";fl=.15}else{z.x+=30;msg="Treffer!"}}else{z.x+=12;msg="Zu früh – schwacher Schlag!";fl=-.2}cd=0};
  const stop=loop(dt=>{t+=dt;cd=Math.min(1,cd+dt/.65);sp-=dt;fl=fl>0?Math.max(0,fl-dt):Math.min(0,fl+dt);
    if(sp<=0){const big=t>25&&Math.random()<.25;en.push({x:W+20,y:110+Math.random()*130,v:(28+t*1.2)*(big?.7:1)*(.8+Math.random()*.4),hp:big?2:1,big});sp=Math.max(.55,1.8-t*.03)}
    en.forEach(z=>z.x-=z.v*dt);en=en.filter(z=>{if(z.x<50){hp--;fl=-.3;msg="Ein Zombie hat dich erwischt!";return false}return true});
    x.fillStyle=fl<0?"#3a1418":"#0d1424";x.fillRect(0,0,W,H);x.fillStyle="#2e4a2a";x.fillRect(0,90,W,H-130);
    x.font="44px serif";x.textAlign="center";x.fillText("🧍",30,190);en.forEach(z=>{x.font=(z.big?48:36)+"px serif";x.fillText("🧟",z.x,z.y+12);if(z.big){x.font="11px system-ui";x.fillStyle="#fff";x.fillText("♥".repeat(z.hp),z.x,z.y-26)}});
    x.fillStyle="#1b2433";x.fillRect(60,H-30,240,14);x.fillStyle=cd>=1?"#52e585":"#e9bc57";x.fillRect(60,H-30,240*cd,14);x.fillStyle="#fff";x.font="13px system-ui";x.fillText(cd>=1?"⚔️ bereit!":"⚔️ lädt …",W/2,H-36);
    x.font="13px system-ui";x.fillText(msg,W/2,80);x.textAlign="left";x.font="16px system-ui";x.fillText(`🧟 ${sc}   ${hrt(hp)}`,10,24);if(hp<=0){stop();done(sc)}});
  return stop}

// 🚪 Tür-Timing: Tür auf für Dorfbewohner, zu für Zombies
function gDoor(root,done){const W=360,H=220,{c,x}=cv(root,W,H);let open=false,q=[],sc=0,hp=3,t=0,sp=.8,msg="Tippen oder Leertaste: Tür auf / zu",fl=0;const DX=250;
  const tog=()=>{open=!open};c.onpointerdown=tog;const un=kKey(e=>{if(e.key===" ")tog()});
  const stop=loop(dt=>{t+=dt;sp-=dt;fl=fl>0?Math.max(0,fl-dt):Math.min(0,fl+dt);
    if(sp<=0){const last=q[q.length-1];if(!last||last.x>40){q.push({x:-20,z:Math.random()<.42,v:55+t*1.6,w:0})}sp=Math.max(.55,1.5-t*.02)*(.6+Math.random()*.8)}
    q.forEach((a,i)=>{const ahead=q[i-1],lim=ahead&&!ahead.gone?ahead.x-34:999;let nx=a.x+a.v*dt;if(!open&&nx>DX-26&&a.x<=DX-26){nx=DX-26}nx=Math.min(nx,lim);a.x=nx;
      if(a.x>=DX-26&&!open&&!a.gone){a.w+=dt;if(a.z&&a.w>.25){a.gone="back"}if(!a.z&&a.w>2.2){a.gone="lost";hp--;fl=-.3;msg="Der Dorfbewohner hat aufgegeben!"}}
      if(a.x>DX-26&&open&&!a.gone)a.x=Math.max(a.x,DX-25)});
    q=q.filter(a=>{if(a.gone==="back"){sc+=0;return false}if(a.gone==="lost")return false;if(a.x>DX+20){if(a.z){hp--;fl=-.3;msg="Ein Zombie ist reingekommen!"}else{sc++;fl=.15;msg="Gerettet! +1"}return false}return true});
    x.fillStyle=fl<0?"#3a1418":"#0d1424";x.fillRect(0,0,W,H);x.fillStyle="#3d6b34";x.fillRect(0,170,W,50);x.fillStyle="#7a5230";x.fillRect(DX+10,40,W-DX-10,130);x.fillStyle="#a36b3a";x.fillRect(DX+10,30,W-DX-10,14);
    x.fillStyle=open?"#2a1a0e":"#8a5a2b";x.fillRect(DX,90,22,80);if(!open){x.fillStyle="#c9a14a";x.fillRect(DX+15,128,4,6)}
    x.font="30px serif";x.textAlign="center";q.forEach(a=>x.fillText(a.z?"🧟":"🧑‍🌾",a.x,165));
    x.font="13px system-ui";x.fillStyle="#fff";x.fillText(open?"🚪 offen":"🚪 zu",DX+11,82);x.fillText(msg,W/2-40,210);
    x.textAlign="left";x.font="16px system-ui";x.fillText(`🧑‍🌾 ${sc}   ${hrt(hp)}`,10,24);if(hp<=0){stop();done(sc)}});
  return()=>{stop();un()}}
// 🛤️ Loren-Weichen: Weichen umstellen, damit jede Lore an der Station mit ihrer Farbe ankommt
function gSwitch(root,done){const W=360,H=320,{c,x,pos}=cv(root,W,H);const COL=["#e74c3c","#3498db","#f1c40f","#2ecc71"];
  const S=[{x:110,y:160,up:true},{x:220,y:90,up:true},{x:220,y:230,up:true}],ST=[[340,55],[340,125],[340,195],[340,265]];
  let carts=[],sc=0,hp=3,t=0,sp=1,msg="Tippe auf eine Weiche zum Umstellen (oder 1 / 2 / 3)",fl=0;
  const flip=i=>{S[i].up=!S[i].up};c.onpointerdown=e=>{const[px,py]=pos(e);let b=-1,bd=60;S.forEach((s,i)=>{const d=Math.hypot(s.x-px,s.y-py);if(d<bd){bd=d;b=i}});if(b>=0)flip(b)};
  const un=kKey(e=>{if(["1","2","3"].includes(e.key))flip(+e.key-1)});
  const stop=loop(dt=>{t+=dt;sp-=dt;fl=fl>0?Math.max(0,fl-dt):Math.min(0,fl+dt);
    if(sp<=0){carts.push({k:Math.random()*4|0,pts:[[-14,160],[110,160]],i:0,f:0,v:60+t*1.3});sp=Math.max(1.1,3-t*.03)}
    carts.forEach(cr=>{let d=cr.v*dt;while(d>0&&cr.i<cr.pts.length-1){const[a,b]=[cr.pts[cr.i],cr.pts[cr.i+1]],L=Math.hypot(b[0]-a[0],b[1]-a[1]),rem=L*(1-cr.f);
        if(d<rem){cr.f+=d/L;d=0}else{d-=rem;cr.i++;cr.f=0;const e=cr.pts[cr.i];
          if(e[0]===110&&cr.pts.length===2){cr.pts.push(S[0].up?[220,90]:[220,230])}
          else if(e[0]===220&&cr.pts.length===3){const s=e[1]===90?S[1]:S[2],k=(e[1]===90?0:2)+(s.up?0:1);cr.pts.push(ST[k]);cr.dest=k}
          else if(e[0]===340){cr.done=true}}}});
    carts=carts.filter(cr=>{if(cr.done){if(cr.dest===cr.k){sc++;fl=.15;msg="Richtig! +1"}else{hp--;fl=-.3;msg="Falsche Station!"}return false}return true});
    x.fillStyle=fl<0?"#3a1418":"#0d1424";x.fillRect(0,0,W,H);x.strokeStyle="#6b5a4a";x.lineWidth=6;x.lineCap="round";
    const ln=(a,b,on)=>{x.strokeStyle=on?"#c9b18a":"#4a3f35";x.beginPath();x.moveTo(...a);x.lineTo(...b);x.stroke()};
    ln([0,160],[110,160],1);ln([110,160],[220,90],S[0].up);ln([110,160],[220,230],!S[0].up);
    ln([220,90],ST[0],S[1].up);ln([220,90],ST[1],!S[1].up);ln([220,230],ST[2],S[2].up);ln([220,230],ST[3],!S[2].up);
    ST.forEach(([sx,sy],k)=>{x.fillStyle=COL[k];x.fillRect(sx-8,sy-14,18,28)});
    S.forEach((s,i)=>{x.fillStyle="#26324a";x.beginPath();x.arc(s.x,s.y,15,0,7);x.fill();x.fillStyle="#fff";x.font="bold 14px system-ui";x.textAlign="center";x.fillText((i+1)+(s.up?"↗":"↘"),s.x,s.y+5)});
    carts.forEach(cr=>{const[a,b]=[cr.pts[cr.i],cr.pts[Math.min(cr.i+1,cr.pts.length-1)]],px=a[0]+(b[0]-a[0])*cr.f,py=a[1]+(b[1]-a[1])*cr.f;x.fillStyle="#555";x.fillRect(px-11,py-9,22,14);x.fillStyle=COL[cr.k];x.fillRect(px-8,py-7,16,8)});
    x.textAlign="left";x.font="16px system-ui";x.fillStyle="#fff";x.fillText(`🛤️ ${sc}   ${hrt(hp)}`,10,24);x.font="12px system-ui";x.fillStyle="#8fa0b8";x.fillText(msg,10,H-10);
    if(hp<=0){stop();done(sc)}});
  return()=>{stop();un()}}

// 📦 Truhen-Memory: Truheninhalt kurz merken, dann sagen, wo was lag
const CHI=[["💎","Diamant"],["🍎","Apfel"],["🪓","Axt"],["⛏️","Spitzhacke"],["🏹","Bogen"],["🧪","Trank"],["📕","Buch"],["🥕","Karotte"],["🦴","Knochen"],["🧨","TNT"],["🪣","Eimer"],["🍞","Brot"],["🥚","Ei"],["🪶","Feder"],["🧱","Ziegel"],["🛡️","Schild"],["🗝️","Schlüssel"],["🍪","Keks"],["🎣","Angel"],["🕯️","Kerze"]];
function gChest(root,done){let r=0,hp=3,sc=0,T=[],items=[],qs=[],ph="";const top=el("div","",root);top.style.cssText="display:flex;justify-content:space-between;max-width:420px;margin:0 auto 6px;font-weight:700";
  const hd=el("span","",top),sd=el("span","",top),info=el("p","",root,"ex");info.style.cssText="text-align:center;min-height:2.6em;margin:4px 0 8px";
  const g=el("div","",root);g.style.cssText="display:grid;grid-template-columns:repeat(9,1fr);gap:3px;max-width:420px;margin:0 auto;padding:8px;background:#c6c6c6;border-radius:6px";
  const cells=[...Array(27)].map((_,i)=>{const b=el("button","",g);b.style.cssText="aspect-ratio:1;border:0;border-radius:2px;background:#8b8b8b;box-shadow:inset 2px 2px #373737,inset -2px -2px #fff;font-size:clamp(14px,4vw,22px);padding:0;cursor:pointer;color:#000";b.onclick=()=>pickC(i);return b});
  const hud=()=>{hd.textContent=hrt(hp);sd.textContent=`Runde ${r} · ${sc} Punkte`};
  const round=()=>{r++;hud();const n=Math.min(16,4+r*2),pool=[...CHI].sort(()=>Math.random()-.5).slice(0,n),slots=[...Array(27).keys()].sort(()=>Math.random()-.5).slice(0,n);
    items=pool.map((it,k)=>({it,s:slots[k]}));cells.forEach(b=>{b.textContent="";b.style.outline=""});items.forEach(o=>cells[o.s].textContent=o.it[0]);
    const ms=Math.max(2500,7000-r*700);ph="show";info.textContent=`Merk dir die Truhe! (${Math.round(ms/100)/10} s)`.replace(".",",");
    qs=[...items].sort(()=>Math.random()-.5).slice(0,3);T.push(setTimeout(()=>{cells.forEach(b=>b.textContent="");ph="ask";ask()},ms))};
  const ask=()=>{if(!qs.length){T.push(setTimeout(round,900));return}info.textContent=`Wo lag: ${qs[0].it[0]} ${qs[0].it[1]}?`};
  const pickC=i=>{if(ph!=="ask")return;const q=qs[0];ph="wait";if(i===q.s){sc++;cells[i].textContent=q.it[0];cells[i].style.outline="3px solid #2ecc71";info.textContent="Richtig! +1"}
    else{hp--;cells[i].style.outline="3px solid #e74c3c";cells[q.s].textContent=q.it[0];cells[q.s].style.outline="3px solid #2ecc71";info.textContent=`Falsch – es lag hier.`}
    hud();qs.shift();T.push(setTimeout(()=>{if(hp<=0){info.textContent=`Vorbei! ${sc} Punkte.`;done(sc);return}cells.forEach(b=>{b.style.outline="";b.textContent=""});ph="ask";ask()},900))};
  round();return()=>T.forEach(clearTimeout)}

// 🔦 Wegfinder: Höhlenweg kurz sehen, dann im Dunkeln nachgehen
function gPath(root,done){let lvl=1,hp=3,sc=0,T=[],path=[],N=5,step=0,ph="";const top=el("div","",root);top.style.cssText="display:flex;justify-content:space-between;max-width:360px;margin:0 auto 6px;font-weight:700";
  const hd=el("span","",top),sd=el("span","",top),info=el("p","",root,"ex");info.style.cssText="text-align:center;min-height:1.4em;margin:4px 0 8px";const g=el("div","",root);g.style.cssText="display:grid;gap:3px;max-width:360px;margin:0 auto";let cells=[];
  const hud=()=>{hd.textContent=hrt(hp);sd.textContent=`Stufe ${lvl} · ${sc} Punkte`};
  const mk=()=>{N=Math.min(8,5+Math.floor((lvl-1)/2));const len=Math.min(N*N-4,4+lvl*2);for(let tries=0;tries<200;tries++){let p=[[Math.random()*N|0,0]],ok=true;const seen=new Set([p[0]+""]);
      while(p.length<len){const[r,c]=p[p.length-1],nb=[[r+1,c],[r-1,c],[r,c+1],[r,c-1]].filter(([a,b])=>a>=0&&b>=0&&a<N&&b<N&&!seen.has(a+","+b));if(!nb.length){ok=false;break}const n=nb[Math.random()*nb.length|0];seen.add(n+"");p.push(n)}
      if(ok)return p}return mk()};
  const paint=(i,col,txt)=>{cells[i].style.background=col;cells[i].textContent=txt||""};
  const round=()=>{hud();path=mk();step=0;g.replaceChildren();g.style.gridTemplateColumns=`repeat(${N},1fr)`;cells=[...Array(N*N)].map((_,i)=>{const b=el("button","",g);b.style.cssText="aspect-ratio:1;border:0;border-radius:4px;background:#2a2f3a;font-size:16px;cursor:pointer;color:#fff;padding:0";b.onclick=()=>tap(i);return b});
    ph="show";info.textContent="Merk dir den Weg …";const sp=Math.max(140,420-lvl*28);path.forEach(([r,c],k)=>T.push(setTimeout(()=>paint(r*N+c,k?"#e9bc57":"#52e585",k?"":"▶"),k*sp)));
    T.push(setTimeout(()=>{cells.forEach((_,i)=>paint(i,"#1a1d24"));const[r,c]=path[0];paint(r*N+c,"#52e585","▶");step=1;ph="go";info.textContent="Jetzt im Dunkeln nachgehen – tippe die Felder der Reihe nach."},path.length*sp+700))};
  const tap=i=>{if(ph!=="go")return;const[r,c]=path[step];if(i===r*N+c){paint(i,"#e9bc57");step++;if(step===path.length){ph="";sc+=path.length;lvl++;info.textContent=`🎉 Geschafft! +${path.length}`;hud();T.push(setTimeout(round,900))}}
    else{ph="";hp--;paint(i,"#c0392b","✕");path.forEach(([a,b],k)=>{if(k>=step)paint(a*N+b,"#7a6a3a")});hud();info.textContent="Falsch abgebogen! So wäre es gegangen.";T.push(setTimeout(()=>hp>0?round():(info.textContent=`Vorbei! ${sc} Punkte.`,done(sc)),1600))}};
  round();return()=>T.forEach(clearTimeout)}

// 🛠️ Rezept-Blitz: Rezept kurz sehen, dann aus dem Gedächtnis legen
function gRecipe(root,done){let r=0,hp=3,sc=0,T=[],grid=[],tgt=[],pick="",ph="",end=0,iv=null;const top=el("div","",root);top.style.cssText="display:flex;justify-content:space-between;max-width:330px;margin:0 auto 6px;font-weight:700";
  const hd=el("span","",top),sd=el("span","",top),info=el("p","",root,"ex");info.style.cssText="text-align:center;min-height:1.4em;margin:4px 0 8px";
  const g=el("div","",root);g.style.cssText="display:grid;grid-template-columns:repeat(3,72px);gap:4px;justify-content:center;padding:8px;background:#c6c6c6;border-radius:6px;width:max-content;margin:0 auto";
  const pal=el("div","",root);pal.style.cssText="display:flex;flex-wrap:wrap;gap:6px;justify-content:center;max-width:360px;margin:12px auto 0";
  const ok=el("button","✓ Fertig",root,"fnb");ok.style.cssText="display:none;margin:10px auto 0";
  const cells=[...Array(9)].map((_,i)=>{const b=el("button","",g);b.style.cssText="width:72px;height:72px;border:0;border-radius:2px;background:#8b8b8b;box-shadow:inset 2px 2px #373737,inset -2px -2px #fff;font-size:11px;font-weight:700;cursor:pointer;padding:2px;color:#000";b.onclick=()=>{if(ph!=="go")return;grid[i]=grid[i]===pick?"":pick;show(grid)};return b});
  const show=a=>cells.forEach((b,i)=>{const k=a[i];b.style.background=k?CI[k][1]:"#8b8b8b";b.textContent=k?CI[k][0]:"";b.style.color=k&&["K","O","B","N","R"].includes(k)?"#fff":"#000"});
  const hud=()=>{hd.textContent=hrt(hp);sd.textContent=`Rezept ${r} · ${sc} Punkte`};
  const round=()=>{r++;hud();const[nm,rows]=CR[Math.random()*CR.length|0];tgt=Array(9).fill("");rows.forEach((row,y)=>[...row].forEach((ch,xx)=>{if(ch!==".")tgt[y*3+xx]=ch}));
    ph="show";ok.style.display="none";pal.replaceChildren();show(tgt);const ms=Math.max(1500,3500-r*180);info.textContent=`${nm} – merk dir das Rezept!`;
    T.push(setTimeout(()=>{grid=Array(9).fill("");show(grid);ph="go";const used=[...new Set(tgt.filter(Boolean))],extra=Object.keys(CI).filter(k=>!used.includes(k)).sort(()=>Math.random()-.5).slice(0,2),P=[...used,...extra].sort(()=>Math.random()-.5);pick=P[0];
      const dp=()=>{pal.replaceChildren();P.forEach(k=>{const b=el("button",CI[k][0],pal);b.style.cssText=`padding:8px 10px;border-radius:8px;cursor:pointer;font-weight:700;background:${CI[k][1]};color:${["K","O","B","N","R"].includes(k)?"#fff":"#000"};border:3px solid ${k===pick?"#fff":"transparent"}`;b.onclick=()=>{pick=k;dp()}})};dp();
      ok.style.display="block";info.textContent=`${nm} nachbauen! (Item wählen, dann ins Feld tippen)`;end=Date.now()+20000;clearInterval(iv);iv=setInterval(()=>{if(Date.now()>end)check()},200)},ms))};
  const check=()=>{if(ph!=="go")return;ph="";clearInterval(iv);ok.style.display="none";const right=tgt.every((k,i)=>k===grid[i]);
    if(right){const tb=Math.max(0,Math.round((end-Date.now())/1000));sc+=5+tb;info.textContent=`🎉 Richtig! +${5+tb}`}else{hp--;show(tgt);info.textContent="Nicht ganz – so wäre es richtig gewesen."}
    hud();T.push(setTimeout(()=>hp>0?round():(info.textContent=`Vorbei! ${sc} Punkte.`,done(sc)),right?900:2000))};
  ok.onclick=check;round();return()=>{T.forEach(clearTimeout);clearInterval(iv)}}

// 🧟 Mob-Reihenfolge: Mobs erscheinen nacheinander – tippe sie in derselben Reihenfolge
const SEQMOBS=[["🧟","Zombie"],["💀","Skelett"],["🕷️","Spinne"],["🐷","Schwein"],["🐄","Kuh"],["🐔","Huhn"],["🐺","Wolf"],["🦇","Fledermaus"],["🐑","Schaf"]];
function gMobSeq(root,done){let seq=[],i=0,T=[],ph="",best=0;const st=el("div","",root);st.style.cssText="height:120px;display:flex;align-items:center;justify-content:center;font-size:84px;max-width:360px;margin:0 auto;border-radius:12px;background:var(--pn);border:1px solid var(--ln)";
  const info=el("p","",root,"ex");info.style.cssText="text-align:center;margin:8px 0";const g=el("div","",root);g.style.cssText="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;max-width:360px;margin:0 auto";
  const B=SEQMOBS.map(([e,n],k)=>{const b=el("button",e,g);b.title=n;b.setAttribute("aria-label",n);b.style.cssText="font-size:34px;padding:10px;border-radius:12px;border:1px solid var(--ln);background:var(--pn);cursor:pointer";b.onclick=()=>tap(k);return b});
  const play=()=>{ph="show";i=0;seq.push(Math.random()*SEQMOBS.length|0);info.textContent=`Merk dir die Reihenfolge (${seq.length} Mobs) …`;const sp=Math.max(380,900-seq.length*40);
    seq.forEach((k,j)=>{T.push(setTimeout(()=>{st.textContent=SEQMOBS[k][0]},j*sp));T.push(setTimeout(()=>{st.textContent=""},j*sp+sp*.75))});T.push(setTimeout(()=>{ph="go";st.textContent="❓";info.textContent="Jetzt du – tippe die Mobs der Reihe nach."},seq.length*sp+150))};
  const tap=k=>{if(ph!=="go")return;st.textContent=SEQMOBS[k][0];if(k===seq[i]){i++;if(i===seq.length){ph="";best=seq.length;info.textContent=`✔ ${seq.length} geschafft!`;T.push(setTimeout(play,800))}}
    else{ph="";st.textContent="✕";info.textContent=`Falsch! Richtig wäre ${SEQMOBS[seq[i]][0]} gewesen. Du hast ${best} Mobs geschafft.`;T.push(setTimeout(()=>done(best),1200))}};
  T.push(setTimeout(play,500));return()=>T.forEach(clearTimeout)}
// 🔍 Verändertes Bild: zwei Bauten, 5 Unterschiede – auf Zeit
function gDiff(root,done){const BC=["#79b4f2","#5aa646","#866043","#8a8a8a","#a0773f","#e3d29b","#c92a2a","#f0c63c","#4ee2ec","#3a76d8","#ffffff"];const N=9;let sc=0,img=0,A=[],Bv=[],dif=new Set(),found=new Set(),end=0,iv=null,T=[],run=true;
  const top=el("div","",root);top.style.cssText="display:flex;justify-content:space-between;max-width:440px;margin:0 auto 6px;font-weight:700";const tl=el("span","",top),sd=el("span","",top);
  const info=el("p","Finde die 5 Unterschiede – tippe sie im rechten oder linken Bild an. Falsch tippen kostet 3 Sekunden.",root,"ex");info.style.cssText="text-align:center;margin:4px 0 8px";
  const wr=el("div","",root);wr.style.cssText="display:flex;gap:10px;justify-content:center;flex-wrap:wrap";
  const mkG=()=>{const g=el("div","",wr);g.style.cssText=`display:grid;grid-template-columns:repeat(${N},1fr);width:min(44vw,210px);gap:0;border-radius:6px;overflow:hidden;border:2px solid var(--ln)`;
    return[...Array(N*N)].map((_,i)=>{const b=el("div","",g);b.style.cssText="aspect-ratio:1;cursor:pointer;position:relative";b.onclick=()=>tap(i,b);return b})};
  const G1=mkG(),G2=mkG();
  const gen=()=>{A=[];for(let r=0;r<N;r++)for(let c=0;c<N;c++){const gl=4+Math.round(Math.sin(c*.9+img)*1.2);A.push(r<gl?0:r===gl?1:r<gl+3?2:3)}
    for(let k=0;k<10;k++){const c=1+(Math.random()*(N-2)|0),gl=4+Math.round(Math.sin(c*.9+img)*1.2);const h=1+(Math.random()*3|0),col=[4,5,6,7,8,9,10][Math.random()*7|0];for(let y=1;y<=h;y++)if(gl-y>=0)A[(gl-y)*N+c]=col}
    Bv=[...A];dif=new Set();while(dif.size<5){const i=Math.random()*N*N|0;if(dif.has(i))continue;let nv;do nv=Math.random()*BC.length|0;while(nv===A[i]);Bv[i]=nv;dif.add(i)}found=new Set();
    G1.forEach((b,i)=>{b.style.background=BC[A[i]];b.style.outline=""});G2.forEach((b,i)=>{b.style.background=BC[Bv[i]];b.style.outline=""})};
  const hud=()=>{tl.textContent=`⏱️ ${Math.max(0,Math.ceil((end-Date.now())/1000))} s`;sd.textContent=`Bild ${img+1} · ${found.size}/5 · ${sc} Punkte`};
  const tap=(i)=>{if(!run)return;if(dif.has(i)&&!found.has(i)){found.add(i);sc+=2;[G1[i],G2[i]].forEach(b=>b.style.outline="3px solid #e9bc57");
      if(found.size===5){const tb=Math.max(0,Math.round((end-Date.now())/1000/2));sc+=tb;info.textContent=`🎉 Alle gefunden! +${tb} Zeitbonus – nächstes Bild (+20 s)`;img++;end+=20000;T.push(setTimeout(gen,700))}}
    else if(!found.has(i)){end-=3000;info.textContent="Daneben – minus 3 Sekunden!"}hud()};
  end=Date.now()+45000;gen();hud();iv=setInterval(()=>{hud();if(Date.now()>=end&&run){run=false;clearInterval(iv);dif.forEach(i=>{if(!found.has(i))[G1[i],G2[i]].forEach(b=>b.style.outline="3px solid #e74c3c")});info.textContent=`Zeit um! ${sc} Punkte.`;T.push(setTimeout(()=>done(sc),1200))}},200);
  return()=>{run=false;clearInterval(iv);T.forEach(clearTimeout)}}

// 🧩 Verzauberungs-Logik: Hinweise lesen und herausfinden, wer welches Item mit wie vielen Diamanten hat
function gLogic(root,done){const IT=["⚔️ Schwert","🏹 Bogen","⛏️ Spitzhacke"],DI=[3,5,8];let names=["Steve","Alex","Herobrine"];
  try{const D=(CTX.data||[]).map(p=>p.display_name).filter(Boolean).sort(()=>Math.random()-.5);if(D.length>=3)names=D.slice(0,3)}catch{}
  let hp=3,sc=0,n=0,end=0,iv=null,sol=null,T=[];const P3=[[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]],ALL=[];P3.forEach(a=>P3.forEach(b=>ALL.push([a,b])));
  const top=el("div","",root);top.style.cssText="display:flex;justify-content:space-between;max-width:440px;margin:0 auto 6px;font-weight:700";const hd=el("span","",top),sd=el("span","",top);
  const cl=el("ol","",root);cl.style.cssText="max-width:440px;margin:6px auto;padding-left:22px;line-height:1.7";const tb=el("div","",root);tb.style.cssText="max-width:440px;margin:8px auto;display:grid;grid-template-columns:auto 1fr 1fr;gap:6px;align-items:center";
  const info=el("p","",root,"ex");info.style.textAlign="center";const ok=el("button","✓ Prüfen",root,"fnb");ok.style.cssText="display:block;margin:8px auto";
  // Hinweis-Bausteine: [Text, Test(lösung)]
  const clues=s=>{const[it,di]=s,L=[];const nm=i=>names[i];
    const ART=["das","den","die"];
    for(let p=0;p<3;p++)for(let q=0;q<3;q++){L.push([`${nm(p)} hat ${it[p]===q?"":"nicht "}${ART[q]} ${IT[q].slice(3)}.`,c=>(c[0][p]===q)===(it[p]===q)]);
      L.push([`${nm(p)} hat ${di[p]===q?"":"nicht "}${DI[q]} Diamanten.`,c=>(c[1][p]===q)===(di[p]===q)])}
    for(let q=0;q<3;q++)for(let d=0;d<3;d++){const who=it.indexOf(q),t=di[who]===d;L.push([`Wer ${ART[q]} ${IT[q].slice(3)} hat, hat ${t?"":"nicht "}${DI[d]} Diamanten.`,c=>(c[1][c[0].indexOf(q)]===d)===t])}
    for(let p=0;p<3;p++)for(let r=0;r<3;r++)if(p!==r&&di[p]>di[r])L.push([`${nm(p)} hat mehr Diamanten als ${nm(r)}.`,c=>c[1][p]>c[1][r]]);
    return L.sort(()=>Math.random()-.5)};
  const make=()=>{const s=ALL[Math.random()*ALL.length|0],L=clues(s);let use=[],cand=ALL;for(const cl of L){if(cand.length===1)break;const nc=cand.filter(cl[1]);if(nc.length<cand.length){use.push(cl);cand=nc}}
    for(let k=use.length-1;k>=0;k--){const rest=use.filter((_,j)=>j!==k);if(ALL.filter(c=>rest.every(q=>q[1](c))).length===1)use=rest}return[s,use]};
  const hud=()=>{hd.textContent=hrt(hp)+`  ⏱️ ${Math.max(0,Math.ceil((end-Date.now())/1000))} s`;sd.textContent=`Rätsel ${n} · ${sc} Punkte`};
  let selI=[],selD=[];
  const round=()=>{n++;const[s,use]=make();sol=s;cl.replaceChildren();use.forEach(c=>el("li",c[0],cl));tb.replaceChildren();el("b","",tb);el("b","Item",tb);el("b","Diamanten",tb);selI=[];selD=[];
    names.forEach((nm,p)=>{el("span",nm,tb);const a=document.createElement("select"),b=document.createElement("select");[["","–"],...IT.map((t,i)=>[i,t])].forEach(([v,t])=>el("option",t,a).value=v);[["","–"],...DI.map((t,i)=>[i,"💎 "+t])].forEach(([v,t])=>el("option",t,b).value=v);tb.append(a,b);selI.push(a);selD.push(b)});
    info.textContent="Jeder hat ein anderes Item und eine andere Diamanten-Zahl.";end=Date.now()+120000;hud()};
  ok.onclick=()=>{const ci=selI.map(s=>s.value===""?-1:+s.value),cd=selD.map(s=>s.value===""?-1:+s.value);if(ci.includes(-1)||cd.includes(-1)){info.textContent="Bitte erst alles ausfüllen.";return}
    if(ci.join()===sol[0].join()&&cd.join()===sol[1].join()){const b=Math.round((end-Date.now())/4000);sc+=10+Math.max(0,b);info.textContent=`🎉 Gelöst! +${10+Math.max(0,b)}`;T.push(setTimeout(round,900))}
    else{hp--;info.textContent="Leider falsch – noch einmal genau lesen!";hud();if(hp<=0){clearInterval(iv);done(sc)}}};
  iv=setInterval(()=>{hud();if(Date.now()>end){hp--;info.textContent="Zeit um – neues Rätsel.";if(hp<=0){clearInterval(iv);done(sc)}else round()}},250);round();
  return()=>{clearInterval(iv);T.forEach(clearTimeout)}}

// 🗼 Türme vergleichen: zwei Türme nacheinander sehen – welcher war höher?
function gTower(root,done){const W=300,H=360,{c,x}=cv(root,W,H);let r=0,hp=3,sc=0,T=[],a=0,b=0,ph="";const BC=["#8a8a8a","#a0773f","#e3d29b","#c92a2a","#5aa646","#3a76d8","#f0c63c"];
  const info=el("p","",root,"ex");info.style.textAlign="center";const row=el("div","",root);row.style.cssText="display:flex;gap:10px;justify-content:center;margin-top:8px";
  const b1=el("button","🗼 Turm 1",row,"fnb"),b2=el("button","🗼 Turm 2",row,"fnb");b1.disabled=b2.disabled=true;
  const draw=(n,lab)=>{x.fillStyle="#0d1424";x.fillRect(0,0,W,H);x.fillStyle="#3d6b34";x.fillRect(0,H-20,W,20);if(n){const s=9,ox=W/2-s/2+((Math.random()*60)|0)-30;for(let k=0;k<n;k++){x.fillStyle=BC[(k*7+n)%BC.length];x.fillRect(ox,H-20-(k+1)*s,s,s-1)}}
    x.fillStyle="#fff";x.font="bold 18px system-ui";x.textAlign="left";x.fillText(lab||"",10,26);x.textAlign="right";x.font="14px system-ui";x.fillText(hrt(hp)+`  ${sc}`,W-10,24)};
  const round=()=>{r++;const diff=Math.max(1,7-Math.floor(r/2)),base=10+(Math.random()*18|0);a=base;b=base+(Math.random()<.5?diff:-diff);if(b<4)b=base+diff;
    ph="show";b1.disabled=b2.disabled=true;info.textContent=`Runde ${r}: Schau genau hin …`;const ms=Math.max(500,1300-r*60);
    draw(a,"Turm 1");T.push(setTimeout(()=>draw(0,""),ms));T.push(setTimeout(()=>draw(b,"Turm 2"),ms+500));T.push(setTimeout(()=>{draw(0,"");ph="ask";b1.disabled=b2.disabled=false;info.textContent="Welcher Turm war höher?"},2*ms+500))};
  const ans=k=>{if(ph!=="ask")return;ph="";b1.disabled=b2.disabled=true;const right=(a>b?1:2)===k;if(right){sc++;info.textContent=`Richtig! (${a} gegen ${b} Blöcke)`}else{hp--;info.textContent=`Falsch – Turm 1 hatte ${a}, Turm 2 ${b} Blöcke.`}
    draw(0,"");T.push(setTimeout(()=>hp>0?round():(info.textContent=`Vorbei! ${sc} Punkte.`,done(sc)),1300))};
  b1.onclick=()=>ans(1);b2.onclick=()=>ans(2);const un=kKey(e=>{if(e.key==="1"||e.key==="ArrowLeft")ans(1);if(e.key==="2"||e.key==="ArrowRight")ans(2)});
  draw(0,"");T.push(setTimeout(round,600));return()=>{T.forEach(clearTimeout);un()}}

// 📍 Ort-Erkennen: Wo auf der Karte liegt dieser Ort?
function gWhere(root,done){const S={T:[],dead:false};gWhereA(root,(v)=>{if(!S.dead)done(v)},S);return()=>{S.dead=true;S.T.forEach(clearTimeout)}}
async function gWhereA(root,done,ST){const info=el("p","Lade Orte …",root,"ex");info.style.textAlign="center";const T=ST.T;
  try{await recLoad()}catch{}const key=SERVERS.some(s=>s.key===CUR)?CUR:(SERVERS[0]||{}).key;
  const L=[...(OV.places||[]),...GPLACES.filter(q=>!(OV.placesHidden||[]).includes(q.id))].filter(p=>(p.dim||"overworld")==="overworld"&&(!p.server||p.server==="all"||p.server===key));
  if(L.length<3){info.textContent="Dafür braucht es mindestens 3 Orte in der Oberwelt – speichert welche mit /ort Name.";return}
  const W=360,H=300,{c,x,pos}=cv(root,W,H);info.remove();root.append(info);
  const xs=L.map(p=>+p.x),zs=L.map(p=>+p.z),spanX=Math.max(...xs)-Math.min(...xs),spanZ=Math.max(...zs)-Math.min(...zs),pad=Math.max(120,Math.max(spanX,spanZ)*.25);
  let x0=Math.min(...xs)-pad,z0=Math.min(...zs)-pad,w=spanX+2*pad,h=spanZ+2*pad;if(w/h<W/H)w=h*W/H;else h=w*H/W;x0=(Math.min(...xs)+Math.max(...xs))/2-w/2;z0=(Math.min(...zs)+Math.max(...zs))/2-h/2;
  const S=W/w,tw=(px)=>(px-x0)*S,tz=(pz)=>(pz-z0)*S,tiles=[];
  try{const I=await fetch(`map/${key}/index.json`,{cache:"no-cache"}).then(r=>r.ok?r.json():null);(I&&I.overworld||[]).forEach(([rx,rz])=>{if(rx*512>x0+w||rx*512+512<x0||rz*512>z0+h||rz*512+512<z0)return;const im=new Image();im.src=`map/${key}/overworld/r.${rx}.${rz}.png?${I.time}`;im.onload=()=>base();tiles.push([rx,rz,im])})}catch{}
  const base=()=>{x.fillStyle="#1b2433";x.fillRect(0,0,W,H);x.imageSmoothingEnabled=false;tiles.forEach(([rx,rz,im])=>{if(im.complete&&im.naturalWidth)x.drawImage(im,tw(rx*512),tz(rz*512),512*S,512*S)});
    x.strokeStyle="#ffffff22";x.lineWidth=1;const st=[100,250,500,1000,2500,5000].find(s=>w/s<=8)||10000;for(let gx=Math.ceil(x0/st)*st;gx<x0+w;gx+=st){x.beginPath();x.moveTo(tw(gx),0);x.lineTo(tw(gx),H);x.stroke()}for(let gz=Math.ceil(z0/st)*st;gz<z0+h;gz+=st){x.beginPath();x.moveTo(0,tz(gz));x.lineTo(W,tz(gz));x.stroke()}
    x.fillStyle="#fff";x.beginPath();x.arc(tw(0),tz(0),3,0,7);x.fill();x.font="11px system-ui";x.fillText("Spawn",tw(0)+5,tz(0)-5)};
  const R=8,order=[];while(order.length<R)order.push(...[...L].sort(()=>Math.random()-.5));let k=0,sc=0,ph="";
  const ask=()=>{if(k>=R){info.textContent=`Fertig! ${sc} von ${R*100} Punkten.`;T.push(setTimeout(()=>done(sc),900));return}base();const p=order[k];ph="go";info.textContent=`${k+1}/${R}: Wo liegt „${p.name}“? (${sc} Punkte)`};
  c.onpointerdown=e=>{if(ph!=="go")return;ph="";const[px,py]=pos(e),p=order[k],gx=x0+px/S,gz=z0+py/S,d=Math.round(Math.hypot(gx-p.x,gz-p.z)),pts=Math.max(0,Math.round(100*(1-d/(Math.max(w,h)*.3))));sc+=pts;
    x.strokeStyle="#fff";x.setLineDash([5,4]);x.beginPath();x.moveTo(px,py);x.lineTo(tw(p.x),tz(p.z));x.stroke();x.setLineDash([]);x.fillStyle="#e74c3c";x.beginPath();x.arc(px,py,6,0,7);x.fill();x.fillStyle="#52e585";x.beginPath();x.arc(tw(p.x),tz(p.z),7,0,7);x.fill();
    info.textContent=`${d} Blöcke daneben → +${pts} Punkte`;k++;T.push(setTimeout(ask,1500))};
  if(ST.dead)return;base();ask()}

// 💚 Dorfbewohner-Handel: günstig kaufen, teuer verkaufen – 12 Tage, die Preise ändern sich jeden Tag
function gTrade(root,done){const G=[["🌾","Weizen",4],["📜","Papier",6],["⚙️","Eisen",12],["🥔","Kartoffel",3],["🧭","Kompass",18],["🍞","Brot",5]];let em=20,day=1,inv=G.map(()=>0),pr=G.map(g=>g[2]),tr=G.map(()=>0),ev="",T=[],iv=null,dEnd=0;const D=12,DUR=9000;
  const top=el("div","",root);top.style.cssText="display:flex;justify-content:space-between;max-width:440px;margin:0 auto 6px;font-weight:700";const hd=el("span","",top),sd=el("span","",top);
  const bar=el("div","",root);bar.style.cssText="height:6px;max-width:440px;margin:0 auto 6px;border-radius:3px;background:var(--ln);overflow:hidden";const bf=el("div","",bar);bf.style.cssText="height:100%;background:#2ecc71;width:100%";
  const evp=el("p","",root,"ex");evp.style.cssText="text-align:center;min-height:1.3em;margin:2px 0 6px";const tb=el("div","",root);tb.style.cssText="max-width:440px;margin:0 auto;display:grid;grid-template-columns:1fr auto auto auto auto;gap:6px;align-items:center";
  const draw=()=>{hd.textContent=`💚 ${em} Smaragde`;sd.textContent=`Tag ${day} von ${D}`;tb.replaceChildren();["Ware","Preis","Hast","",""].forEach(t=>el("b",t,tb));
    G.forEach(([e,n],i)=>{const tr0=tr[i];el("span",`${e} ${n}`,tb);const pp=el("b",`${pr[i]} 💚 ${tr0>0?"▲":tr0<0?"▼":""}`,tb);pp.style.color=tr0>0?"#52e585":tr0<0?"#f2677a":"";el("span",String(inv[i]),tb);
      const bb=el("button","Kaufen",tb,"fnb"),sb=el("button","Verkaufen",tb,"fnb");bb.disabled=em<pr[i];sb.disabled=!inv[i];bb.style.padding=sb.style.padding="6px 10px";
      bb.onclick=()=>{if(em>=pr[i]){em-=pr[i];inv[i]++;draw()}};sb.onclick=()=>{if(inv[i]){inv[i]--;em+=Math.max(1,pr[i]-1);draw()}}})};
  const newDay=()=>{ev="";G.forEach((g,i)=>{const drift=(g[2]-pr[i])*.25,ch=Math.round(drift+(Math.random()-.5)*g[2]*.6);const np=Math.max(1,pr[i]+ch);tr[i]=Math.sign(np-pr[i]);pr[i]=np});
    if(Math.random()<.35){const i=Math.random()*G.length|0;pr[i]=pr[i]*2;tr[i]=1;ev=`📣 Heute zahlen die Dorfbewohner doppelt für ${G[i][1]}!`}else if(Math.random()<.3){const i=Math.random()*G.length|0;pr[i]=Math.max(1,Math.round(pr[i]/2));tr[i]=-1;ev=`🏷️ ${G[i][1]} ist heute im Angebot – halber Preis!`}
    evp.textContent=ev||"Kauf billig, verkauf teuer. Verkaufen bringt 1 Smaragd weniger als der Kaufpreis.";dEnd=Date.now()+DUR;draw()};
  iv=setInterval(()=>{const f=Math.max(0,(dEnd-Date.now())/DUR);bf.style.width=f*100+"%";if(f<=0){if(day>=D){clearInterval(iv);let fin=em;inv.forEach((q,i)=>fin+=q*Math.max(1,pr[i]-1));evp.textContent=`Markt geschlossen! Alles verkauft: ${fin} Smaragde.`;tb.querySelectorAll("button").forEach(b=>b.disabled=true);T.push(setTimeout(()=>done(fin),1200))}else{day++;newDay()}}},100);
  newDay();return()=>{clearInterval(iv);T.forEach(clearTimeout)}}

// ---------- Stats-Raten ----------
const shuf=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
const CLUES=[["⏱️ Spielzeit",p=>p.minutes>=60?Math.round(p.minutes/60):0,v=>n(v)+" h"],["💀 Tode",p=>p.deaths],["⛏️ Blöcke abgebaut",p=>p.blocks_mined],["💎 Diamanterz",p=>p.diamonds],["🧭 Gereist",p=>p.km_travelled,v=>n(v)+" km"],
 ["🦘 Sprünge",p=>p.jumps],["⚔️ Mobs besiegt",p=>p.entities_killed],["🐟 Fische geangelt",p=>(p.f||{}).fish],["🍗 Mal gegessen",p=>(p.f||{}).eaten],["🛏️ Mal geschlafen",p=>(p.f||{}).sleeps],["🍰 Kuchenstücke",p=>(p.ch||{}).cake],
 ["🪵 Baumstämme gefällt",p=>(p.ch||{}).logs],["📦 Truhen geöffnet",p=>(p.ch||{}).chests],["✨ Verzaubert",p=>(p.ch||{}).enchant],["🎯 Liebstes Opfer",p=>(p.top_mobs||[])[0]&&mobName(p.top_mobs[0][0]),v=>v],
 ["🧱 Meist abgebauter Block",p=>(p.top_blocks||[])[0]&&p.top_blocks[0][0].replace(/_/g," "),v=>v],["🪂 Tiefster Fall gesamt",p=>(p.f||{}).fall_m,v=>n(v)+" m"]];
function gStatsGuess(root,done){let stop=0,key=(SERVERS.find(s=>s.key===CUR)||SERVERS[0]||{}).key;
  const start=async()=>{root.replaceChildren();const d=await fetch(`data/${key}/stats.json`,{cache:"no-cache"}).then(r=>r.json()).catch(()=>({players:[]})),o=((OV.servers||{})[key]||{}).players||{};
    const P=(d.players||[]).filter(p=>!(o[p.uuid]||{}).hidden&&p.minutes>=30).map(p=>({...p,display_name:(o[p.uuid]||{}).display_name||p.name}));
    if(P.length<2){el("p","Auf diesem Server gibt es zu wenige Spieler zum Raten.",root,"ex");return}let round=0,score=0;
    const next=()=>{if(stop)return;if(round===10)return done(score);round++;root.replaceChildren();const p=P[Math.floor(Math.random()*P.length)];
      const cl=shuf(CLUES.map(c=>{try{const v=c[1](p);return v?[c[0],(c[2]||n)(v)]:null}catch{return null}}).filter(Boolean)).slice(0,5);
      el("p",`Runde ${round} von 10 · ${score} richtig`,root,"ex");const ul=el("div","",root,"gq");cl.forEach(([l,v])=>{const r=el("div","",ul,"gqr");el("span",l,r);el("b",v,r)});
      el("p","Wer ist das?",root).style.fontWeight="700";const opts=shuf([p,...shuf(P.filter(x=>x!==p)).slice(0,3)]),bx=el("div","",root,"gqo");
      opts.forEach(x=>{const bt=el("button",x.display_name,bx,"fnb");bt.onclick=()=>{bx.querySelectorAll("button").forEach(z=>z.disabled=true);const ok=x===p;if(ok)score++;bt.classList.add(ok?"ok":"bad");bx.children[opts.indexOf(p)].classList.add("ok");
        const r=el("p","",root);r.append(head(p,24),document.createTextNode(ok?` Richtig, das ist ${p.display_name}!`:` Leider falsch – das war ${p.display_name}.`));setTimeout(next,1700)}})};next()};
  if(SERVERS.length>1){el("p","Auf welchem Server willst du raten?",root);const f=el("div","",root,"gqo");SERVERS.forEach(sv=>{el("button",sv.name,f,"fnb").onclick=()=>{key=sv.key;start()}})}else start();
  return()=>{stop=1}}
const HS=(()=>{try{return JSON.parse(localStorage.getItem("lbhs")||"{}")}catch{return{}}})();
const hsSave=(k,v,low)=>{if(HS[k]==null||(low?v<HS[k]:v>HS[k])){HS[k]=v;try{localStorage.setItem("lbhs",JSON.stringify(HS))}catch{}return true}return false};
function loop(step){let last=performance.now(),id,dead=0;const f=t=>{if(dead)return;const dt=Math.min(.05,(t-last)/1e3);last=t;step(dt);id=requestAnimationFrame(f)};id=requestAnimationFrame(f);return()=>{dead=1;cancelAnimationFrame(id)}}
function cv(root,W,H){const c=document.createElement("canvas");c.width=W;c.height=H;c.style.cssText=`width:min(100%,${W}px);background:#0d1424;border-radius:10px;touch-action:none;display:block;margin:0 auto`;root.append(c);
  return{c,x:c.getContext("2d"),pos:e=>{const r=c.getBoundingClientRect();return[(e.clientX-r.left)*W/r.width,(e.clientY-r.top)*H/r.height]}}}
function gReact(root,done){let t0=0,to,st=0,res=[];const b=el("div","Klicken zum Starten",root,"rb");
  const arm=()=>{st=1;b.textContent="Warte … noch nicht klicken!";b.style.background="#b3413f";to=setTimeout(()=>{st=2;t0=performance.now();b.textContent="JETZT!";b.style.background="#2fae5b"},1500+Math.random()*2500)};
  b.onclick=()=>{if(st===0)arm();else if(st===1){clearTimeout(to);st=0;b.textContent="Zu früh! Klicken zum Neustart";b.style.background="#c98a1a"}
    else{const ms=Math.round(performance.now()-t0);res.push(ms);st=0;b.style.background="#2b6cb0";b.textContent=`${ms} ms – nochmal klicken (${res.length}/5)`;if(res.length>=5){clearTimeout(to);done(Math.round(res.reduce((a,v)=>a+v,0)/5))}}};
  return()=>clearTimeout(to)}
function gAim(root,done){const{c,x,pos}=cv(root,360,360);let hits=0,time=30,tg=[],sp=0,over=0;
  const stop=loop(dt=>{time-=dt;sp-=dt;if(sp<=0){sp=.55;tg.push({x:30+Math.random()*300,y:60+Math.random()*270,r:26,life:1.3})}
    tg.forEach(t=>t.life-=dt);tg=tg.filter(t=>t.life>0);x.fillStyle="#0d1424";x.fillRect(0,0,360,360);
    tg.forEach(t=>{const s=t.r*Math.min(1,t.life/.4);x.fillStyle="#3fae4a";x.fillRect(t.x-s,t.y-s,2*s,2*s);x.fillStyle="#0b3d12";x.fillRect(t.x-s*.6,t.y-s*.5,s*.4,s*.4);x.fillRect(t.x+s*.2,t.y-s*.5,s*.4,s*.4);x.fillRect(t.x-s*.2,t.y,s*.4,s*.7)});
    x.fillStyle="#fff";x.font="16px system-ui";x.fillText(`Treffer ${hits}   Zeit ${Math.ceil(Math.max(time,0))}`,10,22);if(time<=0&&!over){over=1;stop();done(hits)}});
  c.onpointerdown=e=>{const[px,py]=pos(e),i=tg.findIndex(t=>Math.abs(px-t.x)<t.r&&Math.abs(py-t.y)<t.r);if(i>=0){tg.splice(i,1);hits++}};return stop}
function gCatch(root,done){const{c,x,pos}=cv(root,360,480);let px=180,sc=0,lives=5,it=[],sp=0,t=0,keys={};
  const mv=e=>{px=pos(e)[0]};c.onpointermove=mv;c.onpointerdown=mv;const kd=e=>keys[e.key]=1,ku=e=>keys[e.key]=0;addEventListener("keydown",kd);addEventListener("keyup",ku);
  const stop=loop(dt=>{t+=dt;if(keys.ArrowLeft)px-=340*dt;if(keys.ArrowRight)px+=340*dt;px=Math.max(30,Math.min(330,px));sp-=dt;
    if(sp<=0){sp=Math.max(.3,.9-t/60);it.push({x:20+Math.random()*320,y:-20,tnt:Math.random()<.25,v:140+t*4})}
    it.forEach(i=>i.y+=i.v*dt);it=it.filter(i=>{if(i.y>430&&i.y<470&&Math.abs(i.x-px)<38){if(i.tnt)lives--;else sc++;return false}if(i.y>500){if(!i.tnt)lives--;return false}return true});
    x.fillStyle="#0d1424";x.fillRect(0,0,360,480);x.font="28px serif";x.textAlign="center";it.forEach(i=>x.fillText(i.tnt?"🧨":"💎",i.x,i.y));x.fillText("🧺",px,462);
    x.textAlign="left";x.font="16px system-ui";x.fillStyle="#fff";x.fillText(`💎 ${sc}   ${"❤️".repeat(Math.max(lives,0))}`,10,24);if(lives<=0){stop();done(sc)}});
  return()=>{stop();removeEventListener("keydown",kd);removeEventListener("keyup",ku)}}
function gFlap(root,done){const{c,x}=cv(root,360,480);let y=240,v=0,sc=0,ps=[],sp=0,dead=0;
  const flap=()=>{v=-300};c.onpointerdown=flap;const kd=e=>{if(e.key===" "||e.key==="ArrowUp"){e.preventDefault();flap()}};addEventListener("keydown",kd);
  const stop=loop(dt=>{v+=900*dt;y+=v*dt;sp-=dt;if(sp<=0){sp=1.6;ps.push({x:380,g:130+Math.random()*220})}ps.forEach(p=>{p.x-=150*dt;if(!p.c&&p.x<40){p.c=1;sc++}});ps=ps.filter(p=>p.x>-60);
    let hit=y<10||y>470;ps.forEach(p=>{if(p.x<100&&p.x+50>60&&(y<p.g-62||y>p.g+62))hit=true});
    x.fillStyle="#0d1424";x.fillRect(0,0,360,480);x.fillStyle="#5b3a8c";ps.forEach(p=>{x.fillRect(p.x,0,50,p.g-62);x.fillRect(p.x,p.g+62,50,480)});
    x.font="30px serif";x.textAlign="center";x.fillText("🪂",80,y+10);x.textAlign="left";x.font="16px system-ui";x.fillStyle="#fff";x.fillText("Punkte "+sc,10,24);if(hit&&!dead){dead=1;stop();done(sc)}});
  return()=>{stop();removeEventListener("keydown",kd)}}
const GAMES=[["react","⚡ Reaktionstest","Klick, sobald das Feld grün wird. Fünf Versuche, der Durchschnitt zählt.",gReact,1," ms"],
  ["aim","🎯 Creeper-Jagd","30 Sekunden Zeit: Triff so viele Creeper wie möglich, bevor sie verschwinden.",gAim,0,""],
  ["catch","💎 Diamantenfang","Fang Diamanten mit dem Korb, weiche dem TNT aus. Verpasste Diamanten und TNT kosten Leben.",gCatch,0,""],
  ["flap","🪂 Elytra-Flug","Tippen oder Leertaste: flieg durch die Lücken der Obsidiansäulen.",gFlap,0,""]];
async function gPlayers(){const out=new Map();for(const s of [SERVERS.find(q=>q.key==="winter")||SERVERS[0]]){const d=await fetch(`data/${s.key}/stats.json`,{cache:"no-cache"}).then(r=>r.json()).catch(()=>({players:[]})),o=((OV.servers||{})[s.key]||{}).players||{};(d.players||[]).forEach(p=>{const x=o[p.uuid]||{};if(!x.hidden&&!out.has(p.uuid))out.set(p.uuid,{...p,display_name:x.display_name||p.name})})}return[...out.values()]}
const GST=[["Spielzeit (Stunden)",p=>p.minutes/60],["Diamanten",p=>p.diamonds],["Tode",p=>p.deaths],["abgebauten Blöcke",p=>p.blocks_mined],["Kilometer gereist",p=>p.km_travelled],["getöteten Kreaturen",p=>p.entities_killed],["Sprünge",p=>p.jumps]];
const hsBest=(k,low)=>{const v=Object.entries(HS).filter(([a])=>a===k||a.startsWith(k+"_")).map(x=>x[1]);return v.length?(low?Math.min(...v):Math.max(...v)):null};
const rnd=a=>a[Math.random()*a.length|0];
function gStack(root,done){const{c,x}=cv(root,300,480);let L=[{x:75,w:150}],cx=0,w=150,dir=1,sp=120,sc=0;
  const stop=loop(dt=>{cx+=dir*sp*dt;if(cx<0||cx+w>300){dir=-dir;cx=Math.max(0,Math.min(300-w,cx))}x.fillStyle="#0d1424";x.fillRect(0,0,300,480);const h=22,oy=Math.max(0,(L.length-12)*h);
    L.forEach((b,i)=>{x.fillStyle=`hsl(${i*25%360} 60% 55%)`;x.fillRect(b.x,470-(i+1)*h+oy,b.w,h-2)});x.fillStyle="#fff";x.fillRect(cx,470-(L.length+1)*h+oy,w,h-2);x.font="16px system-ui";x.fillText("Höhe "+sc,8,22)});
  c.onpointerdown=()=>{const p=L[L.length-1],l=Math.max(cx,p.x),r=Math.min(cx+w,p.x+p.w);if(r-l<=2){stop();done(sc)}else{w=r-l;L.push({x:l,w});sc++;sp+=6;cx=0}};return stop}
function gBow(root,done){const W=360,H=300,{c,x,pos}=cv(root,W,H);c.style.touchAction="none";const B={x:44,y:236},G=520;let ar=null,dr=null,hit=null,sc=0,n=6,msg="Zieh irgendwo auf dem Bild nach hinten und lass los",T,wind=0,busy=false;
  const newT=()=>{T={x:210+Math.random()*120,y:60+Math.random()*170,r:28};wind=sc>=20?Math.round((Math.random()-.5)*120):0;hit=null;busy=false};newT();
  const vel=(a,b)=>{let dx=a[0]-b[0],dy=a[1]-b[1];const L=Math.hypot(dx,dy),k=Math.min(L,130)/130;if(L<1)return[0,0];return[dx/L*k*800,dy/L*k*800]};
  const shoot=()=>{n--;if(n<=0){setTimeout(()=>{stop();done(sc)},700)}else setTimeout(newT,hit?650:250)};
  const stop=loop(dt=>{
    if(ar)for(let i=0;i<6;i++){const h=dt/6,px=ar.x,py=ar.y;ar.vx+=wind*h;ar.vy+=G*h;ar.x+=ar.vx*h;ar.y+=ar.vy*h;
      if((px-T.x)*(ar.x-T.x)<=0&&px!==ar.x){const t=(T.x-px)/(ar.x-px),yy=py+(ar.y-py)*t,d=Math.abs(yy-T.y);
        if(d<=T.r){const p=d<7?10:d<16?6:3;sc+=p;msg=p===10?"🎯 Volltreffer! +10":"Treffer! +"+p;hit={x:T.x,y:yy,a:Math.atan2(ar.vy,ar.vx)};ar=null;shoot();break}}
      if(ar.x>W+30||ar.y>H+30||ar.x<-30){msg="Daneben!";ar=null;shoot();break}}
    const g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,"#79b4f2");g.addColorStop(1,"#cfe6ff");x.fillStyle=g;x.fillRect(0,0,W,H);x.fillStyle="#5aa646";x.fillRect(0,H-36,W,36);x.fillStyle="#7a5230";x.fillRect(0,H-18,W,18);
    x.fillStyle="#7a5230";x.fillRect(T.x-3,T.y+T.r,6,H-36-T.y-T.r);[[T.r,"#f2f2f2"],[T.r*.7,"#d6453d"],[T.r*.45,"#f2f2f2"],[T.r*.22,"#e9bc57"]].forEach(([r,col])=>{x.fillStyle=col;x.beginPath();x.ellipse(T.x,T.y,r*.32,r,0,0,7);x.fill()});
    const arrow=(ax,ay,ang)=>{x.save();x.translate(ax,ay);x.rotate(ang);x.fillStyle="#5b3a1e";x.fillRect(-22,-1.5,22,3);x.fillStyle="#ccc";x.beginPath();x.moveTo(2,0);x.lineTo(-5,-4);x.lineTo(-5,4);x.fill();x.fillStyle="#fff";x.fillRect(-24,-4,5,8);x.restore()};
    if(hit)arrow(hit.x,hit.y,hit.a);if(ar)arrow(ar.x,ar.y,Math.atan2(ar.vy,ar.vx));
    x.strokeStyle="#5b3a1e";x.lineWidth=4;x.beginPath();x.arc(B.x,B.y,26,-1.2,1.2);x.stroke();x.lineWidth=1;
    if(dr){const[vx,vy]=vel(dr.s,dr.p);x.fillStyle="rgba(0,0,0,.45)";let px=B.x,py=B.y,qx=vx,qy=vy;for(let i=0;i<22;i++){qx+=wind*.04;qy+=G*.04;px+=qx*.04;py+=qy*.04;x.beginPath();x.arc(px,py,2.2,0,7);x.fill()}
      const ang=Math.atan2(vy,vx),pull=Math.min(Math.hypot(dr.s[0]-dr.p[0],dr.s[1]-dr.p[1]),130)/130*18;x.strokeStyle="#eee";x.beginPath();x.moveTo(B.x+Math.cos(-1.2)*26,B.y+Math.sin(-1.2)*26);x.lineTo(B.x-Math.cos(ang)*pull,B.y-Math.sin(ang)*pull);x.lineTo(B.x+Math.cos(1.2)*26,B.y+Math.sin(1.2)*26);x.stroke();if(!ar)arrow(B.x-Math.cos(ang)*pull+20*Math.cos(ang),B.y-Math.sin(ang)*pull+20*Math.sin(ang),ang)}
    x.fillStyle="#123";x.font="bold 15px system-ui";x.fillText(`Punkte ${sc} · Pfeile ${n}`+(wind?` · Wind ${wind>0?"→":"←"} ${Math.abs(wind)}`:""),8,20);x.font="13px system-ui";x.fillText(msg,8,40)});
  c.onpointerdown=e=>{if(ar||busy)return;c.setPointerCapture(e.pointerId);const p=pos(e);dr={s:p,p}};c.onpointermove=e=>{if(dr)dr.p=pos(e)};
  c.onpointerup=c.onpointercancel=()=>{if(!dr)return;const[vx,vy]=vel(dr.s,dr.p);dr=null;if(Math.hypot(vx,vy)<120){msg="Weiter nach hinten ziehen!";return}busy=true;hit=null;ar={x:B.x,y:B.y,vx,vy};msg=""};
  return stop}
function gFish(root,done){const{c,x}=cv(root,360,200);let z=100+Math.random()*160,zw=70,m=0,d=1,sc=0,n=8,msg="Tippe, wenn der Haken im grünen Bereich ist";
  const stop=loop(dt=>{m+=d*(220+sc*12)*dt;if(m<0||m>340){d=-d;m=Math.max(0,Math.min(340,m))}x.fillStyle="#0d1424";x.fillRect(0,0,360,200);x.fillStyle="#1d3a5c";x.fillRect(10,80,340,40);x.fillStyle="#2fae5b";x.fillRect(10+z,80,zw,40);
    x.font="28px serif";x.fillText("🪝",m+6,112);x.fillText("🐟",10+z+zw/2-14,70);x.fillStyle="#fff";x.font="15px system-ui";x.fillText(`Fische ${sc}  Würfe ${n}`,8,20);x.fillText(msg,8,180)});
  c.onpointerdown=()=>{if(m>=z&&m<=z+zw){sc++;msg="Gefangen! 🎣"}else msg="Entwischt …";n--;zw=Math.max(24,zw-5);z=Math.random()*(340-zw);if(n<=0){stop();setTimeout(()=>done(sc),300)}};return stop}
function gCart(root,done){const{c,x,pos}=cv(root,270,480);let ln=1,ob=[],sp=0,t=0,sc=0,v=200;
  const stop=loop(dt=>{t+=dt;v=200+t*6;sc+=dt*v/100;sp-=dt;if(sp<=0){sp=Math.max(.35,.9-t/60);ob.push({l:Math.random()*3|0,y:-40,c:Math.random()<.3})}ob.forEach(o=>o.y+=v*dt);let hit=0;
    ob=ob.filter(o=>{if(o.y>400&&o.y<450&&o.l===ln){if(o.c){sc+=20;return false}hit=1}return o.y<520});x.fillStyle="#0d1424";x.fillRect(0,0,270,480);x.fillStyle="#3a3f55";for(let i=0;i<3;i++)x.fillRect(i*90+43,0,4,480);
    x.font="34px serif";x.textAlign="center";ob.forEach(o=>x.fillText(o.c?"🪙":"🪨",o.l*90+45,o.y));x.fillText("🛒",ln*90+45,440);x.textAlign="left";x.font="16px system-ui";x.fillStyle="#fff";x.fillText("Punkte "+Math.floor(sc),8,22);if(hit){stop();done(Math.floor(sc))}});
  c.onpointerdown=e=>{ln=Math.max(0,Math.min(2,ln+(pos(e)[0]<135?-1:1)))};const kd=e=>{if(e.key==="ArrowLeft")ln=Math.max(0,ln-1);if(e.key==="ArrowRight")ln=Math.min(2,ln+1)};addEventListener("keydown",kd);return()=>{stop();removeEventListener("keydown",kd)}}
function gMem(root,done){const E=["💎","⛏️","🍎","🪓","🧱","🔥","🐷","🌲"],g=el("div","",root);g.style.cssText="display:grid;grid-template-columns:repeat(4,1fr);gap:8px;max-width:340px;margin:auto";const info=el("p","Züge: 0",root,"ex");info.style.textAlign="center";
  let open=[],mv=0,found=0,lock=0;[...E,...E].sort(()=>Math.random()-.5).forEach(e=>{const b=el("button","❓",g);b.style.cssText="aspect-ratio:1;font-size:30px;border-radius:10px;border:1px solid var(--ln);background:var(--pn);cursor:pointer";
    b.onclick=()=>{if(lock||b.dataset.o)return;b.textContent=e;b.dataset.o=1;open.push([b,e]);if(open.length===2){mv++;info.textContent="Züge: "+mv;const[[b1,e1],[b2,e2]]=open;open=[];
      if(e1===e2){if(++found===8)setTimeout(()=>done(mv),500)}else{lock=1;setTimeout(()=>{[b1,b2].forEach(q=>{q.textContent="❓";delete q.dataset.o});lock=0},700)}}}});return()=>{}}
function gNote(root,done){const C=["#d6453d","#45b0f5","#52e585","#e9bc57"],F=[262,330,392,523];let seq=[],i=0,lock=1,ac,T=[];const g=el("div","",root);g.style.cssText="display:grid;grid-template-columns:1fr 1fr;gap:10px;max-width:320px;margin:auto";const st=el("p","Merke dir die Folge …",root,"ex");st.style.textAlign="center";
  const beep=k=>{try{ac=ac||new AudioContext();const o=ac.createOscillator(),gn=ac.createGain();o.frequency.value=F[k];o.connect(gn);gn.connect(ac.destination);gn.gain.value=.15;o.start();o.stop(ac.currentTime+.25)}catch{}};
  const B=C.map((col,k)=>{const b=el("button","🎵",g);b.style.cssText=`height:110px;border-radius:12px;border:0;background:${col};opacity:.55;font-size:28px;cursor:pointer`;b.onclick=()=>press(k);return b});
  const fl=k=>{B[k].style.opacity=1;beep(k);setTimeout(()=>B[k].style.opacity=.55,280)};
  const play=()=>{lock=1;i=0;seq.push(Math.random()*4|0);st.textContent="Runde "+seq.length+" – schau zu …";seq.forEach((k,j)=>T.push(setTimeout(()=>fl(k),600+j*500)));T.push(setTimeout(()=>{lock=0;st.textContent="Du bist dran!"},600+seq.length*500))};
  const press=k=>{if(lock)return;fl(k);if(k!==seq[i]){lock=1;done(seq.length-1);return}if(++i===seq.length){lock=1;T.push(setTimeout(play,700))}};play();return()=>T.forEach(clearTimeout)}
function g2048(root,done){const E=["","🪵","🪨","⚙️","🥇","💎","🟫","🔮","🐉","🌟","👑","🏆"];let g=Array(16).fill(0),sc=0;const info=el("p","Punkte 0",root,"ex");info.style.textAlign="center";
  const box=el("div","",root);box.style.cssText="display:grid;grid-template-columns:repeat(4,1fr);gap:8px;max-width:340px;margin:auto;touch-action:none";
  const add=()=>{const e=g.map((v,i)=>v?-1:i).filter(i=>i>=0);if(e.length)g[rnd(e)]=Math.random()<.9?1:2};
  const draw=()=>{box.replaceChildren();g.forEach(v=>{const d=el("div",v?E[v]||"★":"",box);d.style.cssText=`aspect-ratio:1;display:flex;align-items:center;justify-content:center;font-size:34px;border-radius:8px;background:${v?`hsl(${v*30} 45% 35%)`:"#141c2e"}`});info.textContent="Punkte "+sc};
  const line=a=>{const r=a.filter(v=>v);for(let i=0;i<r.length-1;i++)if(r[i]===r[i+1]){r[i]++;sc+=2**r[i];r.splice(i+1,1)}while(r.length<4)r.push(0);return r};
  const idx=(d,k)=>[0,1,2,3].map(j=>d===0?k*4+j:d===1?k*4+3-j:d===2?j*4+k:(3-j)*4+k);
  const mv=(d,real)=>{let ch=0;const s0=sc,h=g.slice();for(let k=0;k<4;k++){const ix=idx(d,k),nl=line(ix.map(i=>h[i]));ix.forEach((i,j)=>{if(h[i]!==nl[j])ch=1;h[i]=nl[j]})}
    if(!real){sc=s0;return ch}if(ch){g=h;add();draw();if(![0,1,2,3].some(q=>mv(q,0)))setTimeout(()=>done(sc),600)}};
  add();add();draw();const kd=e=>{const d=["ArrowLeft","ArrowRight","ArrowUp","ArrowDown"].indexOf(e.key);if(d>=0){e.preventDefault();mv(d,1)}};addEventListener("keydown",kd);
  let p0=null;box.onpointerdown=e=>p0=[e.clientX,e.clientY];box.onpointerup=e=>{if(!p0)return;const dx=e.clientX-p0[0],dy=e.clientY-p0[1];p0=null;if(Math.max(Math.abs(dx),Math.abs(dy))<20)return;mv(Math.abs(dx)>Math.abs(dy)?(dx<0?0:1):(dy<0?2:3),1)};return()=>removeEventListener("keydown",kd)}
function gMine(root,done){const o=el("div","",root);o.style.cssText="display:flex;gap:10px;flex-wrap:wrap;align-items:center;justify-content:center;margin-bottom:12px";const box=el("div","",root);let tm;
  const sz=document.createElement("select");[6,8,10,12,16].forEach(v=>el("option",`Feld ${v}×${v}`,sz).value=v);sz.value=8;el("span","",o).append(sz);el("span","Minen:",o);const mi=document.createElement("input");mi.type="number";mi.min=1;mi.value=10;mi.style.cssText="width:80px;padding:8px;border-radius:8px;border:1px solid var(--ln);background:var(--pn);color:var(--fg)";o.append(mi);
  sz.onchange=()=>mi.value=Math.round(sz.value**2*.15);
  const start=(n,m)=>{clearInterval(tm);box.replaceChildren();let M=null,C=[],O=Array(n*n).fill(0),F=O.slice(),t=0,flag=0,over=0,left=n*n-m;
    const bar=el("div","",box);bar.style.cssText="display:flex;justify-content:space-between;align-items:center;max-width:420px;margin:0 auto 8px";const ti=el("span","⏱ 0 s",bar),fb=el("button","⛏️ Aufdecken",bar,"fnb");el("span","💣 "+m,bar);fb.onclick=()=>{flag=!flag;fb.textContent=flag?"🚩 Flaggen":"⛏️ Aufdecken"};
    const g=el("div","",box);g.style.cssText=`display:grid;grid-template-columns:repeat(${n},1fr);gap:2px;max-width:420px;margin:auto`;
    const nb=i=>{const r=i/n|0,c=i%n,a=[];for(let y=-1;y<2;y++)for(let q=-1;q<2;q++){const rr=r+y,cc=c+q;if((y||q)&&rr>=0&&rr<n&&cc>=0&&cc<n)a.push(rr*n+cc)}return a};
    const B=[...Array(n*n)].map(()=>{const b=el("button","",g);b.style.cssText=`aspect-ratio:1;border:0;border-radius:3px;background:#2a3550;color:#fff;font-weight:700;font-size:${n>12?11:15}px;padding:0;cursor:pointer`;return b});
    const gen=f=>{const bad=new Set([f,...nb(f)]);M=Array(n*n).fill(0);let k=0;while(k<m){const i=Math.random()*n*n|0;if(!M[i]&&!bad.has(i)){M[i]=1;k++}}C=M.map((_,i)=>nb(i).filter(j=>M[j]).length)};
    const flood=i=>{const st=[i];while(st.length){const j=st.pop();if(O[j]||F[j])continue;O[j]=1;left--;const b=B[j];b.style.background="#141c2e";if(C[j]){b.textContent=C[j];b.style.color=["","#45b0f5","#52e585","#d6453d","#bb92f2","#e9bc57","#2ec4b6","#fff","#aaa"][C[j]]}else nb(j).forEach(q=>st.push(q))}};
    B.forEach((b,i)=>{b.onclick=()=>{if(over||O[i])return;if(flag){F[i]=!F[i];b.textContent=F[i]?"🚩":"";return}if(F[i])return;if(!M){gen(i);tm=setInterval(()=>ti.textContent="⏱ "+ ++t+" s",1000)}
      if(M[i]){over=1;clearInterval(tm);M.forEach((q,j)=>{if(q)B[j].textContent="💣"});b.style.background="#b3413f";setTimeout(()=>done(null),1200);return}flood(i);if(left<=0){over=1;clearInterval(tm);setTimeout(()=>done(t,`_${n}_${m}`),400)}};
      b.oncontextmenu=e=>{e.preventDefault();if(!over&&!O[i]){F[i]=!F[i];b.textContent=F[i]?"🚩":""}}})};
  el("button","Neu starten",o,"fnb").onclick=()=>start(+sz.value,Math.max(1,Math.min(+mi.value||1,sz.value*sz.value-9)));start(8,10);return()=>clearInterval(tm)}
function gSlide(root,done){const o=el("div","",root);o.style.cssText="display:flex;gap:10px;flex-wrap:wrap;justify-content:center;margin-bottom:12px";const ps=document.createElement("select"),sz=document.createElement("select"),box=el("div","Lade …",root);[3,4].forEach(v=>el("option",`${v}×${v}`,sz).value=v);let alive=1,nums=0,seq=0;
  const sigs=(urls,n)=>new Promise(res=>{let i=0;const nx=()=>{if(i>=urls.length)return res(null);const u=urls[i++],im=new Image();im.crossOrigin="anonymous";im.onerror=nx;
    im.onload=()=>{try{const c=document.createElement("canvas");c.width=c.height=240;const x=c.getContext("2d");x.drawImage(im,0,0,240,240);const w=240/n,S=[];
      for(let t=0;t<n*n-1;t++){const d=x.getImageData(t%n*w,(t/n|0)*w,w,w).data,q=[];for(let gy=0;gy<4;gy++)for(let gx=0;gx<4;gx++){let r=0,g=0,b=0,k=0;for(let y=gy*w/4;y<(gy+1)*w/4;y+=2)for(let z=gx*w/4;z<(gx+1)*w/4;z+=2){const p=((y|0)*w+(z|0))*4;r+=d[p];g+=d[p+1];b+=d[p+2];k++}q.push((r/k>>4)+"."+(g/k>>4)+"."+(b/k>>4))}S.push(q.join(","))}res({u,S})}catch{nx()}};im.src=u};nx()});
  const start=async()=>{const id=++seq,n=+sz.value,uuid=ps.value;box.replaceChildren();el("p","Lade Bild …",box,"ex");
    const R=await sigs([`https://crafatar.com/avatars/${uuid}?size=240&overlay`,`https://mc-heads.net/avatar/${uuid}/240`],n);if(!alive||id!==seq)return;box.replaceChildren();
    const url=R?R.u:`https://mc-heads.net/avatar/${uuid}/240`,S=R&&R.S,key=v=>v===n*n-1?"E":S?S[v]:v,solved=a=>a.every((q,k)=>key(q)===key(k));if(!S)nums=1;
    const saveName=()=>{try{const N=JSON.parse(localStorage.getItem("lbhsn")||"{}");N[uuid]=ps.selectedOptions[0]?ps.selectedOptions[0].textContent:"Skin";localStorage.setItem("lbhsn",JSON.stringify(N))}catch{}},best=HS[`slide_${n}_${uuid}`];
    let a,e,mv=0,won=0;do{a=[...Array(n*n).keys()];e=n*n-1;for(let i=0;i<200*n;i++){const r=e/n|0,c=e%n,m=[];if(r>0)m.push(e-n);if(r<n-1)m.push(e+n);if(c>0)m.push(e-1);if(c<n-1)m.push(e+1);const j=rnd(m);[a[e],a[j]]=[a[j],a[e]];e=j}}while(solved(a));
    const info=el("p","Züge: 0",box,"ex");info.style.textAlign="center";el("p",best!=null?`Deine Bestleistung mit diesem Skin (${n}×${n}): ${best} Züge`:"Noch keine Bestleistung mit diesem Skin",box,"ex").style.textAlign="center";const tools=el("div","",box);tools.style.cssText="display:flex;gap:10px;justify-content:center;align-items:center;margin-bottom:8px";
    const rf=el("img","",tools);rf.src=url;rf.style.cssText="width:72px;border-radius:6px;image-rendering:pixelated";const nb=el("button",nums?"🔢 Nummern aus":"🔢 Nummern an",tools,"fnb");nb.onclick=()=>{nums=!nums;nb.textContent=nums?"🔢 Nummern aus":"🔢 Nummern an";draw()};
    el("p",S?"Teile, die gleich aussehen, zählen als gleich.":"Gleich aussehende Teile sind hier nicht austauschbar – nutze die Nummern.",box,"ex").style.textAlign="center";
    const g=el("div","",box);g.style.cssText=`display:grid;grid-template-columns:repeat(${n},1fr);gap:2px;width:min(100%,320px);margin:auto`;
    const draw=()=>{g.replaceChildren();a.forEach((v,i)=>{const t=el("button","",g);t.style.cssText="aspect-ratio:1;border:0;padding:0;border-radius:4px;image-rendering:pixelated;cursor:pointer;"+(v===n*n-1&&!won?"background:#141c2e":`background:url(${url}) ${(v%n)*100/(n-1)}% ${(v/n|0)*100/(n-1)}%/${n*100}% ${n*100}%`);
      if(nums&&v!==n*n-1){t.textContent=v+1;t.style.cssText+=";display:flex;align-items:flex-start;justify-content:flex-start;padding:3px;font-size:12px;font-weight:700;color:#fff;text-shadow:0 0 3px #000,0 0 3px #000"}
      t.onclick=()=>{if(won)return;const r=e/n|0,c=e%n,ri=i/n|0,ci=i%n;if(Math.abs(r-ri)+Math.abs(c-ci)===1){[a[e],a[i]]=[a[i],a[e]];e=i;mv++;info.textContent="Züge: "+mv;
        if(solved(a)){won=1;draw();info.textContent=`🎉 Geschafft in ${mv} Zügen!`;{saveName();setTimeout(()=>done(mv,"_"+n+"_"+uuid),1200)}}else draw()}}})};draw()};
  gPlayers().then(P=>{if(!alive)return;box.replaceChildren();P.forEach(p=>el("option",p.display_name,ps).value=p.uuid);if(!P.length)el("option","Steve",ps).value="MHF_Steve";o.append(ps,sz);el("button","Neu mischen",o,"fnb").onclick=start;start()});return()=>alive=0}
function gHiLo(root,done){const box=el("div","Lade …",root);let alive=1;gPlayers().then(P=>{if(!alive)return;if(P.length<2){box.textContent="Dafür braucht es mindestens 2 Spieler auf dem Server.";return}let sc=0,L=rnd(P);
  const next=()=>{let R,c;for(let i=0;i<30;i++){R=rnd(P);c=rnd(GST);if(R!==L&&c[1](R)!==c[1](L))break}box.replaceChildren();el("p",`Serie: ${sc}`,box,"ex");const row=el("div","",box);row.style.cssText="display:flex;gap:16px;justify-content:center;flex-wrap:wrap;text-align:center";
    [[L,1],[R,0]].forEach(([p,s])=>{const d=el("div","",row);d.append(head(p,64));el("div",p.display_name,d).style.fontWeight="700";el("div",s?n(c[1](p)):"?",d).style.cssText="font-size:26px;margin:6px 0"});
    el("p",`Hat ${R.display_name} mehr oder weniger ${c[0]} als ${L.display_name}?`,box,"ex");const bt=el("div","",box);bt.style.textAlign="center";
    [["Mehr",1],["Weniger",0]].forEach(([t,m])=>el("button",t,bt,"fnb").onclick=()=>{const ok=(c[1](R)>c[1](L))===!!m;bt.remove();row.lastChild.lastChild.textContent=n(c[1](R));if(ok){sc++;L=R;setTimeout(next,900)}else setTimeout(()=>done(sc),1200)})};next()});return()=>alive=0}
function gSkin(root,done){const box=el("div","Lade …",root);let alive=1;gPlayers().then(P=>{if(!alive)return;if(P.length<2){box.textContent="Dafür braucht es mindestens 2 Spieler auf dem Server.";return}let r=0,sc=0;
  const next=()=>{if(r++>=10)return done(sc);const a=rnd(P),opts=[a,...P.filter(p=>p!==a).sort(()=>Math.random()-.5).slice(0,3)].sort(()=>Math.random()-.5);box.replaceChildren();el("p",`Runde ${r}/10 · Richtig: ${sc}`,box,"ex");
    const im=head(a,128);im.style.cssText="display:block;margin:10px auto;border-radius:8px";box.append(im);const g=el("div","",box);g.style.cssText="display:grid;grid-template-columns:1fr 1fr;gap:8px;max-width:360px;margin:auto";
    opts.forEach(o=>el("button",o.display_name,g,"fnb").onclick=e=>{const ok=o===a;if(ok)sc++;g.querySelectorAll("button").forEach(b=>{b.disabled=true;if(b.textContent===a.display_name)b.style.borderColor="#52e585"});e.target.style.background=ok?"#2fae5b55":"#b3413f55";setTimeout(next,800)})};next()});return()=>alive=0}
function gGuess(root,done){const box=el("div","Lade …",root);let alive=1;gPlayers().then(P=>{if(!alive)return;if(!P.length){box.textContent="Keine Spielerdaten vorhanden.";return}let r=0,sc=0;
  const next=()=>{if(r++>=5)return done(sc);const a=rnd(P),c=rnd(GST),real=Math.round(c[1](a)*10)/10;box.replaceChildren();el("p",`Runde ${r}/5 · Punkte ${sc}`,box,"ex");const h=el("div","",box);h.style.textAlign="center";h.append(head(a,64));el("p",`Schätze: ${c[0]} von ${a.display_name}`,h).style.fontWeight="700";
    const i=document.createElement("input");i.type="number";i.min=0;i.step="any";i.placeholder="Dein Tipp";i.style.cssText="padding:10px;border-radius:8px;border:1px solid var(--ln);background:var(--pn);color:var(--fg);font:inherit;width:160px";h.append(i);const b=el("button","Tippen",h,"fnb");b.style.marginLeft="8px";const out=el("p","",h);
    b.onclick=()=>{if(b.dataset.n)return next();const g=Math.max(+i.value||0,0),pts=Math.max(0,100-Math.round(Math.abs(Math.log((g+1)/(real+1)))*100));sc+=pts;out.textContent=`Richtig: ${n(real)} · dein Tipp: ${n(g)} → +${pts} Punkte`;b.textContent="Weiter";b.dataset.n=1}};next()});return()=>alive=0}
function gClick(root,done){let S={b:0,t:0,p:1,h:0,m:0,ts:Date.now()};try{Object.assign(S,JSON.parse(localStorage.getItem("lbclk")||"{}"))}catch{}const rate=()=>S.h+S.m*8,sv=()=>{S.ts=Date.now();try{localStorage.setItem("lbclk",JSON.stringify(S))}catch{}};
  const off=Math.min((Date.now()-S.ts)/1e3,28800)*rate();if(off>0){S.b+=off;S.t+=off}
  const info=el("p","",root);info.style.cssText="text-align:center;font-size:20px;font-weight:700";const bt=el("button","⛏️",root);bt.style.cssText="display:block;margin:10px auto;width:150px;height:150px;font-size:70px;border-radius:16px;border:1px solid var(--ln);background:var(--pn);cursor:pointer;user-select:none";
  const sh=el("div","",root);sh.style.cssText="display:grid;gap:8px;max-width:380px;margin:12px auto";const cost={p:()=>Math.ceil(15*1.18**(S.p-1)),h:()=>Math.ceil(50*1.18**S.h),m:()=>Math.ceil(400*1.2**S.m)};
  const txt=()=>info.textContent=`🧱 ${n(Math.floor(S.b))} Blöcke (${n(rate())}/s)`;
  const upd=()=>{txt();sh.replaceChildren();[["p","⛏️ Bessere Spitzhacke","+1 pro Klick",S.p-1],["h","🧟 Zombie-Helfer","+1 pro Sekunde",S.h],["m","🏭 Mine","+8 pro Sekunde",S.m]].forEach(([k,t,d,c])=>{const b=el("button",`${t} (${c}) – ${n(cost[k]())} 🧱 · ${d}`,sh,"fnb");b.disabled=S.b<cost[k]();b.onclick=()=>{S.b-=cost[k]();S[k]++;upd()}})};
  bt.onclick=()=>{S.b+=S.p;S.t+=S.p;txt()};const iv=setInterval(()=>{S.b+=rate();S.t+=rate();upd();sv()},1000);upd();
  const fin=el("button","Beenden & Ergebnis speichern",root,"fnb");fin.style.cssText+=";display:block;margin:14px auto";fin.onclick=()=>{clearInterval(iv);sv();done(Math.floor(S.t))};return()=>{clearInterval(iv);sv()}}
GAMES.push(["pixel","🧱 Pixel-Nachbau","Ein Block-Bild blitzt kurz auf – bau es aus dem Gedächtnis nach. Fehlerfrei geht's eine Stufe höher, mit Fehlern kostet's ein Herz.",gPixel,0," Punkte"]);
GAMES.push(["shield","🛡️ Schild-Block","Pfeile kommen von links und rechts – halte den Schild rechtzeitig auf die richtige Seite (← / → oder tippen).",gShield,0," Pfeile"]);
GAMES.push(["creeper","💥 Creeper-Entschärfen","Der Creeper zischt – je länger du dich traust, desto mehr Punkte. Aber wann er explodiert, weiß niemand. 5 Creeper.",gCreeper,0," Punkte"]);
GAMES.push(["crit","⚔️ Kritischer Treffer","Schlag zu, wenn der Pfeil im grünen Feld ist – ganz oben gibt's einen kritischen Treffer. Es wird immer schneller.",gCrit,0," Punkte"]);
GAMES.push(["cooldown","🗡️ Angriffs-Cooldown","Zombies kommen – nur mit vollem Schwert-Balken erledigst du sie. Wer zu früh schlägt, verliert Zeit.",gCooldown,0," Zombies"]);
GAMES.push(["door","🚪 Tür-Timing","Öffne die Tür für Dorfbewohner, schließ sie vor Zombies. Tippen oder Leertaste.",gDoor,0," gerettet"]);
GAMES.push(["switch","🛤️ Loren-Weichen","Stell die Weichen so, dass jede Lore an der Station mit ihrer Farbe ankommt.",gSwitch,0," Loren"]);
GAMES.push(["chest","📦 Truhen-Memory","Merk dir, was wo in der Truhe liegt – dann zeig, wo das gesuchte Item war.",gChest,0," Punkte"]);
GAMES.push(["path","🔦 Wegfinder","Ein Weg durch die Höhle leuchtet kurz auf – geh ihn danach im Dunkeln nach.",gPath,0," Punkte"]);
GAMES.push(["recipe","🛠️ Rezept-Blitz","Ein Rezept blitzt kurz auf – leg es aus dem Gedächtnis in die Werkbank.",gRecipe,0," Punkte"]);
GAMES.push(["mobseq","🧟 Mob-Reihenfolge","Mobs erscheinen nacheinander – tippe sie in derselben Reihenfolge. Jede Runde einer mehr.",gMobSeq,0," Mobs"]);
GAMES.push(["diff","🔍 Fehlersuche","Zwei Bauten, fünf Unterschiede – finde sie, bevor die Zeit abläuft.",gDiff,0," Punkte"]);
GAMES.push(["logic","🧩 Diamanten-Logik","Lies die Hinweise und finde heraus, wer welches Item und wie viele Diamanten hat.",gLogic,0," Punkte"]);
GAMES.push(["tower","🗼 Türme vergleichen","Zwei Türme werden nacheinander kurz gezeigt – welcher war höher?",gTower,0," richtig"]);
GAMES.push(["where","📍 Ort-Erkennen","Ein Ort von eurem Server wird genannt – tippe auf der echten Karte, wo er liegt.",gWhere,0," Punkte"]);
GAMES.push(["trade","💚 Dorfbewohner-Handel","12 Tage Markt: billig einkaufen, teuer verkaufen. Am Ende zählen deine Smaragde.",gTrade,0," Smaragde"]);
GAMES.push(["redstone","⚡ Redstone-Rätsel","Drehe die Leitungen, bis die Lampe leuchtet – so viele Rätsel wie möglich in 90 Sekunden.",gRedstone,0," Rätsel"]);
GAMES.push(["snake","🛤️ Lore-Snake","Sammle Erze mit der Lore – jede Erzader macht deine Schienen länger.",gSnake,0," Punkte"]);
GAMES.push(["craftle","🧩 Craftle","Das tägliche Crafting-Rätsel: Errate das Rezept in 6 Versuchen.",gCraftle,0," Punkte"]);
GAMES.push(["whobuilt","🏗️ Wer hat's gebaut?","Ein Bild aus der Galerie – errate, wer es gebaut hat.",gWhoBuilt,0," / 10"]);
GAMES.push(["statsguess","🔎 Stats-Raten","Du siehst nur Statistiken – errate, welcher Spieler das ist. 10 Runden.",gStatsGuess,0," / 10"]);
GAMES.push(["stack","🧱 Block-Stapeln","Tippe im richtigen Moment, damit der Block auf dem Turm landet. Was übersteht, fällt weg.",gStack,0,""],
["bow","🏹 Bogenschießen","Zieh den Bogen mit dem Finger nach links unten zurück und lass los. 5 Pfeile, Treffer in der Mitte zählen mehr.",gBow,0,""],
["fish","🎣 Angeln","Tippe, wenn der Haken im grünen Bereich ist. Mit jedem Wurf wird der Bereich kleiner.",gFish,0,""],
["cart","🛒 Loren-Fahrt","Tippe links oder rechts, um die Spur zu wechseln. Münzen sammeln, Steinen ausweichen.",gCart,0,""],
["mem","🧠 Memory","Finde alle acht Paare mit möglichst wenigen Zügen.",gMem,1," Züge"],
["note","🎵 Notenblock-Memory","Merk dir die Folge aus Farben und Tönen und spiel sie nach. Sie wird jede Runde länger.",gNote,0,""],
["g2048","🔮 2048 mit Items","Wische oder nutze die Pfeiltasten. Gleiche Items verschmelzen: Holz, Stein, Eisen, Gold, Diamant …",g2048,0,""],
["mine","💣 Minensucher","Decke alle Felder ohne Mine auf. Feldgröße und Minenzahl stellst du selbst ein. Rechtsklick oder Flaggen-Modus setzt Flaggen.",gMine,1," s"],
["slide","🧩 Schiebepuzzle","Setz den Skin-Kopf eines Spielers vom Winter SMP wieder zusammen, in 3×3 oder 4×4.",gSlide,1," Züge"],
["hilo","📈 Höher oder niedriger","Hat der nächste Spieler mehr oder weniger? Wie lang ist deine Serie?",gHiLo,0,""],
["skin","🕵️ Skin-Raten","Welcher Spieler gehört zu diesem Kopf? 10 Runden.",gSkin,0,""],
["guess","🎲 Schätzspiel","Schätze Werte echter Spieler wie Diamanten oder Tode. Je näher, desto mehr Punkte (max. 500).",gGuess,0,""],
["clicker","⛏️ Block-Clicker","Klick Blöcke ab, kauf Helfer und Minen. Der Fortschritt bleibt gespeichert und läuft bis zu 8 Stunden offline weiter.",gClick,0,""]);
function bestBox(c,k,low,u){const d=el("div","",c,"ex");
  if(k==="slide"){let N={};try{N=JSON.parse(localStorage.getItem("lbhsn")||"{}")}catch{}
    const L=Object.entries(HS).filter(([a])=>a.startsWith("slide_")).map(([a,v])=>{const[,n,id]=a.split("_");return[`${N[id]||"Skin"} ${n}×${n}`,v]}).sort((a,b)=>a[1]-b[1]);
    d.textContent=L.length?"Beste pro Skin: "+L.slice(0,3).map(x=>`${x[0]}: ${x[1]} Züge`).join(" · ")+(L.length>3?` · +${L.length-3} weitere`:""):"Noch kein Ergebnis";return}
  d.textContent=hsBest(k,low)!=null?`Beste: ${hsBest(k,low)}${u}`:"Noch kein Ergebnis"}
function gMenu(){const box=$("gm");if(GSTOP){GSTOP();GSTOP=null}box.replaceChildren();el("h1","Minispiele",box);el("p","Kleine Spiele für zwischendurch. Dein Highscore wird auf diesem Gerät gespeichert – für die 🌍 globale Bestenliste bekommst du am Ende einen Code, den du im Spiel mit /rekord eintippst.",box,"ex");
  const g=el("div","",box,"gg");const RP=OV.showRecords!==false?recLoad():null,wk=OV.showTour!==false&&OV.showRecords!==false?tourWeek(0).game:null;
  [...GAMES].sort((a,z)=>(z[0]===wk)-(a[0]===wk)).forEach(([k,t,d,,low,u])=>{const c=el("div","",g,"gcard"+(k===wk?" gwk":""));if(k===wk)el("div","🏆 Spiel der Woche",c,"gwkb");el("h3",t,c);el("p",d,c,"ex");bestBox(c,k,low,u);
    if(RP&&REC_GAMES.includes(k)){const r=el("div","",c,"grec ex");RP.then(R=>{const L=(R.top[k]||[]).slice(0,3);r.textContent="";if(!L.length){r.textContent="🌍 Noch kein Weltrekord";return}r.append(document.createTextNode("🌍 "));L.forEach((x,i)=>{if(i)r.append(document.createTextNode(" · "));el("b",`${["🥇","🥈","🥉"][i]} ${x.n}`,r);r.append(document.createTextNode(` ${n(x.v)}${u}`))})})}el("button","Spielen",c,"fnb").onclick=()=>gPlay(k)});tourBox(box)}
function gPlay(k){const box=$("gm"),[,t,d,fn,low,u]=GAMES.find(x=>x[0]===k);if(GSTOP){GSTOP();GSTOP=null}box.replaceChildren();
  const h=el("div","",box);h.style.cssText="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap";el("h1",t,h).style.fontSize="26px";const hb=el("div","",h);hb.style.cssText="display:flex;gap:8px";el("button",$("gm").classList.contains("gfs")?"✕ Vollbild beenden":"⛶ Vollbild",hb,"fnb gfsb").onclick=gFull;el("button","← Alle Spiele",hb,"fnb").onclick=()=>{gFullOff();gMenu()};
  el("p",d,box,"ex");const root=el("div","",box),res=el("div","",box,"gres");root.style.margin="14px 0";
  GSTOP=fn(root,(score,sfx)=>{if(GSTOP){GSTOP();GSTOP=null}const nb=score==null?0:hsSave(k+(sfx||""),score,low);res.replaceChildren();el("h2",score==null?"💥 Verloren – nochmal versuchen!":`Ergebnis: ${score}${u}${nb?" 🏆 Neuer Highscore!":""}`,res);if(score!=null&&(REC_LOW[k]||score>0)&&OV.showRecords!==false)recBox(res,k,score,nb);el("button","Nochmal",res,"fnb").onclick=()=>gPlay(k);res.scrollIntoView({behavior:"smooth",block:"center"})})}

// Vollbild: echtes Vollbild, wo der Browser es kann – sonst (z. B. iPhone) füllt das Spiel den Bildschirm im Browser
function gFull(){const b=$("gm");if(b.classList.contains("gfs"))return gFullOff();b.classList.add("gfs");document.body.style.overflow="hidden";
  const r=b.requestFullscreen||b.webkitRequestFullscreen;if(r)try{const x=r.call(b);if(x&&x.catch)x.catch(()=>{})}catch{}
  b.querySelectorAll(".gfsb").forEach(x=>x.textContent="✕ Vollbild beenden")}
function gFullOff(){const b=$("gm");b.classList.remove("gfs");document.body.style.overflow="";const ex=document.exitFullscreen||document.webkitExitFullscreen;
  if(document.fullscreenElement||document.webkitFullscreenElement)try{const x=ex.call(document);if(x&&x.catch)x.catch(()=>{})}catch{}b.querySelectorAll(".gfsb").forEach(x=>x.textContent="⛶ Vollbild")}
document.addEventListener("fullscreenchange",()=>{if(!document.fullscreenElement&&$("gm").classList.contains("gfs"))gFullOff()});
