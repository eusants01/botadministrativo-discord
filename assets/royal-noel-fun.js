/* Família Royal · Vila de Natal 2026 — funções natalinas (100% no navegador).
   Pixel art, contagem regressiva, advento, amigo secreto com links, cartões em PNG,
   árvore para decorar, jogos (Trenó, Quiz, Memória), Rádio Royal e busca do Floquinho.
   Nada aqui altera dados do Discord ou do banco: o que é pessoal fica no localStorage. */
(()=>{'use strict';
const R=window.RoyalNoel;if(!R){console.error('royal-noel.js não carregou');return}
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const {esc,toast,store}=R;
const reduce=R.reduce;
const rand=(seed=>()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296});
const shuffle=(arr,rng=Math.random)=>{const a=arr.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(rng()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
const norm=s=>String(s).normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().trim();
const CAST=$$('#cast-grid .cast-card').map(c=>({nome:c.querySelector('b').textContent.trim(),desc:c.querySelector('p').textContent.trim()}));
const COUPLES=[['Bruna','Sants'],['Bebeca','Kiev'],['Nathy','Golgos'],['Naty','Gostosaodanaty']];

/* ================================================================ Pixel art */
const FLOQ=[
"..........OO....",".........OWWO...","......OOOOWWO...",".....ORRRDOO....","....ORRRRRDO....","...ORRRRRRRDO...",
"..OWWSWWSWWSWO..","..OSWWSWWSWWSO..",".OWWWWWWWWWWWWO.",".OWWKKWWWWKKWWO.",".OWWKKWWWWKKWWO.",".OWPPWWKKWWPPWO.",
".OWWWWWWWWWWWWO.",".OSWWWWWWWWWWSO.",".OSSWWSWWSWWSSO.","..OO.OOO.OOO.OO."];
const PAL={O:'#3b1f27',W:'#ffffff',S:'#dfe7f3',R:'#e0435a',D:'#b8283f',K:'#2a1620',P:'#ff9fb0',Y:'#f2b544',G:'#2f7a59',H:'#1d5a42',B:'#8a5a3c',L:'#f9d3da',N:'#ffffff',M:'#e3ebf6'};
function gridSVG(rows,label=''){
  const h=rows.length,w=rows[0].length;let out='';
  for(let y=0;y<h;y++){let x=0;const row=rows[y];while(x<w){const c=row[x];if(c==='.'||!PAL[c]){x++;continue}let x2=x;while(x2<w&&row[x2]===c)x2++;out+=`<rect x="${x}" y="${y}" width="${x2-x}" height="1" class="px-${c}"/>`;x=x2}}
  return `<svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMax slice"${label?` role="img" aria-label="${esc(label)}"`:' aria-hidden="true"'}>${out}</svg>`;
}
function landRows(W,H,seed){
  const rng=rand(seed),g=Array.from({length:H},()=>Array(W).fill('.'));
  const put=(x,y,c)=>{if(x>=0&&x<W&&y>=0&&y<H)g[y][x]=c};
  const back=x=>Math.round(H-(13+4*Math.sin(x/14+seed)+2.5*Math.sin(x/5.3+1)));
  const front=x=>Math.round(H-(6+2*Math.sin(x/9+2+seed)));
  for(let x=0;x<W;x++)for(let y=back(x);y<H;y++)put(x,y,'L');
  // pinheiros
  for(let x=4+Math.floor(rng()*6);x<W-4;x+=9+Math.floor(rng()*14)){
    const h=9+Math.floor(rng()*11),base=back(x)+1,top=base-h;
    for(let i=0;i<h;i++){const y=top+i,half=Math.floor(i*0.55)+(i%3===2?1:0);for(let dx=-half;dx<=half;dx++)put(x+dx,y,dx>0?'H':'G');if(i%3===0){put(x-half,y,'N');if(half>0)put(x-half+1,y,'N')}}
    put(x,top-1,'Y');put(x,base,'B');put(x,base+1,'B');
    for(let k=0;k<Math.max(2,h/3);k++){const i=2+Math.floor(rng()*(h-3)),y=top+i,half=Math.floor(i*0.55);put(x-half+1+Math.floor(rng()*Math.max(1,half*2-1)),y,rng()<.5?'R':'Y')}
  }
  for(let x=0;x<W;x++){const f=front(x);for(let y=f;y<H;y++)put(x,y,y===f&&rng()<.18?'M':'N');if(rng()<.04)put(x,f+2,'M')}
  // presentes
  for(let x=10+Math.floor(rng()*20);x<W-6;x+=26+Math.floor(rng()*30)){const f=front(x)-3,c=rng()<.5?'R':'G';for(let dy=0;dy<3;dy++)for(let dx=0;dx<4;dx++)put(x+dx,f+dy,dx===1?'Y':c);put(x+1,f-1,'Y');put(x+2,f-1,'Y')}
  return g.map(r=>r.join(''));
}
function renderPixels(){
  $$('[data-pixel=floquinho]').forEach(e=>{if(!e.firstChild)e.innerHTML=gridSVG(FLOQ)});
  $$('[data-pixel=land]').forEach(e=>{const h=e.clientHeight||150,cols=Math.max(80,Math.min(520,Math.ceil((e.clientWidth||1200)/(h/40))));if(e.dataset.cols==String(cols))return;e.dataset.cols=cols;e.innerHTML=gridSVG(landRows(cols,40,Number(e.dataset.seed||3)))});
}
function drawGrid(ctx,rows,x,y,s){rows.forEach((row,j)=>{for(let i=0;i<row.length;i++){const c=PAL[row[i]];if(row[i]==='.'||!c)continue;ctx.fillStyle=c;ctx.fillRect(Math.round(x+i*s),Math.round(y+j*s),Math.ceil(s),Math.ceil(s))}})}

/* ============================================================ Data e hora */
function brNow(){const p=Object.fromEntries(new Intl.DateTimeFormat('en-CA',{timeZone:'America/Sao_Paulo',year:'numeric',month:'numeric',day:'numeric'}).formatToParts(new Date()).map(x=>[x.type,x.value]));return{y:+p.year,m:+p.month,d:+p.day}}
const brMidnightUTC=(y,m,d)=>Date.UTC(y,m-1,d,3,0,0); // Brasília = UTC-3
function countdownTarget(){
  const now=Date.now(),{y}=brNow(),xmas=brMidnightUTC(y,12,25),boxing=brMidnightUTC(y,12,26),ny=brMidnightUTC(y+1,1,1);
  if(now<xmas)return{t:xmas,label:'Para o Natal.',party:false};
  if(now<boxing)return{t:ny,label:`Para ${y+1}.`,party:'natal'};
  if(now<ny)return{t:ny,label:`Para ${y+1}.`,party:false};
  return{t:brMidnightUTC(y,12,25),label:'Para o Natal.',party:false};
}
function tickCountdown(){
  const c=countdownTarget(),ms=Math.max(0,c.t-Date.now()),d=Math.floor(ms/864e5),h=Math.floor(ms/36e5)%24,m=Math.floor(ms/6e4)%60,s=Math.floor(ms/1e3)%60;
  const pad=n=>String(n).padStart(2,'0');
  const box=$('#countdown');if(box){box.querySelector('[data-cd=d]').textContent=pad(d);box.querySelector('[data-cd=h]').textContent=pad(h);box.querySelector('[data-cd=m]').textContent=pad(m);box.querySelector('[data-cd=s]').textContent=pad(s)}
  const label=$('#countdown-label');if(label)label.textContent=c.party==='natal'?'Feliz Natal!':d===0?'É amanhã!':`Faltam ${d} dia${d===1?'':'s'}.`;
  const sub=$('#countdown-sub');if(sub)sub.textContent=c.label;
  const daysToXmas=Math.max(0,Math.ceil((brMidnightUTC(brNow().y,12,25)-Date.now())/864e5));
  ['#stat-days','#village-days'].forEach(sel=>{const e=$(sel);if(e)e.textContent=c.party==='natal'?'🎄':daysToXmas})
}

/* ================================================================ Advento */
const ADVENT=[
 null,
 {k:'Curiosidade',i:'i-spark',t:'A primeira árvore com luz elétrica',x:'Em 1882, Edward Johnson, sócio de Thomas Edison, acendeu uma árvore com 80 lâmpadas vermelhas, brancas e azuis em Nova York.'},
 {k:'Desafio',i:'i-chat',t:'Apelido natalino',x:'Troque seu apelido no Discord por algo com clima de Natal até amanhã. Vale "Floquinho", "Rena do Sants", o que a criatividade mandar!'},
 {k:'Mimo',i:'i-mail',t:'Um cartão prontinho',x:'Hoje a Vila te dá um cartão de Natal. Escolha o modelo, escreva duas linhas e mande para alguém da Família.',a:['Criar cartão','#cartoes']},
 {k:'Curiosidade',i:'i-spark',t:'Papai Noel de vermelho',x:'O bom velhinho já aparecia de roupa vermelha em ilustrações do século 19, bem antes das propagandas famosas de refrigerante.'},
 {k:'Desafio',i:'i-heart',t:'Recado de carinho',x:'Abra o perfil de alguém da Família e deixe um recado bonito. Quem recebe aprova antes de aparecer.',a:['Ver integrantes','#membros']},
 {k:'Curiosidade',i:'i-music',t:'Noite Feliz tem mais de 200 anos',x:'"Stille Nacht" foi cantada pela primeira vez em 1818, numa igrejinha de Oberndorf, na Áustria. Ligue a Rádio Royal para ouvir a versão de caixinha de música.',a:['Ligar rádio','radio']},
 {k:'Jogo',i:'i-game',t:'Pilote o trenó',x:'Desafio do dia: faça 15 pontos no Trenó Royal sem perder as três vidas.',a:['Jogar','#jogos']},
 {k:'Curiosidade',i:'i-spark',t:'Panetone italiano',x:'O panetone nasceu em Milão, na Itália, e chegou ao Brasil com os imigrantes italianos. Hoje é a cara do nosso Natal.'},
 {k:'Desafio',i:'i-chat',t:'Bom dia natalino',x:'Mande um "bom dia" bem natalino no chat geral do Discord e marque duas pessoas da Família.'},
 {k:'Mimo',i:'i-star',t:'Enfeite novo',x:'O Floquinho separou um enfeite especial: pendure uma coroa dourada na sua árvore.',a:['Decorar árvore','#arvore']},
 {k:'Curiosidade',i:'i-spark',t:'Jingle Bells no espaço',x:'Em dezembro de 1965, os astronautas da Gemini 6 tocaram Jingle Bells com uma gaita e sininhos. Foi uma das primeiras músicas tocadas no espaço.'},
 {k:'Desafio',i:'i-cal',t:'Bora pro evento?',x:'Confira a agenda da Família e confirme presença no próximo encontro.',a:['Ver eventos','#eventos']},
 {k:'Curiosidade',i:'i-gift',t:'Meias na lareira',x:'A tradição de pendurar meias vem de lendas sobre São Nicolau, que teria deixado moedas de ouro em meias secando perto do fogo.'},
 {k:'Jogo',i:'i-book',t:'Você conhece a Royal?',x:'Faça o Quiz da Família e tente gabaritar. Quem é a esposa do Kiev mesmo?',a:['Fazer quiz','#jogos=quiz']},
 {k:'Desafio',i:'i-spark',t:'Apoie um talento',x:'Passe na página de Talentos e curta uma criação de alguém da comunidade.',a:['Ver talentos','#talentos']},
 {k:'Curiosidade',i:'i-crown',t:'Nosso primeiro Natal',x:'A Família Royal nasceu em 28 de janeiro de 2026. Este é o nosso primeiro Natal juntos, e você faz parte dele!'},
 {k:'Mimo',i:'i-music',t:'Clima de Natal',x:'Coloque a Rádio Royal para tocar enquanto conversa no Discord. Quatro clássicos em caixinha de música.',a:['Ligar rádio','radio']},
 {k:'Desafio',i:'i-gift',t:'Amigo secreto',x:'Organize o amigo secreto da sua turma: monte a lista, sorteie e mande os links no privado.',a:['Organizar','#amigo-secreto']},
 {k:'Curiosidade',i:'i-sun',t:'Natal no verão',x:'No Brasil e na Austrália o Natal cai no verão. Muita gente comemora com piscina, praia e sorvete.'},
 {k:'Desafio',i:'i-photo',t:'Print natalino',x:'Tire um print do seu personagem com roupa de Natal no seu jogo favorito e poste no Discord.'},
 {k:'Curiosidade',i:'i-sun',t:'O dia mais longo',x:'Por volta de 21 de dezembro acontece o solstício: no hemisfério sul, é o dia mais longo do ano.'},
 {k:'Mimo',i:'i-user',t:'Perfil de Natal',x:'Atualize sua frase de destaque no perfil Royal com algo natalino. Fica até o fim da temporada!',a:['Editar perfil','#meu-perfil']},
 {k:'Desafio',i:'i-mail',t:'Obrigado, equipe',x:'Mande um cartão de Natal para alguém da equipe que cuida da nossa casa.',a:['Criar cartão','#cartoes']},
 {k:'Especial',i:'i-tree',t:'Feliz Véspera de Natal!',x:'Obrigado por fazer parte da Família Royal. Que a noite seja cheia de abraços e que 2027 seja ainda mais nosso. ♥'}
];
const adventOrder=shuffle(Array.from({length:24},(_,i)=>i+1),rand(2026));
let adventOpened=new Set((store.get('advento-2026',[])||[]).filter(n=>Number.isInteger(n)&&n>=1&&n<=24));
function adventUnlocked(n){const {y,m,d}=brNow();return y>2026||(y===2026&&m===12&&d>=n)}
function renderAdvent(sel){
  const grid=$('#advent-grid');if(!grid)return;const {y,m,d}=brNow(),today=(y===2026&&m===12)?d:0;
  grid.innerHTML=adventOrder.map(n=>{const open=adventOpened.has(n),locked=!adventUnlocked(n);return `<button type="button" class="door${open?' opened':''}${locked?' locked':''}${n===today&&!open?' today':''}${sel===n?' selected':''}" data-door="${n}" aria-label="Dia ${n}${locked?', bloqueado':open?', aberto':''}"><span class="door-in"><svg><use href="#${ADVENT[n].i}"></use></svg></span><span class="door-face">${n}<small>dez</small></span></button>`}).join('');
  $('#advent-progress').textContent=adventOpened.size;
}
function showAdvent(n){
  const it=ADVENT[n],box=$('#advent-detail');
  box.innerHTML=`<div class="big-icon"><svg><use href="#${it.i}"></use></svg></div><span class="kicker">${esc(n)} de dezembro · ${esc(it.k)}</span><h3>${esc(it.t)}</h3><p>${esc(it.x)}</p>${it.a?(it.a[1]==='radio'?`<button class="btn btn-red" type="button" data-radio>${esc(it.a[0])}</button>`:`<a class="btn btn-red" href="${esc(it.a[1])}">${esc(it.a[0])} →</a>`):''}`;
}
function clickDoor(n){
  if(!adventUnlocked(n)){const {m}=brNow();toast('Ainda não!',m===12?`Essa janelinha abre no dia ${n} de dezembro.`:'O calendário começa em 1º de dezembro.');return}
  const first=!adventOpened.has(n);adventOpened.add(n);store.set('advento-2026',[...adventOpened]);renderAdvent(n);showAdvent(n);
  if(first)sparkle($(`[data-door="${n}"]`));
}
function sparkle(el){if(!el||reduce.matches)return;const r=el.getBoundingClientRect();for(let i=0;i<10;i++){const s=document.createElement('span');s.textContent=['✦','✧','❄','♥'][i%4];Object.assign(s.style,{position:'fixed',left:r.left+r.width/2+'px',top:r.top+r.height/2+'px',zIndex:90,pointerEvents:'none',color:['#f2b544','#e0435a','#3c7ed6','#2f7a59'][i%4],fontSize:'18px',transition:'transform .9s ease-out, opacity .9s'});document.body.append(s);const a=i/10*Math.PI*2;requestAnimationFrame(()=>{s.style.transform=`translate(${Math.cos(a)*70}px,${Math.sin(a)*70}px) scale(.6)`;s.style.opacity='0'});setTimeout(()=>s.remove(),950)}}

/* ========================================================== Amigo secreto */
let ss={people:store.get('ss-people',[]),result:store.get('ss-result',null)};
if(!Array.isArray(ss.people))ss.people=[];
function ssSave(){store.set('ss-people',ss.people);store.set('ss-result',ss.result)}
function ssAdd(name){name=String(name).replace(/\s+/g,' ').trim().slice(0,32);if(!name)return false;if(ss.people.some(p=>norm(p)===norm(name)))return false;if(ss.people.length>=60){toast('Lista cheia','Máximo de 60 participantes.');return false}ss.people.push(name);return true}
function ssRender(){
  const list=$('#ss-list');
  list.innerHTML=ss.people.length?ss.people.map((p,i)=>`<li>${esc(p)}<button type="button" data-ss-remove="${i}" aria-label="Remover ${esc(p)}">✕</button></li>`).join(''):'<li class="empty-hint">Ninguém na lista ainda.</li>';
  const stale=ss.result&&(ss.result.pairs.length!==ss.people.length||ss.result.pairs.some(([g])=>!ss.people.includes(g)));
  $('#ss-status').textContent=ss.people.length<3?`Adicione pelo menos 3 pessoas (${ss.people.length}/3).`:stale?'A lista mudou depois do sorteio. Sorteie de novo para valer.':ss.result?`Sorteio feito em ${new Date(ss.result.created).toLocaleString('pt-BR')}.`:`${ss.people.length} participantes. Tudo pronto para sortear!`;
  $('#ss-draw').disabled=ss.people.length<3;
  const env=$('#ss-envelopes');
  if(!ss.result){env.innerHTML='<div class="empty">Os envelopes aparecem aqui depois do sorteio.</div>';return}
  env.innerHTML=ss.result.pairs.map(([g],i)=>`<article class="envelope"><small>Envelope de</small><b>${esc(g)}</b><div class="env-actions"><button class="chip-btn" type="button" data-ss-copy="${i}"><svg><use href="#i-copy"></use></svg> Copiar link</button><button class="chip-btn ghost" type="button" data-ss-peek="${i}">Ver aqui</button></div><div class="env-secret" hidden></div></article>`).join('');
}
function forbidden(a,b){const na=norm(a),nb=norm(b);if(na===nb)return true;if(!$('#ss-couples').checked)return false;return COUPLES.some(([x,y])=>(norm(x)===na&&norm(y)===nb)||(norm(x)===nb&&norm(y)===na))}
function ssDraw(){
  const people=ss.people.slice();if(people.length<3)return;
  let best=null;
  for(let t=0;t<4000&&!best;t++){const perm=shuffle(people);if(people.every((p,i)=>!forbidden(p,perm[i])))best=perm}
  if(!best){toast('Não deu para sortear','Com essas regras, alguém ficaria sem par. Desmarque "casais" ou adicione mais gente.');return}
  ss.result={group:$('#ss-group').value.trim().slice(0,40)||'Amigo secreto da Royal',value:$('#ss-value').value.trim().slice(0,24),date:$('#ss-date').value,created:Date.now(),pairs:people.map((p,i)=>[p,best[i]])};
  ssSave();ssRender();sparkle($('#ss-draw'));toast('Sorteio feito! 🎁','Agora copie o link de cada pessoa e mande no privado.');
}
const KEY='RoyalNatal2026';
function encodeSecret(obj){const bytes=new TextEncoder().encode(JSON.stringify(obj));let s='';bytes.forEach((b,i)=>s+=String.fromCharCode(b^KEY.charCodeAt(i%KEY.length)));return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')}
function decodeSecret(code){try{const bin=atob(code.replace(/-/g,'+').replace(/_/g,'/'));const bytes=Uint8Array.from(bin,(c,i)=>c.charCodeAt(0)^KEY.charCodeAt(i%KEY.length));const o=JSON.parse(new TextDecoder().decode(bytes));return typeof o.g==='string'&&typeof o.r==='string'?o:null}catch{return null}}
function secretLink(i){const [g,r]=ss.result.pairs[i];return `${location.origin}${location.pathname.startsWith('/membro/')?'/':location.pathname}#revelar=${encodeSecret({g,r,n:ss.result.group,v:ss.result.value,d:ss.result.date})}`}
function fmtDate(iso){if(!/^\d{4}-\d{2}-\d{2}$/.test(iso||''))return '';const [y,m,d]=iso.split('-');return `${d}/${m}/${y}`}
function renderReveal(){
  const code=(location.hash.split('=')[1]||'').trim(),o=code&&decodeSecret(code),env=$('#reveal-envelope');env.classList.remove('open');
  if(!o){$('#reveal-title').textContent='Envelope não encontrado';$('#reveal-help').textContent='Esse link parece incompleto. Peça para quem organizou mandar de novo.';$('#reveal-open').hidden=true;$('#reveal-name').textContent='?';$('#reveal-hi').textContent='Ops!';$('#reveal-info').textContent='';return}
  $('#reveal-open').hidden=false;$('#reveal-title').textContent=`${o.g}, chegou seu envelope!`;$('#reveal-help').textContent=`${o.n||'Amigo secreto'}. Abra só quando estiver sozinho(a). Segredo é segredo!`;
  $('#reveal-hi').textContent=`Oi, ${o.g}!`;$('#reveal-name').textContent=o.r;$('#reveal-info').textContent=[o.v&&`Valor: ${o.v}`,fmtDate(o.d)&&`Revelação: ${fmtDate(o.d)}`].filter(Boolean).join(' · ');
}

/* =============================================================== Cartões */
const MSGS=['Que o seu Natal seja cheio de amor, risadas e da Família por perto. Feliz Natal!','Obrigado por fazer parte da minha história este ano. Que venha 2027 com muito mais!','Feliz Natal! Que a sua noite tenha luz, comida boa e gente querida.','Você é presente o ano todo. Um Natal lindo pra você!','Que o Papai Noel traga tudo o que você merece, e que não seja carvão. Feliz Natal!','Família não é só sangue, é quem fica. Obrigado por ficar. Feliz Natal!','Um brinde às conversas no Discord, às risadas e a tudo que ainda vamos viver. Feliz Natal!','Que a magia do Natal fique com você até o Natal que vem. ♥'];
let msgIdx=0;const imgCache={};
function loadImg(src){if(imgCache[src])return imgCache[src];imgCache[src]=new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src=src});return imgCache[src]}
function wrap(ctx,text,maxW){const words=String(text).split(/\s+/),lines=[];let line='';for(const w of words){const t=line?line+' '+w:w;if(ctx.measureText(t).width>maxW&&line){lines.push(line);line=w}else line=t}if(line)lines.push(line);return lines}
function star(ctx,x,y,r,fill){ctx.beginPath();for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5,rr=i%2?r*.45:r;ctx.lineTo(x+Math.cos(a)*rr,y+Math.sin(a)*rr)}ctx.closePath();ctx.fillStyle=fill;ctx.fill()}
function heart(ctx,x,y,s,fill){ctx.save();ctx.translate(x,y);ctx.scale(s/24,s/24);ctx.beginPath();ctx.moveTo(0,8);ctx.bezierCurveTo(-14,-2,-10,-16,0,-8);ctx.bezierCurveTo(10,-16,14,-2,0,8);ctx.fillStyle=fill;ctx.fill();ctx.restore()}
function gift(ctx,x,y,s){ctx.fillStyle='#e0435a';ctx.fillRect(x-s/2,y-s/3,s,s*.75);ctx.fillStyle='#c8344b';ctx.fillRect(x-s/2-4,y-s/2.2,s+8,s*.22);ctx.fillStyle='#f2b544';ctx.fillRect(x-s*.09,y-s/2.2,s*.18,s*.95);ctx.beginPath();ctx.ellipse(x-s*.2,y-s*.55,s*.2,s*.12,-.5,0,7);ctx.ellipse(x+s*.2,y-s*.55,s*.2,s*.12,.5,0,7);ctx.fill()}
let drawSeq=0;
async function drawCard(){
  const cv=$('#card-canvas');if(!cv)return;const ctx=cv.getContext('2d'),W=cv.width,H=cv.height,f=$('#card-form'),tpl=f.tpl.value,to=f.to.value.trim(),from=f.from.value.trim(),msg=f.msg.value.trim(),sticker=f.sticker.value,seq=++drawSeq;
  try{await Promise.all(['700 80px Fredoka','700 40px Caveat','600 26px Nunito','500 22px "Pixelify Sans"'].map(x=>document.fonts.load(x)))}catch{}
  let photo=null,crest=null;try{if(tpl==='foto')photo=await loadImg('/assets/royal-christmas/familia.webp');if(tpl==='royal')crest=await loadImg('/assets/royal-christmas/royal-crest.png')}catch{}
  if(seq!==drawSeq)return;
  ctx.save();ctx.clearRect(0,0,W,H);
  let ink='#3b1f27',accent='#e0435a',sub='#6b4d55',panel=null;
  if(tpl==='neve'){const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,'#bcd8f2');g.addColorStop(.75,'#fff7ef');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);const rng=rand(5);for(let i=0;i<90;i++){ctx.fillStyle='rgba(255,255,255,.9)';ctx.beginPath();ctx.arc(rng()*W,rng()*H*.8,1.5+rng()*3.5,0,7);ctx.fill()}ctx.fillStyle='#fff';ctx.beginPath();ctx.moveTo(0,H);ctx.lineTo(0,H-90);ctx.bezierCurveTo(W*.25,H-150,W*.45,H-60,W*.7,H-110);ctx.bezierCurveTo(W*.85,H-140,W*.95,H-100,W,H-120);ctx.lineTo(W,H);ctx.fill();for(const [tx,th] of [[W-120,170],[W-205,120],[W-290,95]]){ctx.fillStyle='#2f7a59';ctx.beginPath();ctx.moveTo(tx,H-80-th);ctx.lineTo(tx-th*.38,H-70);ctx.lineTo(tx+th*.38,H-70);ctx.fill();star(ctx,tx,H-84-th,9,'#f2b544')}panel='rgba(255,255,255,.82)'}
  if(tpl==='pixel'){ctx.fillStyle='#e0435a';ctx.fillRect(0,0,W,H);ctx.fillStyle='rgba(255,255,255,.06)';for(let x=0;x<W;x+=18)ctx.fillRect(x,0,1,H);for(let y=0;y<H;y+=18)ctx.fillRect(0,y,W,1);const land=landRows(120,40,9);drawGrid(ctx,land,0,H-40*9,9);drawGrid(ctx,FLOQ,W-200,H-40*9+20-16*8,8);ink='#fff';accent='#fff3b8';sub='#ffe3e8';panel='rgba(59,31,39,.35)'}
  if(tpl==='royal'){const g=ctx.createRadialGradient(W/2,H*.35,40,W/2,H/2,W*.7);g.addColorStop(0,'#a8263d');g.addColorStop(1,'#3d0b17');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);ctx.strokeStyle='#f2c46d';ctx.lineWidth=6;ctx.strokeRect(24,24,W-48,H-48);ctx.lineWidth=2;ctx.strokeRect(38,38,W-76,H-76);const rng=rand(11);for(let i=0;i<40;i++)star(ctx,rng()*W,rng()*H,2+rng()*5,'rgba(242,196,109,.55)');if(crest){ctx.globalAlpha=.95;ctx.drawImage(crest,W-300,H/2-150,260,260);ctx.globalAlpha=1}ink='#fff3dc';accent='#f2c46d';sub='#f3d8c0'}
  if(tpl==='foto'){if(photo){const s=Math.max(W/photo.width,H/photo.height);ctx.drawImage(photo,(W-photo.width*s)/2,(H-photo.height*s)/2,photo.width*s,photo.height*s)}else{ctx.fillStyle='#3b1f27';ctx.fillRect(0,0,W,H)}const g=ctx.createLinearGradient(0,0,W*.75,0);g.addColorStop(0,'rgba(30,12,20,.88)');g.addColorStop(1,'rgba(30,12,20,0)');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);ink='#fff';accent='#ffd86b';sub='#f4e6ea'}
  const L=70,maxW=tpl==='royal'||tpl==='pixel'?W*.6:W*.62;
  if(panel){ctx.fillStyle=panel;roundRect(ctx,L-30,50,maxW+60,H-150,28);ctx.fill()}
  ctx.textBaseline='alphabetic';ctx.fillStyle=accent;ctx.font='700 40px Caveat';ctx.fillText(to?`Para ${to},`:'Para você,',L,118);
  ctx.fillStyle=ink;ctx.font='700 84px Fredoka';ctx.fillText('Feliz Natal!',L,200);
  ctx.fillStyle=sub;ctx.font='600 27px Nunito';let y=258;for(const line of wrap(ctx,msg||'Feliz Natal!',maxW).slice(0,6)){ctx.fillText(line,L,y);y+=38}
  ctx.fillStyle=accent;ctx.font='700 40px Caveat';ctx.fillText(from?`Com carinho, ${from} ♥`:'Com carinho ♥',L,Math.min(y+30,H-110));
  ctx.font='500 20px "Pixelify Sans"';ctx.fillStyle=tpl==='neve'?'#3b1f27':ink;ctx.globalAlpha=.85;ctx.fillText('FAMÍLIA ROYAL · NATAL 2026',L,H-46);ctx.globalAlpha=1;
  const sx=tpl==='royal'?W-170:W-120,sy=tpl==='royal'?120:110;
  if(sticker==='estrela')star(ctx,sx,sy,54,'#f2b544');
  if(sticker==='presente')gift(ctx,sx,sy+10,90);
  if(sticker==='coracao')heart(ctx,sx,sy,110,'#e0435a');
  if(sticker==='floquinho'&&tpl!=='pixel')drawGrid(ctx,FLOQ,sx-56,sy-56,7);
  ctx.restore();
}
function roundRect(ctx,x,y,w,h,r){ctx.beginPath();ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath()}
function download(canvas,name){canvas.toBlob(b=>{if(!b){toast('Não foi possível gerar a imagem');return}const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),4000);toast('Imagem baixada!','Agora é só postar no Discord. ♥')},'image/png')}

