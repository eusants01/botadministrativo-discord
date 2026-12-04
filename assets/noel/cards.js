/* Família Royal · Correio Natalino
   Gerador de cartões de Natal (canvas), 8 modelos renovados, 3 formatos, banco de mensagens ampliado.
   Tudo roda no navegador. Fontes autohospedadas (assets/noel/fonts) garantem acentos corretos no PNG.
   Regra de ouro: nunca desenhar no canvas glifos que as fontes não têm (♥ ✦ ✧ ...).
   Corações e estrelas são desenhados como formas. */
(()=>{'use strict';
const R=window.RoyalNoel,P=R&&R.px;
if(!R||!P){console.error('Correio Natalino: royal-noel.js / royal-noel-fun.js não carregaram');return}
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const {toast,store,esc}=R,{FLOQ,drawGrid,landRows,rand,shuffle,roundRect,norm}=P;
const TAU=Math.PI*2;

/* ------------------------------------------------------------ Dados */
const FORMATS={paisagem:{w:1200,h:675,label:'Paisagem',hint:'Discord e feed'},story:{w:1080,h:1920,label:'Story',hint:'Instagram e Status'},quadrado:{w:1080,h:1080,label:'Quadrado',hint:'Perfil e posts'}};
const TEMPLATES=[
  {id:'vila',name:'Vila Nevada',tag:'Aconchegante'},
  {id:'aurora',name:'Aurora Boreal',tag:'Noite mágica'},
  {id:'royal',name:'Dourado Royal',tag:'Elegante'},
  {id:'pergaminho',name:'Carta do Noel',tag:'Com lacre'},
  {id:'pixel',name:'Ateliê do Floquinho',tag:'Ilustrado'},
  {id:'bengala',name:'Bengalas e Laços',tag:'Divertido'},
  {id:'lareira',name:'Lareira',tag:'Quentinho'},
  {id:'polaroid',name:'Lembrança Royal',tag:'Com a Família'}
];
const STICKERS=[['nenhum','Nenhum'],['estrela','Estrela'],['presente','Presente'],['coracao','Coração'],['azevinho','Azevinho'],['boneco','Boneco de neve'],['sino','Sino'],['floquinho','Floquinho']];
const CATS={
  carinhosa:{n:'Carinhosa',m:[
    '{p}, que o seu Natal tenha mesa farta, abraço apertado e a Família por perto. Você deixa a nossa casa mais bonita.',
    'Que a luz das luzinhas de Natal chegue até o seu coração e fique por lá o ano inteiro. Feliz Natal!',
    'Neste Natal eu desejo paz para a sua casa, calma para o seu coração e muitos motivos para sorrir. Conte sempre comigo.',
    'Natal é tempo de lembrar de quem a gente ama. Passei por aqui só para dizer que você é uma dessas pessoas.',
    'Que a noite de Natal seja leve, o ano que vem seja generoso e a nossa amizade continue crescendo.',
    'Desejo que não falte aconchego, nem risada, nem alguém para dividir o último pedaço de torta. Feliz Natal!']},
  gratidao:{n:'Gratidão',m:[
    'Obrigado(a) por fazer parte da minha história este ano. Cada conversa, cada risada e cada apoio tornaram tudo melhor.',
    'Sou grato(a) por ter você na Royal. Que 2027 devolva em dobro todo o carinho que você espalha.',
    'Obrigado(a) por ficar nos dias bons e nos difíceis. Família é isso. Feliz Natal!',
    'Se este ano foi mais leve, grande parte foi por sua causa. Obrigado(a) por tudo, de coração.',
    'Que o seu Natal seja tão especial quanto você tem sido para a nossa Família. Gratidão sempre!']},
  divertida:{n:'Divertida',m:[
    'Que o Papai Noel passe pela sua chaminé, deixe tudo o que você merece e não olhe o seu histórico no Discord. Feliz Natal!',
    'Feliz Natal! Que o peru sobre, o pix caia e a meta de 2027 seja mais ambiciosa que a de 2026.',
    'Seu presente de Natal é eu te aturando o ano todo. De nada! Feliz Natal, {p}.',
    'Que a ceia seja farta, o sofá seja macio e ninguém peça para você ajudar a lavar a louça.',
    'Ho ho ho! Passando só para avisar que você está na lista dos bonzinhos. Eu li. Ou quase.',
    'Nada de carvão para você este ano! Eu pedi ao Noel e ele disse que vai pensar. Feliz Natal!']},
  royal:{n:'Estilo Royal',m:[
    '> Feliz Natal, {p}\n- Que a paz more na sua casa\n- Que a alegria fique na sua mesa\n- E que a Família Royal continue perto de você.',
    '> Um recado da Royal\n- Obrigado(a) por fazer parte da nossa história\n- Você deixa o servidor mais vivo\n- E a nossa família ainda mais forte.',
    '> Para você, com carinho\n`Honra`, `União` e `Lealdade`\nQue esses três presentes acompanhem o seu novo ano.',
    '> Natal Royal\n- Luz no caminho\n- Pessoas verdadeiras por perto\n- E mais momentos especiais em 2027.']},
  equipe:{n:'Para a equipe',m:[
    'Obrigado, equipe, por cuidarem da nossa casa o ano inteiro. O trabalho de vocês faz a Royal ser o que é.',
    'Vocês moderam, organizam, acolhem e ainda sorriem. Que o Natal devolva todo esse cuidado. Feliz Natal!',
    'Um agradecimento enorme a quem fica de plantão quando o servidor dorme. Vocês são o coração da Família.',
    'Equipe Royal, que o seu descanso de Natal seja merecido e sem notificações. Obrigado por tudo!']},
  anonovo:{n:'Ano Novo',m:[
    'Que 2027 chegue com saúde, projetos tirados do papel e a Família ainda mais unida. Feliz Natal e um ótimo ano novo!',
    'Que o próximo ano traga novos começos, boas notícias e muitos motivos para brindar. Conte comigo!',
    'Que a gente continue junto em 2027, com mais eventos, mais risadas e mais histórias. Feliz Natal!',
    'Para o ano que vem, desejo coragem para começar, calma para continuar e Família para comemorar.',
    'Que o próximo ano venha com portas abertas, metas cumpridas e a mesma união que faz a Royal ser especial.']},
  curta:{n:'Curtinha',m:[
    'Feliz Natal!',
    'Que a magia do Natal fique com você o ano todo.',
    'Paz, saúde e muitos abraços. Feliz Natal!',
    'Feliz Natal, {p}! Você é presente na minha vida.',
    'Luz, paz e Família. Feliz Natal!',
    'Tudo de melhor para você neste Natal!']}
};
const FONT_TESTS=['700 80px Fredoka','600 30px Nunito','700 44px Caveat','500 22px Fredoka','italic 600 80px "Playfair Display"','600 30px "Playfair Display"','400 90px "Great Vibes"'];
const SAMPLE='Feliz Natal! áéíóúâêôãõç ÁÉÍÓÚ Família Você Vovó';

/* ------------------------------------------------------------ Estado */
const saved=store.get('card-draft',null)||{};
const st={tpl:TEMPLATES.some(t=>t.id===saved.tpl)?saved.tpl:'vila',fmt:FORMATS[saved.fmt]?saved.fmt:'paisagem',to:saved.to||'',from:saved.from||'',cat:CATS[saved.cat]?saved.cat:'carinhosa',sticker:STICKERS.some(s=>s[0]===saved.sticker)?saved.sticker:'estrela',msg:saved.msg||CATS.carinhosa.m[0],seq:0,msgIdx:0};
const save=()=>store.set('card-draft',{tpl:st.tpl,fmt:st.fmt,to:st.to,from:st.from,cat:st.cat,sticker:st.sticker,msg:st.msg});

/* ------------------------------------------------------------ Assets */
const imgs={};
const loadImg=src=>imgs[src]||(imgs[src]=new Promise(ok=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>ok(null);i.src=src}));
let fontsReady=null;
const ensureFonts=()=>fontsReady||(fontsReady=Promise.all(FONT_TESTS.map(f=>document.fonts.load(f,SAMPLE).catch(()=>null))).then(()=>document.fonts.ready).catch(()=>null));

/* ------------------------------------------------------------ Desenho: utilitários */
function star5(c,x,y,r,fill,inner=.45,rot=-Math.PI/2){c.beginPath();for(let i=0;i<10;i++){const a=rot+i*Math.PI/5,rr=i%2?r*inner:r;c.lineTo(x+Math.cos(a)*rr,y+Math.sin(a)*rr)}c.closePath();c.fillStyle=fill;c.fill()}
function heart(c,x,y,s,fill){c.save();c.translate(x,y);c.scale(s/24,s/24);c.beginPath();c.moveTo(0,9);c.bezierCurveTo(-15,-1,-11,-15,0,-7);c.bezierCurveTo(11,-15,15,-1,0,9);c.fillStyle=fill;c.fill();c.restore()}
function pine(c,x,y,h,col,snow,w=h*.62){const tiers=3;for(let i=0;i<tiers;i++){const ty=y-h+(h*.18)+i*(h*.27),th=h*.42,tw=w*(.55+.22*i);c.fillStyle=col;c.beginPath();c.moveTo(x,ty-th*.55);c.lineTo(x+tw/2,ty+th*.45);c.lineTo(x-tw/2,ty+th*.45);c.closePath();c.fill();if(snow){c.fillStyle=snow;c.beginPath();c.moveTo(x,ty-th*.55);c.lineTo(x+tw*.2,ty-th*.55+th*.4);c.quadraticCurveTo(x,ty-th*.55+th*.28,x-tw*.2,ty-th*.55+th*.4);c.closePath();c.fill()}}c.fillStyle='#5c3a28';c.fillRect(x-w*.05,y-h*.1,w*.1,h*.12)}
function snowDots(c,W,H,n,seed,a=.85,maxR=4){const g=rand(seed);c.save();for(let i=0;i<n;i++){const r=1+g()*maxR;c.globalAlpha=a*(.35+g()*.65);c.fillStyle='#fff';c.beginPath();c.arc(g()*W,g()*H,r,0,TAU);c.fill()}c.restore()}
function ground(c,W,H,y,col,seed=3){c.fillStyle=col;c.beginPath();c.moveTo(0,H);c.lineTo(0,y);const g=rand(seed);let x=0;while(x<W){const nx=x+W*.12,cy=y-18+g()*30;c.quadraticCurveTo(x+W*.06,cy-14,nx,y+(g()-.5)*14);x=nx}c.lineTo(W,H);c.closePath();c.fill()}
function house(c,x,y,w,h,{wall,roof,win,door}){c.fillStyle=wall;c.fillRect(x,y-h,w,h);c.fillStyle=roof;c.beginPath();c.moveTo(x-w*.1,y-h);c.lineTo(x+w/2,y-h-w*.42);c.lineTo(x+w*1.1,y-h);c.closePath();c.fill();c.fillStyle='#fff';c.beginPath();c.moveTo(x-w*.1,y-h);c.lineTo(x+w/2,y-h-w*.42);c.lineTo(x+w*1.1,y-h);c.lineTo(x+w*1.04,y-h-4);c.lineTo(x+w/2,y-h-w*.42-6);c.lineTo(x-w*.04,y-h-4);c.closePath();c.fillStyle='rgba(255,255,255,.95)';c.fill();c.fillStyle=win;const ww=w*.2;c.fillRect(x+w*.14,y-h*.7,ww,ww*1.1);c.fillRect(x+w*.66,y-h*.7,ww,ww*1.1);c.fillStyle=door||'#7a3b2a';c.fillRect(x+w*.4,y-h*.42,w*.2,h*.42)}
function gift(c,x,y,s,col='#e0435a',rib='#f2b544'){c.save();c.fillStyle=col;c.fillRect(x-s/2,y-s/2,s,s*.9);c.fillStyle='rgba(0,0,0,.12)';c.fillRect(x-s/2,y+s*.1,s,s*.3);c.fillStyle=rib;c.fillRect(x-s*.09,y-s/2,s*.18,s*.9);c.fillStyle=col;c.fillRect(x-s*.56,y-s*.68,s*1.12,s*.2);c.fillStyle=rib;c.fillRect(x-s*.09,y-s*.68,s*.18,s*.2);c.beginPath();c.ellipse(x-s*.2,y-s*.8,s*.22,s*.12,-.5,0,TAU);c.ellipse(x+s*.2,y-s*.8,s*.22,s*.12,.5,0,TAU);c.fillStyle=rib;c.fill();c.restore()}
function holly(c,x,y,s,rot=0){c.save();c.translate(x,y);c.rotate(rot);for(const a of [-.7,0,.7]){c.save();c.rotate(a);c.fillStyle='#1f6b4c';c.beginPath();c.moveTo(0,0);c.bezierCurveTo(s*.28,-s*.2,s*.5,-s*.12,s*.62,0);c.bezierCurveTo(s*.5,s*.14,s*.28,s*.2,0,0);c.fill();c.strokeStyle='#154a35';c.lineWidth=s*.02;c.beginPath();c.moveTo(0,0);c.lineTo(s*.6,0);c.stroke();c.restore()}for(const [bx,by] of [[-.06,-.05],[.05,.05],[.0,.14]]){c.fillStyle='#d63a52';c.beginPath();c.arc(bx*s,by*s,s*.07,0,TAU);c.fill();c.fillStyle='rgba(255,255,255,.7)';c.beginPath();c.arc(bx*s-s*.02,by*s-s*.02,s*.02,0,TAU);c.fill()}c.restore()}
function bell(c,x,y,s){c.save();c.translate(x,y);c.fillStyle='#f2b544';c.strokeStyle='#b07a1c';c.lineWidth=s*.05;c.beginPath();c.moveTo(-s*.5,s*.4);c.bezierCurveTo(-s*.4,s*.3,-s*.4,-s*.3,0,-s*.45);c.bezierCurveTo(s*.4,-s*.3,s*.4,s*.3,s*.5,s*.4);c.closePath();c.fill();c.stroke();c.fillStyle='#b07a1c';c.beginPath();c.arc(0,s*.5,s*.12,0,TAU);c.fill();c.fillStyle='#d63a52';c.beginPath();c.arc(0,-s*.5,s*.1,0,TAU);c.fill();c.restore()}
function snowman(c,x,y,s){c.save();c.translate(x,y);c.fillStyle='#fff';c.strokeStyle='#cfd9ea';c.lineWidth=s*.03;for(const [cy,r] of [[s*.38,s*.34],[-s*.05,s*.26],[-s*.4,s*.19]]){c.beginPath();c.arc(0,cy,r,0,TAU);c.fill();c.stroke()}c.fillStyle='#2a1620';c.beginPath();c.arc(-s*.07,-s*.43,s*.025,0,TAU);c.arc(s*.07,-s*.43,s*.025,0,TAU);c.fill();c.fillStyle='#f08a24';c.beginPath();c.moveTo(0,-s*.4);c.lineTo(s*.2,-s*.37);c.lineTo(0,-s*.34);c.fill();c.fillStyle='#d63a52';c.fillRect(-s*.2,-s*.28,s*.4,s*.07);c.fillRect(s*.08,-s*.28,s*.07,s*.22);c.fillStyle='#2a1620';c.fillRect(-s*.15,-s*.66,s*.3,s*.06);c.fillRect(-s*.1,-s*.84,s*.2,s*.2);c.fillStyle='#2a1620';for(const y2 of [-.1,.05,.2])c.fillRect(-s*.02,y2*s,s*.04,s*.04);c.restore()}
function drawSticker(c,kind,x,y,s){
  if(kind==='estrela')return star5(c,x,y,s*.5,'#f2b544');
  if(kind==='presente')return gift(c,x,y+s*.1,s*.7);
  if(kind==='coracao')return heart(c,x,y,s*1.1,'#e0435a');
  if(kind==='azevinho')return holly(c,x-s*.3,y,s*1.2,-.4);
  if(kind==='boneco')return snowman(c,x,y,s*.95);
  if(kind==='sino')return bell(c,x,y,s*.85);
  if(kind==='floquinho')return R.floq.draw(c,x-s*.5,y-s*.5,s);
}
function lightsString(c,W,y,amp,n,seed,size=1){const g=rand(seed),cols=['#ffd86b','#ff6b81','#7fd1ff','#9bffb0'];c.save();c.strokeStyle='#0e2a20';c.lineWidth=3*size;c.beginPath();for(let i=0;i<=40;i++){const t=i/40,x=t*W,yy=y+Math.sin(t*Math.PI*n)*amp;i?c.lineTo(x,yy):c.moveTo(x,yy)}c.stroke();for(let i=0;i<n*5;i++){const t=(i+.5)/(n*5),x=t*W,yy=y+Math.sin(t*Math.PI*n)*amp,col=cols[i%4];const rg=c.createRadialGradient(x,yy+10*size,0,x,yy+10*size,26*size);rg.addColorStop(0,col+'aa');rg.addColorStop(1,col+'00');c.fillStyle=rg;c.fillRect(x-30*size,yy-16*size,60*size,60*size);c.fillStyle=col;c.beginPath();c.ellipse(x,yy+9*size,5*size,8*size,0,0,TAU);c.fill();c.fillStyle='#223';c.fillRect(x-2*size,yy,4*size,3*size)}c.restore()}

/* ------------------------------------------------------------ Layout */
function layoutOf(fmt,W,H){
  if(fmt==='paisagem')return{text:{x:W*.06,y:H*.08,w:W*.55,h:H*.84,align:'left'},art:{x:W*.6,y:0,w:W*.4,h:H}};
  if(fmt==='quadrado')return{text:{x:W*.09,y:H*.37,w:W*.82,h:H*.55,align:'center'},art:{x:0,y:0,w:W,h:H*.36}};
  return{text:{x:W*.09,y:H*.45,w:W*.82,h:H*.47,align:'center'},art:{x:0,y:0,w:W,h:H*.42}};
}
const isLand=f=>f==='paisagem';

/* ------------------------------------------------------------ Modelos */
const T={
  vila:{ink:'#3b1f27',sub:'#5a3b44',accent:'#d63a52',title:'700 {s}px Fredoka',body:'600 {s}px Nunito',hand:'700 {s}px Caveat',panel:'rgba(255,255,255,.86)',eyebrow:'#d63a52',
    bg(c,W,H,L,o){const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'#86a9d9');g.addColorStop(.55,'#cfe1f4');g.addColorStop(1,'#fff3e6');c.fillStyle=g;c.fillRect(0,0,W,H);
      const mx=L.art.x+L.art.w*.72,my=L.art.y+(isLand(o.fmt)?H*.17:L.art.h*.25),mr=Math.min(W,H)*.06;const mg=c.createRadialGradient(mx,my,mr*.4,mx,my,mr*3);mg.addColorStop(0,'rgba(255,250,225,.9)');mg.addColorStop(1,'rgba(255,250,225,0)');c.fillStyle=mg;c.fillRect(mx-mr*3,my-mr*3,mr*6,mr*6);c.fillStyle='#fffbe3';c.beginPath();c.arc(mx,my,mr,0,TAU);c.fill();
      snowDots(c,W,H,90,5,.9,3.5);const by=isLand(o.fmt)?H:L.art.h+H*.01;
      ground(c,W,H,isLand(o.fmt)?H-95:by,'#fff',7);
      const hy=isLand(o.fmt)?H-82:by-2,hs=Math.min(W,H)*(isLand(o.fmt)?.16:.14),ax=L.art.x;
      const row=isLand(o.fmt)?[[.64,.8,'#e0435a'],[.76,1,'#f2b544'],[.89,.85,'#2f7a59']]:[[.12,.9,'#e0435a'],[.34,1.1,'#f2b544'],[.58,.95,'#2f7a59'],[.78,.85,'#6aa8e8']];
      for(const [fx,sc,col] of row){house(c,W*fx,hy,hs*sc,hs*sc*.8,{wall:'#fff6ea',roof:col,win:'#ffd86b'})}
      for(const fx of (isLand(o.fmt)?[.6,.72,.86,.97]:[.05,.24,.5,.7,.93])){pine(c,W*fx,hy+2,hs*(1.4+((fx*13)%.6)),'#2f7a59','#fff')}
      snowDots(c,W,H,40,9,.95,5)}},
  aurora:{ink:'#f4f9ff',sub:'#cfe3f5',accent:'#9bffe0',title:'italic 600 {s}px "Playfair Display"',body:'600 {s}px Nunito',hand:'700 {s}px Caveat',panel:'rgba(7,15,42,.45)',eyebrow:'#9bffe0',
    bg(c,W,H,L,o){const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'#050b22');g.addColorStop(.6,'#0f2147');g.addColorStop(1,'#14305a');c.fillStyle=g;c.fillRect(0,0,W,H);const r=rand(21);for(let i=0;i<150;i++){c.globalAlpha=.3+r()*.7;c.fillStyle='#fff';c.beginPath();c.arc(r()*W,r()*H*.75,.6+r()*1.8,0,TAU);c.fill()}c.globalAlpha=1;
      const bands=[['#2dffb3','#5b8cff',.2],['#7bffd0','#c06bff',.3],['#3df2ff','#4dffa6',.4]];c.save();c.globalCompositeOperation='lighter';bands.forEach(([a,b,k],i)=>{const base=H*(isLand(o.fmt)?.25:.2)+i*H*.05,amp=H*.07;const lg=c.createLinearGradient(0,base-amp*2,0,base+amp*5);lg.addColorStop(0,a+'00');lg.addColorStop(.35,a+'88');lg.addColorStop(.7,b+'55');lg.addColorStop(1,b+'00');c.fillStyle=lg;c.beginPath();c.moveTo(0,base);for(let x=0;x<=W;x+=12)c.lineTo(x,base+Math.sin(x/W*6+i*1.7)*amp+Math.sin(x/W*13+i)*amp*.4);for(let x=W;x>=0;x-=12)c.lineTo(x,base+amp*5+Math.sin(x/W*5+i)*amp*.8);c.closePath();c.fill()});c.restore();
      const gy=H*(isLand(o.fmt)?.86:.93);c.fillStyle='#0b1a38';c.beginPath();c.moveTo(0,H);c.lineTo(0,gy-H*.08);for(let x=0;x<=W;x+=W/9){c.lineTo(x+W/18,gy-H*(.1+.07*Math.sin(x/90)));c.lineTo(x+W/9,gy-H*.06)}c.lineTo(W,H);c.fill();
      ground(c,W,H,gy,'#e6f0ff',4);for(let i=0;i<(isLand(o.fmt)?9:12);i++)pine(c,W*(.03+i*(.95/(isLand(o.fmt)?9:12))),gy+6,H*(.12+.08*((i*7)%3)/2),'#08142c','rgba(210,230,255,.9)')}},
  royal:{ink:'#fff3dc',sub:'#f3dcc0',accent:'#f2c46d',title:'400 {s}px "Great Vibes"',body:'600 {s}px "Playfair Display"',hand:'400 {s}px "Great Vibes"',panel:null,eyebrow:'#f2c46d',tscale:1.45,hscale:1.35,inset:{x:.04,y:.04},
    bg(c,W,H,L,o,A){const g=c.createRadialGradient(W*.5,H*.35,40,W*.5,H*.5,Math.max(W,H)*.75);g.addColorStop(0,'#a8263d');g.addColorStop(1,'#32060f');c.fillStyle=g;c.fillRect(0,0,W,H);const r=rand(11);for(let i=0;i<55;i++)star5(c,r()*W,r()*H,2+r()*4,'rgba(242,196,109,.45)');
      const gold=c.createLinearGradient(0,0,W,H);gold.addColorStop(0,'#fbe3a1');gold.addColorStop(.5,'#c9962f');gold.addColorStop(1,'#f6d98a');c.strokeStyle=gold;const m=Math.min(W,H)*.035;c.lineWidth=7;c.strokeRect(m,m,W-2*m,H-2*m);c.lineWidth=2;c.strokeRect(m*1.9,m*1.9,W-3.8*m,H-3.8*m);
      for(const [cx,cy,sx,sy] of [[m*1.9,m*1.9,1,1],[W-m*1.9,m*1.9,-1,1],[m*1.9,H-m*1.9,1,-1],[W-m*1.9,H-m*1.9,-1,-1]]){c.save();c.translate(cx,cy);c.scale(sx,sy);c.fillStyle=gold;c.beginPath();c.moveTo(0,0);c.lineTo(m*1.6,0);c.lineTo(m*1.6,m*.25);c.lineTo(m*.25,m*.25);c.lineTo(m*.25,m*1.6);c.lineTo(0,m*1.6);c.fill();star5(c,m*.9,m*.9,m*.38,'#fbe3a1');c.restore()}
      const cx=L.art.x+L.art.w/2,cy=L.art.y+L.art.h*(isLand(o.fmt)?.5:.52),rr=Math.min(L.art.w,L.art.h)*(isLand(o.fmt)?.4:.34);const hg=c.createRadialGradient(cx,cy,rr*.3,cx,cy,rr*1.5);hg.addColorStop(0,'rgba(255,214,120,.5)');hg.addColorStop(1,'rgba(255,214,120,0)');c.fillStyle=hg;c.fillRect(cx-rr*1.6,cy-rr*1.6,rr*3.2,rr*3.2);
      if(A.crest){c.drawImage(A.crest,cx-rr,cy-rr,rr*2,rr*2)}else{c.fillStyle=gold;c.beginPath();c.arc(cx,cy,rr*.8,0,TAU);c.fill()}}},
  pergaminho:{ink:'#4b2e1c',sub:'#5e3d27',accent:'#9b2335',title:'400 {s}px "Great Vibes"',body:'600 {s}px "Playfair Display"',hand:'400 {s}px "Great Vibes"',panel:null,tscale:1.5,hscale:1.35,eyebrow:'#9b2335',greet:'Querido(a)',inset:{x:.04,y:.04},
    bg(c,W,H,L,o){const wg=c.createLinearGradient(0,0,W,H);wg.addColorStop(0,'#3a2418');wg.addColorStop(1,'#1f120b');c.fillStyle=wg;c.fillRect(0,0,W,H);const m=Math.min(W,H)*.035,r=rand(8);
      c.save();c.shadowColor='rgba(0,0,0,.6)';c.shadowBlur=40;c.shadowOffsetY=14;c.fillStyle='#ecd9a8';c.beginPath();const pts=[];const steps=70;for(let i=0;i<steps;i++){const t=i/steps;let x,y;const w=W-2*m,h=H-2*m;if(t<.25){x=m+w*(t/.25);y=m}else if(t<.5){x=W-m;y=m+h*((t-.25)/.25)}else if(t<.75){x=W-m-w*((t-.5)/.25);y=H-m}else{x=m;y=H-m-h*((t-.75)/.25)}pts.push([x+(r()-.5)*m*.5,y+(r()-.5)*m*.5])}pts.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.closePath();c.fill();c.restore();
      const pg=c.createRadialGradient(W/2,H/2,Math.min(W,H)*.2,W/2,H/2,Math.max(W,H)*.7);pg.addColorStop(0,'rgba(255,244,205,.9)');pg.addColorStop(.7,'rgba(222,190,126,.4)');pg.addColorStop(1,'rgba(120,70,30,.55)');c.fillStyle=pg;c.beginPath();pts.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.closePath();c.fill();
      c.save();c.beginPath();pts.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.closePath();c.clip();for(let i=0;i<900;i++){c.globalAlpha=r()*.12;c.fillStyle=r()>.5?'#7a5128':'#fff6d8';c.fillRect(r()*W,r()*H,1+r()*2,1+r()*2)}c.restore();c.globalAlpha=1;
      c.strokeStyle='rgba(155,35,53,.45)';c.lineWidth=3;c.strokeRect(m*2.2,m*2.2,W-m*4.4,H-m*4.4);
      const sx=isLand(o.fmt)?L.art.x+L.art.w*.5:W*.5,sy=isLand(o.fmt)?H*.5:L.art.h*.55,sr=Math.min(L.art.w,L.art.h)*(isLand(o.fmt)?.27:.3);
      c.save();c.shadowColor='rgba(60,0,10,.5)';c.shadowBlur=24;c.shadowOffsetY=8;c.fillStyle='#8f1d2e';c.beginPath();for(let i=0;i<=28;i++){const a=i/28*TAU,rr=sr*(1+.06*Math.sin(a*7+1)+.03*Math.sin(a*3));c.lineTo(sx+Math.cos(a)*rr,sy+Math.sin(a)*rr)}c.closePath();c.fill();c.restore();c.strokeStyle='#6d1220';c.lineWidth=sr*.06;c.beginPath();c.arc(sx,sy,sr*.74,0,TAU);c.stroke();const hl=c.createRadialGradient(sx-sr*.3,sy-sr*.35,2,sx,sy,sr);hl.addColorStop(0,'rgba(255,170,170,.45)');hl.addColorStop(1,'rgba(255,170,170,0)');c.fillStyle=hl;c.beginPath();c.arc(sx,sy,sr,0,TAU);c.fill();
      c.fillStyle='#f6d98a';c.beginPath();const k=sr*.36;c.moveTo(sx-k,sy+k*.6);c.lineTo(sx-k,sy-k*.4);c.lineTo(sx-k*.5,sy+k*.05);c.lineTo(sx,sy-k*.8);c.lineTo(sx+k*.5,sy+k*.05);c.lineTo(sx+k,sy-k*.4);c.lineTo(sx+k,sy+k*.6);c.closePath();c.fill();c.fillStyle='#6d1220';c.fillRect(sx-k,sy+k*.65,k*2,k*.18)}},
  pixel:{ink:'#3b1f27',sub:'#5a3b44',accent:'#d63a52',title:'700 {s}px Fredoka',body:'600 {s}px Nunito',hand:'700 {s}px Caveat',panel:'rgba(255,255,255,.84)',eyebrow:'#1f6b4c',hscale:1.05,
    bg(c,W,H,L,o){const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'#fff0ea');g.addColorStop(.56,'#ffe4db');g.addColorStop(1,'#ffeeda');c.fillStyle=g;c.fillRect(0,0,W,H);
      const r=rand(4);for(let i=0;i<18;i++){const x=r()*W,y=r()*H*.8,rr=18+r()*42;const lg=c.createRadialGradient(x,y,0,x,y,rr);lg.addColorStop(0,'rgba(255,255,255,.75)');lg.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=lg;c.fillRect(x-rr,y-rr,rr*2,rr*2)}
      const land=isLand(o.fmt),hy=H*(land?.82:.84);lightsString(c,W,H*(land?.1:.08),H*(land?.03:.02),land?3:2,7,Math.min(W,H)/760);
      c.fillStyle='#f4f8ff';c.beginPath();c.moveTo(0,hy);c.bezierCurveTo(W*.25,hy-H*.08,W*.5,hy+H*.03,W*.75,hy-H*.05);c.lineTo(W,hy-H*.02);c.lineTo(W,H);c.lineTo(0,H);c.fill();
      c.fillStyle='#dfe9f7';c.beginPath();c.moveTo(0,hy+H*.06);c.bezierCurveTo(W*.3,hy,W*.6,hy+H*.1,W,hy+H*.04);c.lineTo(W,H);c.lineTo(0,H);c.fill();
      const fw=Math.min(W,H)*(land?.28:.24);R.floq.draw(c,W*(land?.77:.65),hy-fw*.8,fw);gift(c,W*(land?.65:.48),hy+fw*.08,fw*.42,'#e0435a','#f2b544');gift(c,W*(land?.87:.76),hy+fw*.12,fw*.34,'#1f6b4c','#fff3b8')}},
  bengala:{ink:'#3b1f27',sub:'#5a3b44',accent:'#d63a52',title:'700 {s}px Fredoka',body:'600 {s}px Nunito',hand:'700 {s}px Caveat',panel:null,eyebrow:'#1f6b4c',inset:{x:.05,y:.05},
    bg(c,W,H,L,o){c.fillStyle='#fff7ef';c.fillRect(0,0,W,H);const b=Math.min(W,H)*.05;c.save();c.beginPath();c.rect(0,0,W,H);c.rect(b,b,W-2*b,H-2*b);c.clip('evenodd');c.fillStyle='#fff';c.fillRect(0,0,W,H);c.fillStyle='#d63a52';c.lineWidth=b*.9;const sw=b*1.1;c.translate(W/2,H/2);c.rotate(-Math.PI/4);const dd=Math.hypot(W,H);for(let x=-dd;x<dd;x+=sw*2)c.fillRect(x,-dd,sw,dd*2);c.restore();
      c.save();c.shadowColor='rgba(120,35,50,.25)';c.shadowBlur=18;c.strokeStyle='rgba(120,35,50,.0)';c.strokeRect(b,b,W-2*b,H-2*b);c.restore();
      const r=rand(14);c.fillStyle='rgba(31,107,76,.07)';for(let i=0;i<18;i++){c.beginPath();c.arc(b*2+r()*(W-4*b),b*2+r()*(H-4*b),10+r()*26,0,TAU);c.fill()}
      for(const [x,y,rot] of [[b*1.1,b*1.1,.8],[W-b*1.1,b*1.1,2.3],[W-b*1.1,H-b*1.1,3.9],[b*1.1,H-b*1.1,5.4]])holly(c,x,y,Math.min(W,H)*.2,rot);
      const gx=L.art.x+L.art.w*.5,gy=isLand(o.fmt)?H*.68:L.art.h*.82;if(isLand(o.fmt)){gift(c,gx-70,gy+40,120,'#1f6b4c','#f2b544');gift(c,gx+60,gy+60,90,'#d63a52','#fff');gift(c,gx,gy-50,100,'#3c7ed6','#fff3b8')}else{gift(c,W*.35,gy+20,150,'#1f6b4c','#f2b544');gift(c,W*.62,gy+40,120,'#d63a52','#fff');gift(c,W*.5,gy-70,130,'#3c7ed6','#fff3b8')}}},
  lareira:{ink:'#fff1e0',sub:'#f6dcc4',accent:'#ffc15e',title:'700 {s}px Fredoka',body:'600 {s}px Nunito',hand:'700 {s}px Caveat',panel:'rgba(26,8,6,.58)',eyebrow:'#ffc15e',inset:{x:0,y:.07},
    bg(c,W,H,L,o){c.fillStyle='#5a2222';c.fillRect(0,0,W,H);const bh=Math.round(H/16),bw=bh*2.4,r=rand(31);for(let y=0,row=0;y<H;y+=bh,row++){for(let x=-(row%2)*bw/2;x<W;x+=bw){c.fillStyle=`hsl(${4+r()*6},${40+r()*12}%,${22+r()*8}%)`;c.fillRect(x+2,y+2,bw-4,bh-4)}}
      const vg=c.createRadialGradient(W*.8,H*.6,40,W*.5,H*.5,Math.max(W,H)*.8);vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,'rgba(10,0,0,.75)');c.fillStyle=vg;c.fillRect(0,0,W,H);
      const fx=L.art.x+L.art.w*.5,fw=Math.min(L.art.w*(isLand(o.fmt)?.9:.5),W*.55),fh=isLand(o.fmt)?H*.62:L.art.h*.62,fy=isLand(o.fmt)?H-fh*.92:L.art.h*.9-fh*.15,top=fy-fh*.15;
      const my=isLand(o.fmt)?H*.09:L.art.h*.12;
      c.fillStyle='#d9c7a8';c.fillRect(fx-fw/2-14,fy,fw+28,fh);c.fillStyle='#b8a384';c.fillRect(fx-fw/2-26,fy-16,fw+52,18);
      const ow=fw*.7,oh=fh*.72,ox=fx-ow/2,oy=fy+fh-oh;c.fillStyle='#160a08';c.beginPath();c.moveTo(ox,fy+fh);c.lineTo(ox,oy+oh*.3);c.quadraticCurveTo(ox,oy,fx,oy);c.quadraticCurveTo(ox+ow,oy,ox+ow,oy+oh*.3);c.lineTo(ox+ow,fy+fh);c.closePath();c.fill();
      c.save();c.beginPath();c.moveTo(ox,fy+fh);c.lineTo(ox,oy+oh*.3);c.quadraticCurveTo(ox,oy,fx,oy);c.quadraticCurveTo(ox+ow,oy,ox+ow,oy+oh*.3);c.lineTo(ox+ow,fy+fh);c.closePath();c.clip();
      const gl=c.createRadialGradient(fx,fy+fh,4,fx,fy+fh,oh*1.1);gl.addColorStop(0,'rgba(255,200,90,.95)');gl.addColorStop(.45,'rgba(255,110,30,.55)');gl.addColorStop(1,'rgba(120,20,0,0)');c.fillStyle=gl;c.fillRect(ox,oy,ow,oh);
      const flame=(sc,c1,c2,dx)=>{const fh2=oh*.62*sc,fw2=ow*.24*sc;const g2=c.createLinearGradient(0,fy+fh-fh2,0,fy+fh);g2.addColorStop(0,c1);g2.addColorStop(1,c2);c.fillStyle=g2;c.beginPath();c.moveTo(fx+dx-fw2,fy+fh-oh*.08);c.bezierCurveTo(fx+dx-fw2*1.2,fy+fh-fh2*.5,fx+dx-fw2*.1,fy+fh-fh2*.7,fx+dx,fy+fh-fh2);c.bezierCurveTo(fx+dx+fw2*.2,fy+fh-fh2*.6,fx+dx+fw2*1.3,fy+fh-fh2*.5,fx+dx+fw2,fy+fh-oh*.08);c.closePath();c.fill()};
      flame(1,'#ff5a1f','#ffb13b',-ow*.14);flame(1.15,'#ff7a1f','#ffd25a',ow*.1);flame(.8,'#ffd25a','#fff3b0',0);c.restore();
      c.fillStyle='#4a2c1a';c.fillRect(ox+ow*.1,fy+fh-oh*.1,ow*.8,oh*.1);c.fillStyle='#6b3f22';c.fillRect(ox+ow*.14,fy+fh-oh*.17,ow*.72,oh*.09);
      const wg=c.createRadialGradient(fx,fy+fh,10,fx,fy+fh,Math.max(W,H)*.6);wg.addColorStop(0,'rgba(255,150,60,.28)');wg.addColorStop(1,'rgba(255,150,60,0)');c.fillStyle=wg;c.fillRect(0,0,W,H);
      c.strokeStyle='#1f6b4c';c.lineWidth=14;c.lineCap='round';c.beginPath();for(let i=0;i<=40;i++){const x=i/40*W,y=my+Math.sin(i/40*Math.PI*6)*14;i?c.lineTo(x,y):c.moveTo(x,y)}c.stroke();const gr=rand(2);for(let i=0;i<26;i++){const t=(i+.5)/26,x=t*W,y=my+Math.sin(t*Math.PI*6)*14,col=['#ffd86b','#ff6b81','#7fd1ff'][i%3];const lg=c.createRadialGradient(x,y,0,x,y,16);lg.addColorStop(0,col+'cc');lg.addColorStop(1,col+'00');c.fillStyle=lg;c.fillRect(x-16,y-16,32,32);c.fillStyle=col;c.beginPath();c.arc(x,y,4.5,0,TAU);c.fill();if(gr()>.7){c.fillStyle='#d63a52';c.beginPath();c.arc(x+8,y+7,5,0,TAU);c.fill()}}
      const sock=(x,y,s,col,cuff)=>{c.save();c.translate(x,y);c.fillStyle=col;c.beginPath();c.moveTo(-s*.28,0);c.lineTo(s*.28,0);c.lineTo(s*.28,s*.62);c.quadraticCurveTo(s*.32,s*.95,s*.62,s*.98);c.quadraticCurveTo(s*.78,s*.98,s*.78,s*.82);c.quadraticCurveTo(s*.78,s*.68,s*.55,s*.66);c.lineTo(s*.28,s*.66);c.lineTo(-s*.28,s*.66);c.closePath();c.fill();c.fillStyle=cuff;c.beginPath();roundRect(c,-s*.34,-s*.04,s*.68,s*.2,s*.06);c.fill();c.fillStyle='rgba(255,255,255,.2)';c.fillRect(-s*.2,s*.2,s*.1,s*.4);c.restore()};
      const ss=Math.min(W,H)*(isLand(o.fmt)?.22:.2),sy2=my+22;if(isLand(o.fmt)){sock(W*.67,sy2,ss,'#d63a52','#fff');sock(W*.8,sy2,ss*.9,'#1f6b4c','#fff3b8');sock(W*.92,sy2,ss*.85,'#3c7ed6','#fff')}else{sock(W*.2,sy2,ss,'#d63a52','#fff');sock(W*.8,sy2,ss*.9,'#1f6b4c','#fff3b8')}
      snowDots(c,W,H,24,6,.35,2.5)}},
  polaroid:{ink:'#ffffff',sub:'#e4f2ea',accent:'#ffd86b',title:'700 {s}px Fredoka',body:'600 {s}px Nunito',hand:'700 {s}px Caveat',panel:null,eyebrow:'#ffd86b',
    bg(c,W,H,L,o,A){const g=c.createLinearGradient(0,0,W,H);g.addColorStop(0,'#1f5a43');g.addColorStop(1,'#0f3025');c.fillStyle=g;c.fillRect(0,0,W,H);const r=rand(17);c.fillStyle='rgba(255,255,255,.04)';for(let i=0;i<60;i++){c.beginPath();c.arc(r()*W,r()*H,20+r()*60,0,TAU);c.fill()}
      lightsString(c,W,H*(isLand(o.fmt)?.07:.04),H*(isLand(o.fmt)?.035:.02),isLand(o.fmt)?3:2,3,Math.min(W,H)/675);
      const pw=Math.min(L.art.w*(isLand(o.fmt)?.86:.6),L.art.h*(isLand(o.fmt)?.62:.72)),ph=pw*1.18,px=L.art.x+L.art.w/2,py=isLand(o.fmt)?H*.55:L.art.h*.56;
      c.save();c.translate(px,py);c.rotate(-.07);c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=32;c.shadowOffsetY=16;c.fillStyle='#fffdf8';c.fillRect(-pw/2,-ph/2,pw,ph);c.shadowColor='transparent';const m=pw*.07,iw=pw-2*m,ih=ph*.76;c.save();c.beginPath();c.rect(-pw/2+m,-ph/2+m,iw,ih);c.clip();if(A.photo){const s=Math.max(iw/A.photo.width,ih/A.photo.height);c.drawImage(A.photo,-pw/2+m+(iw-A.photo.width*s)/2,-ph/2+m+(ih-A.photo.height*s)/2,A.photo.width*s,A.photo.height*s)}else{c.fillStyle='#d63a52';c.fillRect(-pw/2+m,-ph/2+m,iw,ih)}c.restore();
      c.fillStyle='#3b1f27';c.font=`700 ${pw*.09}px Caveat`;c.textAlign='center';c.fillText('Família Royal, Natal 2026',0,ph/2-m*.9);
      c.fillStyle='rgba(242,196,109,.85)';c.save();c.rotate(.12);c.fillRect(-pw*.12,-ph/2-pw*.04,pw*.24,pw*.09);c.restore();c.restore();snowDots(c,W,H,50,2,.6,3)}}
};

