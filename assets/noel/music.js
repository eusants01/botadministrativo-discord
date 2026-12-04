/* Família Royal · Rádio Royal v3
   Trilhas originais de Natal, sintetizadas em tempo real (Web Audio), agora num
   clima mais suave, aconchegante e lo-fi para acompanhar a navegação pelo portal:
   acordes macios, guizos, pianos/bells leves e texturas acolhedoras. Nenhuma melodia protegida:
   as faixas 1, 2, 3 e 5 são composições próprias; a 4 é "Noite Feliz" (domínio público). */
(()=>{'use strict';
const R=window.RoyalNoel;if(!R)return;
const $=s=>document.querySelector(s);
const SEMI={C:0,D:2,E:4,F:5,G:7,A:9,B:11};
const midi=n=>{const m=/^([A-G])([#b]?)(\d)$/.exec(n);if(!m)return null;return 12*(+m[3]+1)+SEMI[m[1]]+(m[2]==='#'?1:m[2]==='b'?-1:0)};
const hz=m=>440*Math.pow(2,(m-69)/12);
const nf=n=>{const m=midi(n);return m==null?null:hz(m)};
const QUAL={M:[0,4,7],m:[0,3,7]};

/* melodia: "Nota duração" em semicolcheias; "- n" = pausa */
const parse=(str)=>{const ev=[];let t=0;for(const tok of str.trim().split(/\s*,\s*/)){const [n,d]=tok.trim().split(/\s+/);const len=+d;if(n!=='-')ev.push({t,len,m:midi(n)});t+=len}return{ev,total:t}};

const TRACKS=[
 {n:'Noite na Varanda',by:'Christmas lo-fi suave para navegar no portal',bpm:90,spb:16,lead:'bell',
  chords:[['C3','M'],['G2','M'],['A2','m'],['F2','M'],['C3','M'],['G2','M'],['F2','M'],['G2','M']],
  mel:'E5 4,G5 2,E5 2,C5 4,D5 2,E5 2, D5 4,B4 2,D5 2,G5 6,- 2, C5 4,E5 2,A5 2,G5 4,E5 4, A5 4,G5 2,F5 2,E5 4,C5 4, E5 4,G5 2,E5 2,C6 6,B5 2, A5 4,G5 2,D5 2,B5 8, A5 4,C6 4,A5 2,F5 2,G5 4, D5 4,G5 4,B5 4,D6 4',
  arp:[0,1,2,3,2,1,2,3,0,1,2,3,2,1,2,3],kick:'x...x...x...x...',snare:'....x.......x...',hat:'..x...x...x...x.',jingle:'x.x.x.x.x.x.x.xx',bass:'x.....x.x.....x.',arpVoice:'pluck',pad:true},
 {n:'Cartinha ao Anoitecer',by:'Batida lo-fi leve com clima acolhedor',bpm:98,spb:16,lead:'pluck',
  chords:[['A2','m'],['F2','M'],['C3','M'],['G2','M'],['A2','m'],['F2','M'],['E2','M'],['E2','M']],
  mel:'A4 2,C5 2,E5 4,A5 4,G5 2,E5 2, F5 4,E5 2,C5 2,A4 4,C5 4, E5 2,G5 2,C6 4,B5 2,G5 2,E5 4, D5 4,G5 4,B5 4,A5 2,G5 2, A5 4,C6 4,B5 2,A5 2,E5 4, A5 2,C6 2,F6 4,E6 2,C6 2,A5 4, E5 2,G#5 2,B5 4,E6 4,D6 2,B5 2, G#5 4,B5 4,E6 8',
  arp:[0,2,1,2,0,2,1,2,0,2,1,2,0,2,1,3],kick:'x..xx...x..xx...',snare:'....x.......x..x',hat:'x.x.x.x.x.x.x.x.',jingle:'..x...x...x...x.',bass:'xxx.xxx.xxx.xxx.',arpVoice:'pluck',pad:true,drive:false},
 {n:'Café com Neve',by:'Lo-fi natalino para leitura e descanso',bpm:92,spb:16,lead:'pluck',
  chords:[['G2','M'],['D3','M'],['E2','m'],['C3','M'],['G2','M'],['D3','M'],['C3','M'],['D3','M']],
  mel:'G5 2,B5 2,D6 4,B5 2,G5 2,B5 4, A5 4,F#5 2,A5 2,D6 8, E5 2,G5 2,B5 4,G5 2,E5 2,G5 4, E5 4,G5 4,C6 4,B5 2,G5 2, D6 4,B5 2,G5 2,B5 4,D6 4, C6 2,A5 2,F#5 4,A5 4,C6 4, C6 4,B5 2,A5 2,G5 4,E5 4, F#5 4,A5 4,D6 8',
  arp:[0,1,2,1,0,1,2,1,0,1,2,1,0,1,2,3],kick:'x...x...x...x.x.',snare:'....x.......x...',hat:'x.x.x.x.x.x.x.x.',jingle:'xxxxxxxxxxxxxxxx',bass:'x.x.x.x.x.x.x.x.',arpVoice:'bell',pad:true},
 {n:'Noite Feliz (versão Royal lo-fi)',by:'Clássico em versão delicada e relaxante',bpm:78,spb:12,lead:'bell',
  chords:[['C3','M'],['C3','M'],['G2','M'],['C3','M'],['F2','M'],['C3','M'],['F2','M'],['C3','M'],['G2','M'],['C3','M'],['G2','M'],['C3','M']],
  mel:'G4 3,A4 1,G4 2,E4 6, G4 3,A4 1,G4 2,E4 6, D5 4,D5 2,B4 6, C5 4,C5 2,G4 6, A4 4,A4 2,C5 3,B4 1,A4 2, G4 3,A4 1,G4 2,E4 6, A4 4,A4 2,C5 3,B4 1,A4 2, G4 3,A4 1,G4 2,E4 6, D5 4,D5 2,F5 3,D5 1,B4 2, C5 6,E5 6, C5 3,G4 1,E4 2,G4 3,F4 1,D4 2, C4 12',
  arp:[0,null,1,null,2,null,1,null,2,null,1,null],kick:'x.....x.....',snare:'............',hat:'............',jingle:'..x...x...x.',bass:'x.....x.....',arpVoice:'bell',pad:true,soft:true},
 {n:'Luzes da Madrugada',by:'Encerramento lo-fi com brilho de Natal',bpm:104,spb:16,lead:'pluck',
  chords:[['D3','m'],['A#2','M'],['F2','M'],['C3','M'],['D3','m'],['A#2','M'],['A2','M'],['A2','M']],
  mel:'D5 2,F5 2,A5 2,F5 2,D6 4,A5 2,F5 2, A#5 2,D6 2,F6 2,D6 2,A#5 4,F5 4, A5 2,C6 2,F6 2,C6 2,A5 4,C6 4, G5 2,C6 2,E6 2,C6 2,G6 4,E6 4, F6 4,D6 2,A5 2,D6 4,F6 4, D6 4,A#5 2,F5 2,A#5 4,D6 4, C#6 2,E6 2,A6 4,G6 2,E6 2,C#6 4, E6 4,C#6 4,A5 8',
  arp:[0,1,2,3,0,1,2,3,0,1,2,3,0,1,2,3],kick:'x.x.x.x.x.x.x.xx',snare:'....x.......x.x.',hat:'xxxxxxxxxxxxxxxx',jingle:'..x...x...x...x.',bass:'xxxxxxxxxxxxxxxx',arpVoice:'pluck',pad:true,drive:false}
];
TRACKS.forEach(t=>{const p=parse(t.mel);t.ev=p.ev;t.total=p.total;t.bars=t.chords.length;t.stepsTotal=t.bars*t.spb});

/* ------------------------------------------------------------ Motor */
function makeEngine(ctx,out){
  const noise=ctx.createBuffer(1,ctx.sampleRate,ctx.sampleRate),nd=noise.getChannelData(0);for(let i=0;i<nd.length;i++)nd[i]=Math.random()*2-1;
  const bus=ctx.createGain();bus.gain.value=.68;
  const comp=ctx.createDynamicsCompressor();comp.threshold.value=-16;comp.knee.value=18;comp.ratio.value=4;comp.attack.value=.004;comp.release.value=.2;
  const verb=ctx.createConvolver(),vl=ctx.sampleRate*1.8|0,ib=ctx.createBuffer(2,vl,ctx.sampleRate);
  for(let c=0;c<2;c++){const d=ib.getChannelData(c);for(let i=0;i<vl;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/vl,2.6)}
  verb.buffer=ib;const wet=ctx.createGain();wet.gain.value=.2;
  bus.connect(comp);bus.connect(verb);verb.connect(wet);wet.connect(comp);comp.connect(out);
  const g0=(t,peak,a,dur,tail)=>{const g=ctx.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(peak,t+a);g.gain.exponentialRampToValueAtTime(.0008,t+Math.max(a+.02,dur+tail));return g};
  const osc=(type,f,t,end,det=0)=>{const o=ctx.createOscillator();o.type=type;o.frequency.value=Math.min(f,9000);o.detune.value=det;o.start(t);o.stop(end);return o};
  const V={
    bell(f,t,dur,v){const e=t+Math.max(.5,dur*1.6)+.1,g=g0(t,v,.008,Math.max(.4,dur*1.5),.1);osc('sine',f,t,e).connect(g);const h=ctx.createGain();h.gain.value=.3;osc('triangle',f*2,t,e).connect(h).connect(g);const k=ctx.createGain();k.gain.value=.08;osc('sine',f*5.4,t,t+.25).connect(k).connect(g);g.connect(bus)},
    saw(f,t,dur,v){const e=t+dur+.2,g=ctx.createGain(),fl=ctx.createBiquadFilter();fl.type='lowpass';fl.frequency.setValueAtTime(900,t);fl.frequency.linearRampToValueAtTime(3200,t+.05);fl.frequency.exponentialRampToValueAtTime(1500,t+dur);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.012);g.gain.setValueAtTime(v*.8,t+Math.max(.02,dur-.03));g.gain.exponentialRampToValueAtTime(.0008,e);osc('sawtooth',f,t,e,-8).connect(fl);osc('sawtooth',f,t,e,8).connect(fl);osc('square',f/2,t,e).connect(fl);fl.connect(g).connect(bus)},
    pluck(f,t,dur,v){const e=t+.5,g=g0(t,v,.004,.18,.12),fl=ctx.createBiquadFilter();fl.type='lowpass';fl.frequency.setValueAtTime(4200,t);fl.frequency.exponentialRampToValueAtTime(600,t+.2);osc('square',f,t,e).connect(fl);osc('triangle',f,t,e).connect(fl);fl.connect(g).connect(bus)},
    bass(f,t,dur,v){const e=t+dur+.12,g=ctx.createGain(),fl=ctx.createBiquadFilter();fl.type='lowpass';fl.frequency.value=520;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.008);g.gain.exponentialRampToValueAtTime(.0008,e);osc('sawtooth',f,t,e).connect(fl);osc('sine',f/2,t,e).connect(fl);fl.connect(g).connect(bus)},
    pad(freqs,t,dur,v){const e=t+dur+.9,fl=ctx.createBiquadFilter();fl.type='lowpass';fl.frequency.value=1500;const g=ctx.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+Math.min(.5,dur*.4));g.gain.setValueAtTime(v,t+dur);g.gain.linearRampToValueAtTime(0,e);for(const f of freqs){osc('sawtooth',f,t,e,-9).connect(fl);osc('triangle',f,t,e,9).connect(fl)}fl.connect(g).connect(bus)},
    kick(t,v=.9){const o=ctx.createOscillator(),g=ctx.createGain();o.frequency.setValueAtTime(150,t);o.frequency.exponentialRampToValueAtTime(42,t+.13);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+.25);o.connect(g).connect(bus);o.start(t);o.stop(t+.27)},
    snare(t,v=.5){const s=ctx.createBufferSource();s.buffer=noise;const fl=ctx.createBiquadFilter();fl.type='bandpass';fl.frequency.value=1900;fl.Q.value=.7;const g=ctx.createGain();g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+.17);s.connect(fl).connect(g).connect(bus);s.start(t,Math.random()*.5);s.stop(t+.2);const o=osc('triangle',190,t,t+.1),g2=ctx.createGain();g2.gain.setValueAtTime(v*.5,t);g2.gain.exponentialRampToValueAtTime(.001,t+.09);o.connect(g2).connect(bus)},
    hat(t,v=.16,open=false){const s=ctx.createBufferSource();s.buffer=noise;const fl=ctx.createBiquadFilter();fl.type='highpass';fl.frequency.value=7500;const g=ctx.createGain();g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+(open?.16:.045));s.connect(fl).connect(g).connect(bus);s.start(t,Math.random()*.5);s.stop(t+.2)},
    jingle(t,v=.12){const s=ctx.createBufferSource();s.buffer=noise;const fl=ctx.createBiquadFilter();fl.type='bandpass';fl.frequency.value=6200;fl.Q.value=4;const g=ctx.createGain();g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+.11);s.connect(fl).connect(g).connect(bus);s.start(t,Math.random()*.5);s.stop(t+.15);for(const f of [5200,6900,8200]){const o=osc('sine',f,t,t+.18),gg=ctx.createGain();gg.gain.setValueAtTime(v*.35,t);gg.gain.exponentialRampToValueAtTime(.001,t+.16);o.connect(gg).connect(bus)}}
  };
  const st={tr:null,step:0,next:0,pass:0,lead:new Map()};
  function load(tr){st.tr=tr;st.step=0;st.pass=0;st.lead=new Map();for(const e of tr.ev){if(!st.lead.has(e.t))st.lead.set(e.t,[]);st.lead.get(e.t).push(e)}}
  const chordAt=(tr,step)=>{const bar=Math.floor(step/tr.spb)%tr.bars,[r,q]=tr.chords[bar],base=midi(r.replace('#','#')),notes=QUAL[q].map(x=>base+x);return{root:base,notes}};
  function schedStep(t,sd){
    const tr=st.tr,i=st.step,pos=i%tr.spb,bar=Math.floor(i/tr.spb),{root,notes}=chordAt(tr,i),second=st.pass>0,soft=tr.soft,sx=(s,k)=>s[k]==='x';
    const lv=tr.lead==='saw'?.17:tr.lead==='pluck'?.2:.2;
    const evs=st.lead.get(i);
    if(evs)for(const e of evs){const f=hz(e.m),d=e.len*sd;V[tr.lead](f,t,d,second&&tr.lead!=='bell'?lv*1.1:lv);if(second&&!soft)V[tr.lead==='saw'?'bell':'pluck'](f*2,t,d,lv*.35);if(tr.lead==='bell'&&!soft)V.bell(f/2,t,d,.05)}
    // arpejo
    const a=tr.arp[pos];if(a!=null){const tone=[notes[0]+12,notes[1]+12,notes[2]+12,notes[0]+24][a%4];V[tr.arpVoice](hz(tone),t,sd,soft?.07:tr.drive?.07:.09)}
    // baixo
    if(sx(tr.bass,pos)){const oct=tr.drive&&pos%4===2?24:12;V.bass(hz(root+(tr.drive&&pos%4===2?12:0)-(root>50?12:0)+(root>50?0:0)),t,sd*1.6,soft?.18:.3)}
    // pad (no início de cada compasso)
    if(tr.pad&&pos===0)V.pad(notes.map(n=>hz(n+12)),t,tr.spb*sd,second?.05:.035);
    // bateria
    if(sx(tr.kick,pos))V.kick(t,soft?.5:.85);
    if(sx(tr.snare,pos))V.snare(t,soft?.2:.5);
    if(sx(tr.hat,pos))V.hat(t,tr.drive?.14:.11,pos%8===6);
    else if(second&&!soft&&pos%2===1)V.hat(t,.05);
    if(sx(tr.jingle,pos))V.jingle(t,soft?.05:pos%4===0?.12:.07);
    // virada no fim do compasso 8
    if(bar===tr.bars-1&&pos===tr.spb-1&&!soft){V.snare(t,.35);V.jingle(t,.2)}
  }
  return{
    load,state:st,
    schedule(until,startAt){
      if(!st.next)st.next=startAt||ctx.currentTime+.08;
      const sd=60/st.tr.bpm/4;
      while(st.next<until){schedStep(st.next,sd);st.next+=sd;st.step++;if(st.step>=st.tr.stepsTotal){st.step=0;st.pass++;if(st.pass>=2&&api.onEnd){st.pass=0;api.onEnd()}}}
    }
  };
}