/* ================================================================ Árvore */
const ORN={
  vermelha:{n:'Bola',svg:(x,y)=>`<circle cx="${x}" cy="${y}" r="11" fill="#e0435a" stroke="#9d2236" stroke-width="2"/><rect x="${x-3}" y="${y-15}" width="6" height="5" rx="1" fill="#f2b544"/><circle cx="${x-4}" cy="${y-4}" r="3" fill="#fff" opacity=".6"/>`},
  dourada:{n:'Dourada',svg:(x,y)=>`<circle cx="${x}" cy="${y}" r="11" fill="#f2b544" stroke="#b07a1c" stroke-width="2"/><rect x="${x-3}" y="${y-15}" width="6" height="5" rx="1" fill="#b07a1c"/><path d="M${x-10} ${y}h20" stroke="#fff3c4" stroke-width="3"/>`},
  azul:{n:'Azul',svg:(x,y)=>`<circle cx="${x}" cy="${y}" r="11" fill="#3c7ed6" stroke="#22508f" stroke-width="2"/><rect x="${x-3}" y="${y-15}" width="6" height="5" rx="1" fill="#f2b544"/><circle cx="${x+3}" cy="${y-3}" r="2" fill="#fff"/><circle cx="${x-4}" cy="${y+3}" r="1.6" fill="#fff"/>`},
  estrela:{n:'Estrela',svg:(x,y)=>{let p='';for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5,r=i%2?5.5:13;p+=`${(x+Math.cos(a)*r).toFixed(1)},${(y+Math.sin(a)*r).toFixed(1)} `}return `<polygon points="${p}" fill="#ffd86b" stroke="#b07a1c" stroke-width="2" stroke-linejoin="round"/>`}},
  laco:{n:'Laço',svg:(x,y)=>`<path d="M${x} ${y}c-6-8-16-8-14 0 1 5 9 3 14 0zm0 0c6-8 16-8 14 0-1 5-9 3-14 0z" fill="#e0435a" stroke="#9d2236" stroke-width="2"/><path d="M${x-2} ${y+1}l-5 11M${x+2} ${y+1}l5 11" stroke="#e0435a" stroke-width="4"/><circle cx="${x}" cy="${y}" r="3.5" fill="#b8283f"/>`},
  sino:{n:'Sino',svg:(x,y)=>`<path d="M${x-11} ${y+8}c2-4 2-14 11-16 9 2 9 12 11 16z" fill="#f2b544" stroke="#b07a1c" stroke-width="2" stroke-linejoin="round"/><circle cx="${x}" cy="${y+10}" r="3" fill="#b07a1c"/><circle cx="${x}" cy="${y-9}" r="2.5" fill="#e0435a"/>`},
  bengala:{n:'Bengala',svg:(x,y)=>`<path d="M${x+2} ${y+14}V${y-4}a6 6 0 0 0-12 0" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"/><path d="M${x+2} ${y+14}V${y-4}a6 6 0 0 0-12 0" fill="none" stroke="#e0435a" stroke-width="6" stroke-dasharray="4 4" stroke-linecap="butt"/>`},
  coroa:{n:'Coroa',svg:(x,y)=>`<path d="M${x-12} ${y+8}l-2-14 7 6 7-10 7 10 7-6-2 14z" fill="#f2b544" stroke="#b07a1c" stroke-width="2" stroke-linejoin="round"/><circle cx="${x}" cy="${y+2}" r="2.5" fill="#e0435a"/>`}
};
let tree=(store.get('tree-2026',[])||[]).filter(o=>o&&ORN[o.t]&&Number.isFinite(o.x)&&Number.isFinite(o.y)).slice(0,60),ornChoice='vermelha';
function renderTreeOrnaments(dropLast=false){const g=$('#tree-ornaments');if(!g)return;g.innerHTML=tree.map((o,i)=>`<g class="orn${dropLast&&i===tree.length-1?' drop':''}" data-orn="${i}">${ORN[o.t].svg(o.x,o.y)}</g>`).join('');$('#tree-status').textContent=tree.length?`${tree.length} enfeite${tree.length>1?'s':''} na sua árvore.`:'Nenhum enfeite ainda. Toque na árvore!'}
function renderLights(){const g=$('#tree-lights');if(!g)return;const curves=[[[150,120],[200,165],[252,124]],[[112,200],[200,262],[292,204]],[[80,292],[200,360],[322,296]]],cols=['#ffd86b','#ff6b81','#7fd1ff','#9bffb0'];let out='',k=0;curves.forEach(([a,c,b])=>{out+=`<path d="M${a[0]} ${a[1]}Q${c[0]} ${c[1]} ${b[0]} ${b[1]}" fill="none" stroke="#1d5a42" stroke-width="2" opacity=".7"/>`;for(let t=0.08;t<=0.93;t+=0.12){const x=(1-t)**2*a[0]+2*(1-t)*t*c[0]+t*t*b[0],y=(1-t)**2*a[1]+2*(1-t)*t*c[1]+t*t*b[1];out+=`<circle class="bulb" cx="${x.toFixed(1)}" cy="${(y+3).toFixed(1)}" r="4.5" fill="${cols[k%4]}" style="animation-delay:${(k%5)*.3}s"/>`;k++}});g.innerHTML=out}
function treePoint(e){const svg=$('#tree-svg'),pt=svg.createSVGPoint();pt.x=e.clientX;pt.y=e.clientY;return pt.matrixTransform(svg.getScreenCTM().inverse())}
function inTree(x,y){const body=$('#tree-body');try{const p=$('#tree-svg').createSVGPoint();p.x=x;p.y=y;return body.isPointInFill(p)}catch{return y>50&&y<372}}
function saveTree(){store.set('tree-2026',tree)}
function treeDownload(){
  const svg=$('#tree-svg').cloneNode(true);svg.setAttribute('xmlns','http://www.w3.org/2000/svg');svg.setAttribute('width','800');svg.setAttribute('height','920');
  if(!$('#tree-lights-on').checked)svg.querySelectorAll('.bulb').forEach(b=>b.setAttribute('opacity','.3'));
  const url='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(new XMLSerializer().serializeToString(svg)),img=new Image();
  img.onload=async()=>{const c=document.createElement('canvas');c.width=900;c.height=1100;const x=c.getContext('2d');const g=x.createLinearGradient(0,0,0,1100);g.addColorStop(0,'#e1edfb');g.addColorStop(1,'#fff7ef');x.fillStyle=g;x.fillRect(0,0,900,1100);x.drawImage(img,50,40,800,920);try{await document.fonts.load('700 56px Fredoka')}catch{}x.fillStyle='#3b1f27';x.font='700 56px Fredoka';x.textAlign='center';x.fillText('Minha árvore de Natal',450,1020);x.font='500 22px "Pixelify Sans"';x.fillStyle='#e0435a';x.fillText('FAMÍLIA ROYAL · NATAL 2026',450,1062);download(c,'minha-arvore-royal.png')};
  img.onerror=()=>toast('Não foi possível gerar a foto');img.src=url;
}