/* ------------------------------------------------------------ Texto */
function fontStr(tpl,key,size){return tpl[key].replace('{s}',Math.round(size))}
function fitLines(c,text,maxW){const out=[];for(const para of String(text).split(/\n/)){const words=para.split(/\s+/).filter(Boolean);let line='';for(const w of words){const t=line?line+' '+w:w;if(c.measureText(t).width>maxW&&line){out.push(line);line=w}else line=t}out.push(line)}return out}
function drawText(c,tpl,box,v,o){
  const u=box.w/660,cx=box.align==='center'?box.x+box.w/2:box.x,left=box.x;
  c.textAlign=box.align;c.textBaseline='alphabetic';
  if(tpl.panel){const pad=26*u;c.fillStyle=tpl.panel;roundRect(c,box.x-pad,box.y-pad*.6,box.w+pad*2,box.h+pad*1.2,28*u);c.fill()}
  let y=box.y;
  c.fillStyle=tpl.eyebrow;c.font='500 '+Math.round(21*u)+'px Fredoka';c.fillText('CORREIO NATALINO  /  ROYAL',cx,y+18*u);
  c.globalAlpha=.55;c.strokeStyle=tpl.eyebrow;c.lineWidth=2;c.beginPath();const lw=box.w*(box.align==='center'?.5:1);const lx=box.align==='center'?cx-lw/2:left;c.moveTo(lx,y+34*u);c.lineTo(lx+lw,y+34*u);c.stroke();c.globalAlpha=1;
  y+=34*u+(tpl.greet?50:56)*u;
  const hs=(tpl.hscale||1)*44*u,greet=tpl.greet?`${tpl.greet} ${v.to||'amigo(a)'},`:(v.to?`Para ${v.to},`:'Para você,');
  c.fillStyle=tpl.accent;c.font=fontStr(tpl,'hand',hs);
  let gtxt=greet;while(c.measureText(gtxt).width>box.w&&gtxt.length>6){gtxt=gtxt.slice(0,-2)}
  c.fillText(gtxt===greet?greet:gtxt.trimEnd()+'...',cx,y);
  y+=(tpl.hscale?hs*.18:10*u)+((tpl.tscale||1)>1?6*u:0);
  let ts=(tpl.tscale||1)*86*u;c.font=fontStr(tpl,'title',ts);const title='Feliz Natal!';while(c.measureText(title).width>box.w&&ts>30){ts-=3;c.font=fontStr(tpl,'title',ts)}
  y+=ts*.92;c.fillStyle=tpl.ink;c.fillText(title,cx,y);
  const sigH=(v.from?100:86)*u,footH=34*u,avail=box.y+box.h-y-sigH-footH-14*u;
  let bs=34*u,lines=[],lh=0;for(;bs>=19*u;bs-=1*u){c.font=fontStr(tpl,'body',bs);lines=fitLines(c,v.msg,box.w);lh=bs*1.42;if(lines.length*lh<=avail)break}
  c.fillStyle=tpl.sub;let ly=y+bs*1.55;for(const ln of lines.slice(0,12)){c.fillText(ln,cx,ly);ly+=lh}
  c.fillStyle=tpl.accent;c.font=fontStr(tpl,'hand',(tpl.hscale||1)*46*u);const sigY=Math.min(ly+22*u,box.y+box.h-footH-28*u);
  const sig=v.from?`Com carinho, ${v.from}`:'Com carinho,';c.fillText(sig,cx,sigY);
  if(!v.from){c.fillStyle=tpl.sub;c.font='600 '+Math.round(22*u)+'px Nunito';c.globalAlpha=.85;c.fillText('de alguém da Família',cx,sigY+30*u);c.globalAlpha=1}
  c.fillStyle=tpl.ink;c.globalAlpha=.85;c.font='500 '+Math.round(19*u)+'px Fredoka';c.fillText('FAMÍLIA ROYAL  ·  NATAL 2026',cx,box.y+box.h);c.globalAlpha=1;
}