/* ------------------------------------------------------------ Controle (rádio) */
const api={on:false,idx:Math.floor(Math.random()*TRACKS.length),TRACKS,_engine:null,onEnd:null};
let ctx=null,master=null,timer=0,engine=null;
function label(){const t=TRACKS[api.idx];const el=$('#radio-song');if(el)el.textContent=`♫ ${t.n}`;api.current=t}
function ui(){R.radioUi?.()}
function begin(){
  if(!ctx)ctx=new (window.AudioContext||window.webkitAudioContext)();
  ctx.resume?.();
  master=ctx.createGain();master.gain.value=0;master.connect(ctx.destination);master.gain.setTargetAtTime(.85,ctx.currentTime,.25);
  engine=makeEngine(ctx,master);api._engine=engine;engine.load(TRACKS[api.idx]);engine.state.next=0;label();
  api.onEnd=()=>{api.idx=(api.idx+1)%TRACKS.length;engine.load(TRACKS[api.idx]);label()};
  const tick=()=>engine.schedule(ctx.currentTime+.18);
  tick();clearInterval(timer);timer=setInterval(tick,30);
}
api.start=()=>{try{begin();api.on=true;ui()}catch(e){console.error(e);R.toast('Rádio indisponível','Seu navegador não liberou o áudio.')}};
api.stop=()=>{api.on=false;clearInterval(timer);if(master){const m=master,c=ctx;m.gain.cancelScheduledValues(c.currentTime);m.gain.setTargetAtTime(0,c.currentTime,.06);setTimeout(()=>{try{m.disconnect()}catch{}},500)}ui()};
api.next=()=>{if(!api.on)return;api.idx=(api.idx+1)%TRACKS.length;api.stop();setTimeout(api.start,140)};
api.toggle=()=>api.on?api.stop():api.start();
// pausa ao esconder a aba para não acumular agendamentos
document.addEventListener('visibilitychange',()=>{if(!ctx||!api.on)return;if(document.hidden)ctx.suspend?.();else{ctx.resume?.();if(engine)engine.state.next=Math.max(engine.state.next,ctx.currentTime+.05)}});
// render offline (usado em testes)
api._render=async(i,seconds=20)=>{const sr=22050,oc=new OfflineAudioContext(2,sr*seconds,sr),out=oc.createGain();out.connect(oc.destination);const e=makeEngine(oc,out);e.load(TRACKS[i]);e.state.next=0;e.schedule(seconds,.01);const buf=await oc.startRendering();const d=buf.getChannelData(0);let sum=0,peak=0,nan=0;for(let k=0;k<d.length;k++){const v=d[k];if(v!==v)nan++;sum+=v*v;if(Math.abs(v)>peak)peak=Math.abs(v)}return{rms:Math.sqrt(sum/d.length),peak,nan,samples:d.length}};
R.radio=api;
})();