/* ================================================================= Jogos */
const sled={running:false,score:0,lives:3,items:[],x:360,target:null,keys:{},last:0,spawn:0,raf:0,flakes:[],best:Number(store.get('sled-best',0))||0};
function sledReset(){Object.assign(sled,{score:0,lives:3,items:[],x:360,target:null,spawn:0});sledHud()}
function sledHud(){$('#sled-score').textContent=sled.score;$('#sled-lives').textContent='♥'.repeat(Math.max(0,sled.lives))||'—';$('#sled-best').textContent=sled.best}
function sledStart(){sledReset();sled.running=true;$('#sled-overlay').hidden=true;sled.last=performance.now();cancelAnimationFrame(sled.raf);sled.raf=requestAnimationFrame(sledLoop);$('#sled-canvas').focus?.()}
function sledEnd(){sled.running=false;cancelAnimationFrame(sled.raf);const rec=sled.score>sled.best;if(rec){sled.best=sled.score;store.set('sled-best',sled.best)}sledHud();const o=$('#sled-overlay');o.hidden=false;o.querySelector('h3').textContent=rec?`Novo recorde: ${sled.score}!`:`Você fez ${sled.score} ponto${sled.score===1?'':'s'}`;o.querySelector('p:not(.pixel-kicker)').textContent=rec?'O Floquinho está orgulhoso. Mostre no Discord!':'Quase! Tente de novo, o trenó está quentinho.';$('#sled-start').lastChild.textContent=' Jogar de novo'}
function sledPause(){if(!sled.running)return;sled.running=false;cancelAnimationFrame(sled.raf);const o=$('#sled-overlay');o.hidden=false;o.querySelector('h3').textContent='Jogo pausado';o.querySelector('p:not(.pixel-kicker)').textContent=`Você estava com ${sled.score} pontos. Comece uma nova partida quando quiser.`}
function sledLoop(t){
  if(!sled.running)return;const dt=Math.min(.05,(t-sled.last)/1000);sled.last=t;const cv=$('#sled-canvas'),ctx=cv.getContext('2d'),W=cv.width,H=cv.height;
  const speed=330;if(sled.keys.ArrowLeft||sled.keys.a)sled.x-=speed*dt;if(sled.keys.ArrowRight||sled.keys.d)sled.x+=speed*dt;if(sled.target!=null)sled.x+=(sled.target-sled.x)*Math.min(1,dt*12);sled.x=Math.max(50,Math.min(W-50,sled.x));
  const level=1+sled.score/18;sled.spawn-=dt;if(sled.spawn<=0){sled.spawn=Math.max(.32,1.05-sled.score*.012);const r=Math.random(),type=r<.16?'coal':r<.24?'crown':'gift';sled.items.push({type,x:30+Math.random()*(W-60),y:-20,v:(110+Math.random()*60)*level,wob:Math.random()*6})}
  const py=H-62;
  for(const it of sled.items){it.y+=it.v*dt;it.x+=Math.sin(t/300+it.wob)*20*dt;if(!it.dead&&it.y>py-18&&it.y<py+16&&Math.abs(it.x-sled.x)<46){it.dead=true;if(it.type==='coal'){sled.lives--;if(navigator.vibrate)navigator.vibrate(60)}else sled.score+=it.type==='crown'?5:1;sledHud()}}
  sled.items=sled.items.filter(it=>!it.dead&&it.y<H+30);
  // desenho
  const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,'#1b2a4a');g.addColorStop(1,'#3a2f63');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
  if(!sled.flakes.length)for(let i=0;i<60;i++)sled.flakes.push({x:Math.random()*W,y:Math.random()*H,s:1+Math.random()*2.5,v:20+Math.random()*40});
  ctx.fillStyle='rgba(255,255,255,.8)';for(const f of sled.flakes){f.y+=f.v*dt;if(f.y>H)f.y=-4;ctx.fillRect(f.x|0,f.y|0,f.s|0||1,f.s|0||1)}
  ctx.fillStyle='#f5f3ff';ctx.fillRect(0,H-30,W,30);ctx.fillStyle='#dcd8f3';for(let x=0;x<W;x+=24)ctx.fillRect(x,H-30,12,4);
  for(const it of sled.items){const x=it.x|0,y=it.y|0;if(it.type==='gift'){ctx.fillStyle='#e0435a';ctx.fillRect(x-14,y-12,28,24);ctx.fillStyle='#f2b544';ctx.fillRect(x-3,y-12,6,24);ctx.fillRect(x-14,y-3,28,6);ctx.fillRect(x-8,y-18,6,6);ctx.fillRect(x+2,y-18,6,6)}else if(it.type==='crown'){ctx.fillStyle='#f2b544';ctx.fillRect(x-16,y-2,32,14);ctx.fillRect(x-16,y-12,6,10);ctx.fillRect(x-3,y-16,6,14);ctx.fillRect(x+10,y-12,6,10);ctx.fillStyle='#e0435a';ctx.fillRect(x-2,y+2,4,4)}else{ctx.fillStyle='#2a2430';ctx.fillRect(x-13,y-11,26,22);ctx.fillStyle='#4a4352';ctx.fillRect(x-7,y-7,6,6);ctx.fillRect(x+3,y+1,5,5)}}
  const sx=sled.x|0;ctx.fillStyle='#b8283f';ctx.fillRect(sx-46,py,92,20);ctx.fillStyle='#e0435a';ctx.fillRect(sx-46,py,92,10);ctx.fillStyle='#f2b544';ctx.fillRect(sx-54,py+24,108,5);ctx.fillRect(sx+50,py+14,6,14);ctx.fillRect(sx-56,py+14,6,14);
  drawGrid(ctx,FLOQ,sx-24,py-44,3);
  ctx.fillStyle='#fff';ctx.font='500 18px "Pixelify Sans"';ctx.fillText(`PONTOS ${sled.score}`,16,28);ctx.textAlign='right';ctx.fillText('♥'.repeat(Math.max(0,sled.lives)),W-16,28);ctx.textAlign='left';
  if(sled.lives<=0)return sledEnd();
  sled.raf=requestAnimationFrame(sledLoop);
}
function sledIdle(){const cv=$('#sled-canvas');if(!cv)return;const ctx=cv.getContext('2d'),W=cv.width,H=cv.height;const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,'#1b2a4a');g.addColorStop(1,'#3a2f63');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);ctx.fillStyle='#f5f3ff';ctx.fillRect(0,H-30,W,30)}
// Quiz
let quiz=null;
function buildQuiz(){
  const rich=CAST.filter(c=>!/^Integrante da Família\.?$/i.test(c.desc)),names=CAST.map(c=>c.nome),rng=Math.random;
  const qs=shuffle(rich).slice(0,7).map(c=>({q:`Quem é: “${c.desc}”`,a:c.nome,opts:shuffle([c.nome,...shuffle(names.filter(n=>n!==c.nome)).slice(0,3)])}));
  qs.push({q:'Em que dia nasceu a Família Royal?',a:'28 de janeiro de 2026',opts:shuffle(['28 de janeiro de 2026','25 de dezembro de 2025','1º de março de 2026','12 de junho de 2026'])});
  qs.push({q:'Quantas aberturas gratuitas de Lucky Block existem por ciclo?',a:'10',opts:shuffle(['10','3','5','24'])});
  qs.push({q:'Qual é o lema que aparece no rodapé do portal?',a:'Honra · União · Lealdade',opts:shuffle(['Honra · União · Lealdade','Paz · Amor · Natal','Força · Coragem · Glória','Família · Festa · Futuro'])});
  return {qs:shuffle(qs,rng),i:0,score:0,locked:false};
}
function renderQuiz(){
  const box=$('#quiz');if(!quiz)quiz=buildQuiz();const best=Number(store.get('quiz-best',0))||0;
  if(quiz.i>=quiz.qs.length){const n=quiz.qs.length,s=quiz.score;if(s>best)store.set('quiz-best',s);box.innerHTML=`<div class="quiz-end"><p class="kicker">Resultado</p><div class="big">${s}/${n}</div><h3>${s===n?'Gabaritou! Você é da Família mesmo.':s>=n*.7?'Mandou muito bem!':s>=n*.4?'Nada mal! Dá pra melhorar.':'Hora de conhecer melhor a Família!'}</h3><p class="fine">Seu recorde: ${Math.max(s,best)}/${n}</p><div class="maker-buttons" style="justify-content:center"><button class="btn btn-red" type="button" data-quiz-restart>Jogar de novo</button><a class="btn btn-line" href="#personagens">Ver personagens</a></div></div>`;return}
  const q=quiz.qs[quiz.i];box.innerHTML=`<div class="quiz-top"><span>Pergunta ${quiz.i+1}/${quiz.qs.length}</span><span>Acertos: ${quiz.score}</span></div><div class="quiz-bar"><span style="width:${quiz.i/quiz.qs.length*100}%"></span></div><h3>${esc(q.q)}</h3><div class="quiz-opts">${q.opts.map(o=>`<button type="button" data-quiz="${esc(o)}">${esc(o)}</button>`).join('')}</div>`;quiz.locked=false;
}
function answerQuiz(btn){if(quiz.locked)return;quiz.locked=true;const q=quiz.qs[quiz.i],ok=btn.dataset.quiz===q.a;if(ok)quiz.score++;$$('#quiz [data-quiz]').forEach(b=>{b.disabled=true;if(b.dataset.quiz===q.a)b.classList.add('right');else if(b===btn)b.classList.add('wrong')});setTimeout(()=>{quiz.i++;renderQuiz()},ok?700:1300)}
// Memória
const MEM=[['i-tree','#2f7a59'],['i-gift','#e0435a'],['i-star','#d69a1e'],['i-bell','#b07a1c'],['i-snow','#3c7ed6'],['i-heart','#d6577e'],['i-crown','#c18a1a'],['i-music','#8a5cd6']];
let mem={cards:[],open:[],moves:0,done:0,lock:false};
function memStart(){mem={cards:shuffle([...MEM.keys(),...MEM.keys()]),open:[],moves:0,done:0,lock:false};$('#mem-grid').innerHTML=mem.cards.map((k,i)=>`<button type="button" class="mem-card" data-mem="${i}" aria-label="Carta ${i+1}"><span class="mem-back">❄</span><span class="mem-front"><svg style="color:${MEM[k][1]}"><use href="#${MEM[k][0]}"></use></svg></span></button>`).join('');$('#mem-moves').textContent=0;const b=store.get('mem-best',null);$('#mem-best').textContent=b?b+' jogadas':'—'}
function memFlip(btn){const i=+btn.dataset.mem;if(mem.lock||btn.classList.contains('up'))return;btn.classList.add('up');mem.open.push(i);if(mem.open.length<2)return;mem.moves++;$('#mem-moves').textContent=mem.moves;const [a,b]=mem.open,ea=$(`[data-mem="${a}"]`),eb=$(`[data-mem="${b}"]`);if(mem.cards[a]===mem.cards[b]){ea.classList.add('done');eb.classList.add('done');mem.open=[];mem.done++;if(mem.done===MEM.length){const best=store.get('mem-best',null);if(!best||mem.moves<best)store.set('mem-best',mem.moves);$('#mem-best').textContent=Math.min(mem.moves,best||Infinity)+' jogadas';toast('Memória completa! 🎉',`Você terminou em ${mem.moves} jogadas.`);sparkle(eb)}}else{mem.lock=true;setTimeout(()=>{ea.classList.remove('up');eb.classList.remove('up');mem.open=[];mem.lock=false},800)}}
function selectGame(name){$$('.seg [data-game]').forEach(b=>b.setAttribute('aria-selected',String(b.dataset.game===name)));$$('.game-panel').forEach(p=>p.hidden=p.dataset.panel!==name);if(name!=='treno')sledPause();if(name==='quiz')renderQuiz();if(name==='memoria'&&!mem.cards.length)memStart()}