/* ------------------------------------------------------------ Render */
async function assetsFor(tpl){
  const A={};
  if(tpl==='polaroid')A.photo=await loadImg('/assets/royal-christmas/familia.webp');
  if(tpl==='royal')A.crest=await loadImg('/assets/royal-christmas/royal-crest.png');
  return A;
}
async function render(cv,o){
  const F=FORMATS[o.fmt],W=o.w||F.w,H=o.h||Math.round(W*F.h/F.w);cv.width=W;cv.height=H;
  const c=cv.getContext('2d'),tpl=T[o.tpl],L=layoutOf(o.fmt,W,H),A=await assetsFor(o.tpl);
  if(tpl.inset){const i=tpl.inset,t=L.text;t.x+=W*i.x;t.w-=W*i.x*(t.align==='center'?2:1.2);t.y+=H*i.y;t.h-=H*i.y*2}
  c.save();c.clearRect(0,0,W,H);tpl.bg(c,W,H,L,o,A);
  drawText(c,tpl,L.text,o,o);
  if(o.sticker&&o.sticker!=='nenhum'){const t=L.text,sz=Math.min(W,H)*(isLand(o.fmt)?.15:.14),sx=t.align==='center'?t.x+t.w-sz*.45:t.x+t.w-sz*.35,sy=t.y+t.h-sz*(isLand(o.fmt)?.95:1.3);c.save();c.shadowColor='rgba(0,0,0,.28)';c.shadowBlur=14;c.shadowOffsetY=6;drawSticker(c,o.sticker,sx,sy,sz);c.restore()}
  if(o.tpl!=='polaroid'&&o.tpl!=='lareira')snowDots(c,W,H,o.tpl==='aurora'?30:16,77,.5,2.6);
  c.restore();
}
function current(){return{tpl:st.tpl,fmt:st.fmt,to:st.to.trim(),from:st.from.trim(),msg:fillMsg(st.msg),sticker:st.sticker}}
const fillMsg=m=>{const p=st.to.trim();return String(m||'Feliz Natal!').replace(/\{p\}[,]?\s*/g,s=>p?s.replace('{p}',p):'').replace(/^\s+/,'').replace(/^([a-zà-ú])/,x=>x.toUpperCase()).trim()||'Feliz Natal!'};
let seq=0,timer=0;
async function draw(){const my=++seq;await ensureFonts();if(my!==seq)return;const cv=$('#card-canvas');if(!cv)return;await render(cv,{...current(),w:FORMATS[st.fmt].w});
  const box=$('#mail-card');if(box)box.dataset.fmt=st.fmt}
const redraw=()=>{clearTimeout(timer);timer=setTimeout(draw,60)};

/* ------------------------------------------------------------ Miniaturas */
async function drawThumbs(){
  await ensureFonts();
  for(const t of TEMPLATES){const cv=$(`[data-thumb="${t.id}"]`);if(!cv)continue;await render(cv,{tpl:t.id,fmt:'paisagem',to:'',from:'',msg:'Que o seu Natal seja cheio de amor e luz.',sticker:'nenhum',w:420,h:236})}
}
function buildUI(){
  const grid=$('#tpl-grid');grid.innerHTML=TEMPLATES.map(t=>`<button type="button" class="tpl-card" role="radio" aria-checked="${t.id===st.tpl}" data-tpl="${t.id}"><canvas data-thumb="${t.id}" width="420" height="236" aria-hidden="true"></canvas><span class="tpl-name"><b>${esc(t.name)}</b><small>${esc(t.tag)}</small></span></button>`).join('');
  $('#fmt-seg').innerHTML=Object.entries(FORMATS).map(([k,f])=>`<button type="button" role="radio" aria-checked="${k===st.fmt}" data-fmt="${k}"><b>${f.label}</b><small>${f.hint}</small></button>`).join('');
  $('#cat-chips').innerHTML=Object.entries(CATS).map(([k,c])=>`<button type="button" class="chip" aria-pressed="${k===st.cat}" data-cat="${k}">${esc(c.n)}</button>`).join('');
  $('#stk-chips').innerHTML=STICKERS.map(([k,n])=>`<button type="button" class="chip" aria-pressed="${k===st.sticker}" data-stk="${k}">${esc(n)}</button>`).join('');
  const f=$('#card-form');f.to.value=st.to;f.from.value=st.from;f.msg.value=st.msg;count();
}
const count=()=>{const f=$('#card-form'),n=f.msg.value.length;$('#msg-count').textContent=`${n}/220`};
function setRadio(sel,attr,val){$$(sel).forEach(b=>b.setAttribute('aria-checked',String(b.dataset[attr]===val)))}
function suggest(shuffleCat=true){const list=CATS[st.cat].m;let i;do{i=Math.floor(Math.random()*list.length)}while(list.length>1&&list[i]===st.msg);st.msg=list[i];$('#card-form').msg.value=st.msg;count();save();redraw()}