/* ================================================================ Rádio */
const NOTE={C3:130.81,D3:146.83,E3:164.81,F3:174.61,G3:196,A3:220,B3:246.94,C4:261.63,D4:293.66,E4:329.63,F4:349.23,'F#4':369.99,G4:392,A4:440,B4:493.88,C5:523.25,D5:587.33,E5:659.25,F5:698.46,G5:783.99};
const SONGS=[
 {n:'Jingle Bells',bpm:150,m:'E4 1,E4 1,E4 2,E4 1,E4 1,E4 2,E4 1,G4 1,C4 1.5,D4 .5,E4 4,F4 1,F4 1,F4 1.5,F4 .5,F4 1,E4 1,E4 1,E4 .5,E4 .5,E4 1,D4 1,D4 1,E4 1,D4 2,G4 2,E4 1,E4 1,E4 2,E4 1,E4 1,E4 2,E4 1,G4 1,C4 1.5,D4 .5,E4 4,F4 1,F4 1,F4 1.5,F4 .5,F4 1,E4 1,E4 1,E4 .5,E4 .5,G4 1,G4 1,F4 1,D4 1,C4 4'},
 {n:'Noite Feliz',bpm:96,m:'G4 1.5,A4 .5,G4 1,E4 3,G4 1.5,A4 .5,G4 1,E4 3,D5 2,D5 1,B4 3,C5 2,C5 1,G4 3,A4 2,A4 1,C5 1.5,B4 .5,A4 1,G4 1.5,A4 .5,G4 1,E4 3,A4 2,A4 1,C5 1.5,B4 .5,A4 1,G4 1.5,A4 .5,G4 1,E4 3,D5 2,D5 1,F5 1.5,D5 .5,B4 1,C5 3,E5 3,C5 1.5,G4 .5,E4 1,G4 1.5,F4 .5,D4 1,C4 6'},
 {n:'We Wish You a Merry Christmas',bpm:160,m:'G4 1,C5 1,C5 .5,D5 .5,C5 .5,B4 .5,A4 1,A4 1,A4 1,D5 1,D5 .5,E5 .5,D5 .5,C5 .5,B4 1,G4 1,G4 1,E5 1,E5 .5,F5 .5,E5 .5,D5 .5,C5 1,A4 1,G4 .5,G4 .5,A4 1,D5 1,B4 1,C5 3'},
 {n:'Deck the Halls',bpm:140,m:'G4 1.5,F4 .5,E4 1,D4 1,C4 1,D4 1,E4 1,C4 1,D4 .5,E4 .5,F4 .5,D4 .5,E4 1.5,D4 .5,C4 1,B3 1,C4 2,G4 1.5,F4 .5,E4 1,D4 1,C4 1,D4 1,E4 1,C4 1,D4 .5,E4 .5,F4 .5,D4 .5,E4 1.5,D4 .5,C4 1,B3 1,C4 2,D4 1.5,E4 .5,F4 1,D4 1,E4 1.5,F4 .5,G4 1,D4 1,E4 .5,F#4 .5,G4 1,A4 .5,B4 .5,C5 1,B4 1,A4 1,G4 2,G4 1.5,F4 .5,E4 1,D4 1,C4 1,D4 1,E4 1,C4 1,A4 .5,A4 .5,A4 .5,A4 .5,G4 1.5,F4 .5,E4 1,D4 1,C4 2'}
];
const radio={ctx:null,master:null,on:false,idx:Math.floor(Math.random()*SONGS.length),timer:0};
function bell(t,f,dur,vol){const c=radio.ctx,o=c.createOscillator(),o2=c.createOscillator(),g=c.createGain();o.type='sine';o2.type='triangle';o.frequency.value=f;o2.frequency.value=f*2;const g2=c.createGain();g2.gain.value=.25;o.connect(g);o2.connect(g2).connect(g);g.connect(radio.master);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(vol,t+.012);g.gain.exponentialRampToValueAtTime(.0008,t+Math.max(.35,dur*1.6));o.start(t);o2.start(t);o.stop(t+Math.max(.4,dur*1.7));o2.stop(t+Math.max(.4,dur*1.7))}
function playSong(){
  if(!radio.on)return;const s=SONGS[radio.idx%SONGS.length],beat=60/s.bpm,c=radio.ctx;let t=c.currentTime+.15;
  $('#radio-song').textContent=`♫ ${s.n}`;
  s.m.split(',').forEach((tok,i)=>{const [n,b]=tok.trim().split(' '),d=Number(b)*beat,f=NOTE[n];if(f){bell(t,f,d,.16);if(i%4===0)bell(t,f/2,d,.06)}t+=d});
  clearTimeout(radio.timer);radio.timer=setTimeout(()=>{radio.idx=(radio.idx+1)%SONGS.length;playSong()},(t-c.currentTime+1.4)*1000);
}
function radioStart(){try{radio.ctx??=new (window.AudioContext||window.webkitAudioContext)();radio.ctx.resume?.();radio.master=radio.ctx.createGain();radio.master.gain.value=.9;radio.master.connect(radio.ctx.destination);radio.on=true;playSong();radioUi()}catch{toast('Rádio indisponível','Seu navegador não liberou o áudio.')}}
function radioStop(){radio.on=false;clearTimeout(radio.timer);if(radio.master){const m=radio.master,c=radio.ctx;m.gain.setTargetAtTime(0,c.currentTime,.08);setTimeout(()=>m.disconnect(),400)}radioUi()}
function radioNext(){if(!radio.on)return;radioStop();radio.idx=(radio.idx+1)%SONGS.length;setTimeout(radioStart,120)}
function radioToggle(){radio.on?radioStop():radioStart()}
function radioUi(){$('#radio-chip').hidden=!radio.on;const b=$('#radio-toggle');b.setAttribute('aria-pressed',String(radio.on));b.setAttribute('aria-label',radio.on?'Desligar a Rádio Royal':'Ligar a Rádio Royal');const h=$('#radio-house-label');if(h)h.textContent=radio.on?'Tocando… toque para parar':'Ligar rádio ♫';$$('.h-radio').forEach(x=>x.classList.toggle('playing',radio.on))}