/* ------------------------------------------------------------ Envio */
const slug=()=>norm(st.to||'royal').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')||'royal';
async function makeBlob(){await draw();return new Promise(ok=>$('#card-canvas').toBlob(ok,'image/png'))}
function celebrate(){
  const stage=$('#mail-stage');stage.classList.remove('sending');void stage.offsetWidth;stage.classList.add('sending');setTimeout(()=>stage.classList.remove('sending'),2200);
  if(window.confetti&&!R.reduce.matches){const d={colors:['#e0435a','#f2b544','#ffffff','#2f7a59'],ticks:180,gravity:.9,scalar:1};confetti({...d,particleCount:70,spread:80,origin:{x:.5,y:.62}});setTimeout(()=>confetti({...d,particleCount:40,angle:60,spread:60,origin:{x:0,y:.7}}),180);setTimeout(()=>confetti({...d,particleCount:40,angle:120,spread:60,origin:{x:1,y:.7}}),320)}
}
async function doDownload(){const b=await makeBlob();if(!b)return toast('Não deu para gerar a imagem','Tente de novo em instantes.');const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=`cartao-natal-royal-${slug()}.png`;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),5000);celebrate();toast('Cartão baixado!','Agora é só mandar no Discord, no Whats ou onde quiser.')}
async function doShare(){const b=await makeBlob();if(!b)return;const file=new File([b],`cartao-natal-royal-${slug()}.png`,{type:'image/png'});
  if(navigator.canShare&&navigator.canShare({files:[file]})){try{await navigator.share({files:[file],title:'Cartão de Natal da Família Royal',text:'Feliz Natal!'});celebrate();return}catch(e){if(e&&e.name==='AbortError')return}}
  toast('Compartilhar não funciona neste navegador','Use Baixar PNG ou Copiar imagem.')}
async function doCopyImage(){try{const b=await makeBlob();await navigator.clipboard.write([new ClipboardItem({'image/png':b})]);celebrate();toast('Imagem copiada!','No Discord, é só colar (Ctrl + V) na conversa.')}catch{toast('Não consegui copiar a imagem','Use Baixar PNG e anexe no Discord.')}}
async function doCopyText(){const t=`${st.to?`Para ${st.to}: `:''}${fillMsg(st.msg)}${st.from?`\n— ${st.from}`:''}`;try{await navigator.clipboard.writeText(t);toast('Mensagem copiada!','Cole onde quiser.')}catch{toast('Não consegui copiar','Selecione o texto manualmente.')}}

/* ------------------------------------------------------------ Ligações */
function bind(){
  const f=$('#card-form');
  f.addEventListener('submit',e=>e.preventDefault());
  f.addEventListener('input',e=>{if(e.target.name==='to')st.to=e.target.value;else if(e.target.name==='from')st.from=e.target.value;else if(e.target.name==='msg'){st.msg=e.target.value;count()}save();redraw()});
  $('#tpl-grid').addEventListener('click',e=>{const b=e.target.closest('[data-tpl]');if(!b)return;st.tpl=b.dataset.tpl;setRadio('#tpl-grid [data-tpl]','tpl',st.tpl);save();redraw()});
  $('#fmt-seg').addEventListener('click',e=>{const b=e.target.closest('[data-fmt]');if(!b)return;st.fmt=b.dataset.fmt;setRadio('#fmt-seg [data-fmt]','fmt',st.fmt);save();redraw()});
  $('#cat-chips').addEventListener('click',e=>{const b=e.target.closest('[data-cat]');if(!b)return;st.cat=b.dataset.cat;$$('#cat-chips .chip').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));suggest()});
  $('#stk-chips').addEventListener('click',e=>{const b=e.target.closest('[data-stk]');if(!b)return;st.sticker=b.dataset.stk;$$('#stk-chips .chip').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));save();redraw()});
  $('#card-suggest').addEventListener('click',()=>suggest());
  $('#card-download').addEventListener('click',doDownload);
  $('#card-share').addEventListener('click',doShare);
  $('#card-copy-img').addEventListener('click',doCopyImage);
  $('#card-copy').addEventListener('click',doCopyText);
  R.onRoute(g=>{if(g==='cartoes'){loadSend(true);if(R.cardTo){st.to=R.cardTo;f.to.value=st.to;R.cardTo=null;save()}draw();if(!bind.thumbs){bind.thumbs=true;drawThumbs()}}});
}