/* ================================================================ Busca */
const PAGES=[
 ['Início','Página inicial e contagem para o Natal','#inicio','i-home','home inicio casa'],
 ['Integrantes','Membros oficiais sincronizados com o Discord','#membros','i-users','membros familia pessoas turma'],
 ['Personagens','Os 19 personagens da nossa história','#personagens','i-book','personagens lista bruna sants'],
 ['Equipe','Quem cuida da comunidade','#equipe','i-crown','staff equipe adm moderação círculo benefícios'],
 ['Nossa história','Desde 28 de janeiro de 2026','#historia','i-book','historia origem eb alpha'],
 ['Vila de Natal','Todas as atrações da temporada','#natal','i-tree','natal vila'],
 ['Calendário do Advento','Uma janelinha por dia de dezembro','#advento','i-cal','advento calendario janela dia surpresa'],
 ['Amigo secreto','Sorteio com link secreto para cada pessoa','#amigo-secreto','i-gift','amigo secreto oculto sorteio presente'],
 ['Cartões de Natal','Crie e baixe um cartão em PNG','#cartoes','i-mail','cartao cartões mensagem card'],
 ['Minha árvore','Decore e baixe a foto da sua árvore','#arvore','i-star','arvore enfeite decorar pinheiro'],
 ['Trenó Royal','Jogo de pegar presentes','#jogos','i-game','jogo treno game pegar presentes'],
 ['Quiz da Família','Quanto você conhece a Royal?','#jogos=quiz','i-game','quiz perguntas teste'],
 ['Memória natalina','Jogo da memória','#jogos=memoria','i-game','memoria pares cartas'],
 ['Rádio Royal','Músicas de Natal em caixinha de música','radio','i-music','radio musica som jingle bells noite feliz'],
 ['Eventos','Agenda e confirmação de presença','#eventos','i-cal','eventos agenda encontro rsvp'],
 ['Diário da Família','Avisos, novidades e aniversários','#mural','i-book','diario mural avisos noticias aniversario'],
 ['Talentos','Criações da comunidade','#talentos','i-spark','talentos arte video criadores'],
 ['Lucky ao vivo','Quem ganhou o quê nas Lucky Blocks','#ao-vivo','i-live','lucky block premio ao vivo ganhou'],
 ['Galeria e Royal TV','Artes oficiais e vídeos','#galeria','i-photo','galeria fotos artes tv videos'],
 ['Meu perfil','Editar sua identidade Royal','#meu-perfil','i-user','perfil conta login editar identidade'],
 ['Modo Noite Feliz','Alternar tema claro e escuro','theme','i-moon','tema escuro noite claro dia']
];
let searchSel=0,searchItems=[];
function searchIndex(q){
  q=norm(q);const out=[];
  for(const [t,d,h,i,k] of PAGES){const hay=norm(t+' '+d+' '+k);if(!q||q.split(/\s+/).every(w=>hay.includes(w)))out.push({t,d,h,i})}
  if(q){CAST.forEach(c=>{if(norm(c.nome).includes(q)||norm(c.desc).includes(q))out.push({t:c.nome,d:`Personagem · ${c.desc}`,h:'cast:'+c.nome,i:'i-heart'})});
    (R.community?.membros||[]).forEach(m=>{if(norm(m.nome+' '+m.usuario).includes(q))out.push({t:m.nome,d:'@'+m.usuario+' · abrir perfil',h:'member:'+m.id,img:R.avatar(m.avatar)})})}
  return out.slice(0,12);
}
function renderSearch(){const q=$('#search-input').value;searchItems=searchIndex(q);searchSel=Math.min(searchSel,Math.max(0,searchItems.length-1));$('#search-results').innerHTML=searchItems.map((r,i)=>`<li role="option" aria-selected="${i===searchSel}"><button type="button" data-search-go="${i}"><span class="r-icon">${r.img?`<img src="${esc(r.img)}" alt="">`:`<svg><use href="#${r.i}"></use></svg>`}</span><span><b>${esc(r.t)}</b><small>${esc(r.d)}</small></span></button></li>`).join('')||'<li class="fine" style="padding:12px">O Floquinho não achou nada… tente “amigo secreto” ou “cartão”.</li>'}
function openSearch(){R.showModal('search-modal');$('#search-input').value='';searchSel=0;renderSearch();setTimeout(()=>$('#search-input').focus(),20);if(!R.community)R.loadCommunity()}
function goSearch(i){const r=searchItems[i];if(!r)return;R.closeModal();
  if(r.h==='radio')return radioToggle();if(r.h==='theme')return $('#theme-toggle').click();
  if(r.h.startsWith('member:'))return R.openMember(r.h.slice(7));
  if(r.h.startsWith('cast:')){location.hash='#personagens';setTimeout(()=>{const card=$$('#cast-grid .cast-card').find(c=>c.querySelector('b').textContent===r.h.slice(5));if(card){card.classList.add('open');card.scrollIntoView({block:'center',behavior:'smooth'});card.focus()}},80);return}
  if(location.hash===r.h)window.dispatchEvent(new HashChangeEvent('hashchange'));else location.hash=r.h}