/* ------------------------------------------------------------ Envio pelo Discord */
const send={mode:'canal',to:null,anon:false,busy:false,cfg:null,timer:0,seq:0};
const sset=(t,k='')=>{const e=$('#send-status');e.textContent=t;e.dataset.k=k};
function sLabel(){
  const dm=send.mode==='dm';
  $('#send-go-label').textContent=dm?(send.to?`Mandar na DM de ${send.to.nome}`:'Escolha quem recebe'):(send.to?`Postar no canal e marcar ${send.to.nome}`:'Postar no canal');
  $('#send-q-label').firstChild.textContent=dm?'Para quem? ':'Marcar alguém ';
  const sm=$('#send-q-label small');if(sm)sm.hidden=dm;
  $('#send-go').disabled=send.busy||!send.cfg||send.cfg.bloqueado||(dm&&!send.to)||(!dm&&!send.cfg.canal);
}
function pick(m){send.to=m;$('#send-picked').hidden=false;$('#send-pic').src=m.avatar;$('#send-pname').textContent=m.nome;$('#send-q').value='';closeRes();
  const f=$('#card-form');if(f&&!f.to.value){f.to.value=m.nome.slice(0,28);st.to=f.to.value;save();redraw()}sLabel()}
function closeRes(){const r=$('#send-results');r.hidden=true;r.innerHTML='';$('#send-q').setAttribute('aria-expanded','false')}
async function search(q){
  const id=++send.seq;
  try{const d=await R.api('/api/cartinhas/membros?q='+encodeURIComponent(q));if(id!==send.seq)return;
    const r=$('#send-results');
    if(!d.membros.length){r.innerHTML='<li class="none">Ninguém encontrado</li>'}
    else r.innerHTML=d.membros.map(m=>{const off=send.mode==='dm'&&!m.dm;return `<li role="option" ${off?'aria-disabled="true" class="off"':''}><button type="button" ${off?'disabled':''} data-id="${esc(m.id)}"><img alt="" src="${esc(m.avatar)}"/><span><b>${esc(m.nome)}</b><small>${off?'não aceita DM':'@'+esc(m.usuario)}</small></span></button></li>`}).join('');
    r._data=d.membros;r.hidden=false;$('#send-q').setAttribute('aria-expanded','true')}
  catch(e){if(id===send.seq)sset(e.message,'err')}
}
async function toDataUrl(){
  await draw();const cv=$('#card-canvas');
  const blob=await new Promise(ok=>cv.toBlob(ok,'image/png'));
  if(blob&&blob.size<5.2*1024*1024)return await new Promise((ok,no)=>{const fr=new FileReader();fr.onload=()=>ok(fr.result);fr.onerror=no;fr.readAsDataURL(blob)});
  return cv.toDataURL('image/jpeg',.9);
}
async function sendCard(){
  if(send.busy)return;const dm=send.mode==='dm';
  const msg=fillMsg(st.msg).trim();
  if(msg.length<2){sset('Escreva a mensagem da cartinha antes de enviar.','err');$('#card-form').msg.focus();return}
  if(dm&&!send.to){sset('Escolha quem vai receber.','err');return}
  send.busy=true;sLabel();sset('Embrulhando a cartinha…','');$('#send-go').classList.add('is-busy');
  try{
    const imagem=await toDataUrl();
    const body={modo:send.mode,mensagem:(st.to?`Para ${st.to}: `:'')+msg,assinatura:st.from||'',anonima:send.anon,para:send.to?send.to.id:null,imagem};
    const d=await R.api('/api/cartinhas/enviar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    celebrate();
    sset(d.modo==='dm'?`Cartinha entregue na DM de ${d.para}! 💌`:`Cartinha postada em #${d.canal}${d.para?` e ${d.para} foi marcado(a)`:''}! 💌`,'ok');
    toast('Cartinha enviada!',d.modo==='dm'?'Ela já está na caixa de entrada.':'Já está no canal da Família.');
    if(d.link){const a=document.createElement('a');a.href=d.link;a.target='_blank';a.rel='noopener noreferrer';a.textContent=' Abrir no Discord ↗';$('#send-status').append(a)}
    loadSend(true);
  }catch(e){sset(e.message||'Não foi possível enviar agora.','err')}
  finally{send.busy=false;$('#send-go').classList.remove('is-busy');sLabel()}
}
async function loadSend(quiet){
  if(R.preview){$('#send-main').hidden=true;$('#send-login').hidden=false;$('#send-login').innerHTML='<p>O envio pelo Discord funciona no site oficial (aqui é só uma prévia).</p>';return}
  try{
    send.cfg=await R.api('/api/cartinhas/config');$('#send-login').hidden=true;$('#send-main').hidden=false;
    $('#send-chan-name').textContent=send.cfg.canal?'#'+send.cfg.canal_nome:'canal ainda não configurado';
    $('#send-pref').checked=send.cfg.receber_dm;
    $('#send-left').textContent=send.cfg.bloqueado?'Seu envio está suspenso pela equipe.':`Você ainda pode enviar ${send.cfg.restantes_hora} cartinha${send.cfg.restantes_hora===1?'':'s'} nesta hora.`;
    sLabel();
  }catch(e){
    if(/login|sess|entre/i.test(e.message)){$('#send-main').hidden=true;$('#send-login').hidden=false}
    else if(!quiet){$('#send-main').hidden=true;$('#send-login').hidden=false;$('#send-login').innerHTML=`<p>Não consegui falar com o Discord agora: ${esc(e.message)}</p>`}
  }
}
function bindSend(){
  $('#send-mode').addEventListener('click',e=>{const b=e.target.closest('[data-mode]');if(!b)return;send.mode=b.dataset.mode;$$('#send-mode [data-mode]').forEach(x=>x.setAttribute('aria-checked',String(x===b)));closeRes();sset('');sLabel()});
  $('#send-q').addEventListener('input',e=>{clearTimeout(send.timer);const q=e.target.value.trim();if(q.length<2){closeRes();return}send.timer=setTimeout(()=>search(q),260)});
  $('#send-q').addEventListener('keydown',e=>{if(e.key==='Escape')closeRes()});
  $('#send-results').addEventListener('click',e=>{const b=e.target.closest('button[data-id]');if(!b)return;const m=$('#send-results')._data.find(x=>x.id===b.dataset.id);if(m)pick(m)});
  document.addEventListener('click',e=>{if(!e.target.closest('.send-search'))closeRes()});
  $('#send-clear').addEventListener('click',()=>{send.to=null;$('#send-picked').hidden=true;sLabel()});
  $('#send-anon').addEventListener('change',e=>{send.anon=e.target.checked});
  $('#send-pref').addEventListener('change',async e=>{const v=e.target.checked;try{await R.api('/api/cartinhas/preferencia',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({receber_dm:v})});toast(v?'Você receberá cartinhas por DM':'Cartinhas por DM desativadas',v?'':'Elas só chegam no canal.')}catch(err){e.target.checked=!v;toast('Não foi possível salvar',err.message)}});
  $('#send-go').addEventListener('click',sendCard);
}
buildUI();bind();bindSend();
if(R.group==='cartoes'){loadSend(true);draw();bind.thumbs=true;drawThumbs()}
if(!('share' in navigator)||!navigator.canShare)$('#card-share')?.setAttribute('hidden','');
if(!window.ClipboardItem)$('#card-copy-img')?.setAttribute('hidden','');
R.cards={draw,render,TEMPLATES,suggest};
})();