/* ============================================================ Ligações */
function onRoute(g){
  renderPixels();if(g!=='jogos')sledPause();
  if(g==='advento')renderAdvent();
  if(g==='amigo-secreto'||g==='amigo')ssRender();
  if(g==='revelar')renderReveal();
  if(g==='cartoes'){if(R.cardTo){$('#card-form').to.value=R.cardTo;R.cardTo=null}drawCard()}
  if(g==='jogos'){const sub=(location.hash.split('=')[1]||'').toLowerCase();selectGame(['quiz','memoria','treno'].includes(sub)?sub:($('.seg [aria-selected=true]')?.dataset.game||'treno'))}
}
function bind(){
  // personagens
  $$('#cast-grid .cast-card').forEach((c,i)=>{const n=c.querySelector('b').textContent.trim();c.dataset.initial=n[0];c.style.setProperty('--hue',String((i*47+350)%360));c.setAttribute('aria-expanded','false');c.addEventListener('click',()=>{const o=c.classList.toggle('open');c.setAttribute('aria-expanded',String(o))})});
  // advento
  $('#advent-grid').addEventListener('click',e=>{const d=e.target.closest('[data-door]');if(d)clickDoor(+d.dataset.door)});
  // amigo secreto
  $('#ss-add').addEventListener('submit',e=>{e.preventDefault();const i=$('#ss-name');if(ssAdd(i.value)){ssSave();ssRender()}else if(i.value.trim())toast('Esse nome já está na lista');i.value='';i.focus()});
  $('#ss-import-cast').addEventListener('click',()=>{let n=0;CAST.forEach(c=>{if(ssAdd(c.nome))n++});ssSave();ssRender();toast(n?`${n} personagens adicionados`:'Todos os personagens já estão na lista')});
  $('#ss-import-members').addEventListener('click',async()=>{const c=await R.loadCommunity();if(!c?.online||!(c.membros||[]).length){toast('Discord indisponível','Não foi possível buscar os integrantes agora.');return}let n=0;c.membros.forEach(m=>{if(ssAdd(m.nome))n++});ssSave();ssRender();toast(`${n} integrantes adicionados`)});
  $('#ss-clear').addEventListener('click',()=>{if(!ss.people.length)return;if(!confirm('Limpar a lista e o sorteio atual?'))return;ss.people=[];ss.result=null;ssSave();ssRender()});
  $('#ss-list').addEventListener('click',e=>{const b=e.target.closest('[data-ss-remove]');if(!b)return;ss.people.splice(+b.dataset.ssRemove,1);ssSave();ssRender()});
  $('#ss-draw').addEventListener('click',()=>{if(ss.result&&!confirm('Já existe um sorteio. Sortear de novo invalida os links enviados. Continuar?'))return;ssDraw()});
  const ssOpts=store.get('ss-opts',{});['group','value','date'].forEach(k=>{const el=$('#ss-'+k);if(ssOpts[k])el.value=ssOpts[k];el.addEventListener('change',()=>{ssOpts[k]=el.value;store.set('ss-opts',ssOpts)})});
  $('#ss-envelopes').addEventListener('click',async e=>{const c=e.target.closest('[data-ss-copy]'),p=e.target.closest('[data-ss-peek]');
    if(c){const i=+c.dataset.ssCopy,[g]=ss.result.pairs[i],text=`🎁 ${ss.result.group}\nOi, ${g}! Seu envelope do amigo secreto está aqui (abra sozinho!):\n${secretLink(i)}`;try{await navigator.clipboard.writeText(text);toast(`Link de ${g} copiado`,'Cole no privado dessa pessoa no Discord.')}catch{prompt('Copie o link:',secretLink(i))}}
    if(p){const i=+p.dataset.ssPeek,box=p.closest('.envelope').querySelector('.env-secret'),[g,r]=ss.result.pairs[i];if(p.dataset.confirm!=='1'){p.dataset.confirm='1';p.textContent=`Sou ${g}, mostrar`;setTimeout(()=>{p.dataset.confirm='';p.textContent='Ver aqui'},4000);return}box.hidden=false;box.textContent=`${g} tirou: ${r}`;p.dataset.confirm='';p.textContent='Ver aqui';setTimeout(()=>{box.hidden=true},6000)}});
  $('#reveal-open').addEventListener('click',()=>{$('#reveal-envelope').classList.add('open');sparkle($('#reveal-envelope'))});
  // cartões
  const cf=$('#card-form');cf.addEventListener('input',()=>drawCard());cf.addEventListener('change',()=>drawCard());cf.addEventListener('submit',e=>e.preventDefault());
  $('#card-suggest').addEventListener('click',()=>{msgIdx=(msgIdx+1)%MSGS.length;cf.msg.value=MSGS[msgIdx];drawCard()});
  $('#card-download').addEventListener('click',async()=>{await drawCard();download($('#card-canvas'),`cartao-natal-${norm(cf.to.value||'royal').replace(/[^a-z0-9]+/g,'-')||'royal'}.png`)});
  $('#card-copy').addEventListener('click',async()=>{const t=`🎄 ${cf.to.value?`Para ${cf.to.value}: `:''}${cf.msg.value}${cf.from.value?` — ${cf.from.value}`:''}`;try{await navigator.clipboard.writeText(t);toast('Mensagem copiada')}catch{prompt('Copie a mensagem:',t)}});
  // árvore
  $('#orn-pick').innerHTML=Object.entries(ORN).map(([k,o])=>`<button type="button" role="radio" aria-checked="${k===ornChoice}" data-pick="${k}"><svg viewBox="-16 -18 32 34">${o.svg(0,0)}</svg>${esc(o.n)}</button>`).join('');
  $('#orn-pick').addEventListener('click',e=>{const b=e.target.closest('[data-pick]');if(!b)return;ornChoice=b.dataset.pick;$$('#orn-pick [data-pick]').forEach(x=>x.setAttribute('aria-checked',String(x===b)))});
  $('#tree-svg').addEventListener('click',e=>{const o=e.target.closest('[data-orn]');if(o){tree.splice(+o.dataset.orn,1);saveTree();renderTreeOrnaments();return}const p=treePoint(e);if(!inTree(p.x,p.y))return;if(tree.length>=60){toast('Árvore cheia!','Tire algum enfeite para colocar outro.');return}tree.push({t:ornChoice,x:Math.round(p.x),y:Math.round(p.y)});saveTree();renderTreeOrnaments(true)});
  $('#tree-lights-on').addEventListener('change',e=>{$('#tree-svg').classList.toggle('lights-off',!e.target.checked);store.set('tree-lights',e.target.checked)});
  const lightsOn=store.get('tree-lights',true);$('#tree-lights-on').checked=lightsOn;$('#tree-svg').classList.toggle('lights-off',!lightsOn);
  $('#tree-reset').addEventListener('click',()=>{if(tree.length&&confirm('Tirar todos os enfeites?')){tree=[];saveTree();renderTreeOrnaments()}});
  $('#tree-random').addEventListener('click',()=>{const keys=Object.keys(ORN);let tries=0;const goal=Math.min(60,tree.length+14);while(tree.length<goal&&tries<600){tries++;const x=70+Math.random()*260,y=80+Math.random()*285;if(inTree(x,y)&&!tree.some(o=>Math.hypot(o.x-x,o.y-y)<26)){tree.push({t:keys[Math.floor(Math.random()*keys.length)],x:Math.round(x),y:Math.round(y)});}}saveTree();renderTreeOrnaments()});
  $('#tree-download').addEventListener('click',treeDownload);
  // jogos
  $$('.seg [data-game]').forEach(b=>b.addEventListener('click',()=>selectGame(b.dataset.game)));
  $('#sled-start').addEventListener('click',sledStart);
  addEventListener('keydown',e=>{if(!sled.running)return;const k=e.key.length===1?e.key.toLowerCase():e.key;if(['ArrowLeft','ArrowRight','a','d'].includes(k)){sled.keys[k]=true;sled.target=null;e.preventDefault()}});
  addEventListener('keyup',e=>{const k=e.key.length===1?e.key.toLowerCase():e.key;sled.keys[k]=false});
  const cv=$('#sled-canvas');const toX=e=>{const r=cv.getBoundingClientRect();return (e.clientX-r.left)/r.width*cv.width};
  cv.addEventListener('pointermove',e=>{if(sled.running)sled.target=toX(e)});cv.addEventListener('pointerdown',e=>{if(sled.running){sled.target=toX(e);cv.setPointerCapture?.(e.pointerId)}});
  $('#quiz').addEventListener('click',e=>{const b=e.target.closest('[data-quiz]');if(b)return answerQuiz(b);if(e.target.closest('[data-quiz-restart]')){quiz=buildQuiz();renderQuiz()}});
  $('#mem-grid').addEventListener('click',e=>{const b=e.target.closest('[data-mem]');if(b)memFlip(b)});$('#mem-restart').addEventListener('click',memStart);
  $('#sled-best').textContent=sled.best;
  // rádio
  $('#radio-toggle').addEventListener('click',radioToggle);$('#radio-stop').addEventListener('click',radioStop);$('#radio-next').addEventListener('click',radioNext);
  document.addEventListener('click',e=>{if(e.target.closest('[data-radio]'))radioToggle()});
  // busca
  $('#search-open').addEventListener('click',openSearch);$$('[data-open-search]').forEach(b=>b.addEventListener('click',openSearch));
  $('#search-input').addEventListener('input',()=>{searchSel=0;renderSearch()});
  $('#search-input').addEventListener('keydown',e=>{if(e.key==='ArrowDown'){searchSel=Math.min(searchItems.length-1,searchSel+1);renderSearch();e.preventDefault()}if(e.key==='ArrowUp'){searchSel=Math.max(0,searchSel-1);renderSearch();e.preventDefault()}if(e.key==='Enter'){goSearch(searchSel);e.preventDefault()}});
  $('#search-results').addEventListener('click',e=>{const b=e.target.closest('[data-search-go]');if(b)goSearch(+b.dataset.searchGo)});
  addEventListener('keydown',e=>{const typing=/INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName||'');if((e.key==='k'&&(e.ctrlKey||e.metaKey))||(e.key==='/'&&!typing)){e.preventDefault();openSearch()}});
  document.addEventListener('visibilitychange',()=>{if(document.hidden)sledPause()});
}
function init(){
  renderPixels();let rz;addEventListener('resize',()=>{clearTimeout(rz);rz=setTimeout(renderPixels,250)});tickCountdown();setInterval(tickCountdown,1000);renderLights();renderTreeOrnaments();sledIdle();sledHud();bind();
  R.onRoute(g=>onRoute(g));
  onRoute(R.group);
}
try{init()}catch(err){console.error('Royal Noel fun',err)}
})();
