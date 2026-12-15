"""Página do ARA 670: uma TV antiga de tubo com antena de coelho.

A tela chuviscada mostra o sinal (série diária e sentimento), os botões
giratórios trocam de "canal" (fonte), e embaixo da TV fica a fita de
alertas. Nada de painel genérico.
"""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 670 · Monitor de Menções</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:Georgia,'Times New Roman',serif;color:#e8e4d8;
background:#23232b;background-image:radial-gradient(circle at 50% 30%,#33333f,#1c1c22 75%)}
.sala{max-width:940px;margin:0 auto;padding:10px 14px 48px}
.antena{position:relative;height:110px}
.antena i{position:absolute;bottom:0;left:50%;width:5px;height:130px;background:#c0c0c8;border-radius:3px;transform-origin:bottom}
.antena i:first-child{transform:rotate(-38deg)}.antena i:last-child{transform:rotate(42deg)}
.antena i::after{content:"";position:absolute;top:-14px;left:-5px;width:15px;height:15px;border-radius:50%;background:#d64541}
.tv{background:linear-gradient(180deg,#7a5636,#5f4023);border:6px solid #4a3220;border-radius:28px;
padding:22px;display:grid;grid-template-columns:1fr 92px;gap:18px;box-shadow:0 22px 44px rgba(0,0,0,.6)}
@media(max-width:640px){.tv{grid-template-columns:1fr}}
.tela{background:#16241b;border-radius:44px;padding:26px 30px;position:relative;overflow:hidden;
box-shadow:inset 0 0 60px rgba(0,0,0,.75),inset 0 0 0 4px #0d1710;min-height:330px}
.tela::after{content:"";position:absolute;inset:0;pointer-events:none;opacity:.16;
background-image:repeating-conic-gradient(#cfe8c8 0 .00012turn,transparent .00012turn .00024turn);
animation:chuvisco .35s steps(3) infinite}
@keyframes chuvisco{0%{transform:translate(0,0)}33%{transform:translate(-6px,3px)}66%{transform:translate(5px,-4px)}100%{transform:translate(0,0)}}
.tela small{letter-spacing:.3em;text-transform:uppercase;color:#7fae8a;font-size:10.5px}
.tela h1{margin:4px 0 2px;color:#cfe8c8;font-size:clamp(25px,4.5vw,38px);text-shadow:0 0 12px rgba(127,201,127,.55)}
.tela p{margin:2px 0 14px;color:#9fb8a4;font-style:italic}
.sinal{display:flex;align-items:flex-end;gap:8px;height:120px;border-bottom:2px solid #3a5a44;padding:0 4px}
.sinal div{flex:1;background:#7fc97f;border-radius:4px 4px 0 0;position:relative;min-height:5px}
.sinal div.pico{background:#d64541;box-shadow:0 0 16px rgba(214,69,65,.8)}
.sinal span{position:absolute;bottom:-24px;left:50%;transform:translateX(-50%);font-size:11.5px;color:#9fb8a4;white-space:nowrap}
.legenda{margin-top:32px;color:#cfe8c8;font-size:15.5px}
.legenda b.pos{color:#7fc97f}.legenda b.neg{color:#ff8a80}.legenda b.neu{color:#d8d8c8}
.termos{margin-top:10px;color:#9fb8a4;font-size:14px}
.painel{display:flex;flex-direction:column;align-items:center;gap:16px;padding-top:8px}
.botao{width:64px;height:64px;border-radius:50%;background:radial-gradient(circle at 38% 32%,#5a4630,#33241a);
border:4px solid #c9a227;cursor:pointer;position:relative;box-shadow:0 6px 12px rgba(0,0,0,.5)}
.botao::after{content:"";position:absolute;top:5px;left:50%;width:5px;height:22px;background:#c9a227;transform:translateX(-50%);border-radius:3px}
.botao:active{transform:rotate(24deg)}
.rotulo{font-size:11.5px;letter-spacing:.18em;text-transform:uppercase;color:#e8dcc0;text-align:center;margin-top:-8px}
.altofalante{width:64px;height:84px;background:#4a3220;border-radius:8px;
background-image:repeating-linear-gradient(0deg,#2e1c0e 0 4px,transparent 4px 11px)}
.led{width:14px;height:14px;border-radius:50%;background:#7fc97f;box-shadow:0 0 12px #7fc97f}
.pezinhos{display:flex;justify-content:space-between;padding:0 70px}
.pezinhos i{width:16px;height:34px;background:#3d2a18;transform:skewX(-12deg)}
.pezinhos i:last-child{transform:skewX(12deg)}
.fita{margin-top:8px;background:#3a2c1c;border:4px solid #4a3220;border-radius:12px;padding:16px 20px}
.fita h2{margin:0 0 8px;font-size:18px;color:#ffd95e}
.fita div{padding:4px 0;border-bottom:1px dotted #6b543a}
.mesa{margin-top:18px;background:#2e2e38;border:3px solid #454552;border-radius:12px;padding:16px 20px}
.mesa h2{margin-top:0;font-size:18px}
textarea{width:100%;min-height:120px;font-family:ui-monospace,monospace;font-size:12.5px;
background:#17171e;color:#cfe8c8;border:1px solid #454552;border-radius:6px;padding:10px}
button{font-family:inherit;font-size:15.5px;background:#c9a227;color:#3d2c05;border:2px solid #8a6a10;
border-radius:8px;padding:8px 18px;cursor:pointer;margin-top:10px;font-weight:700}
.canais{margin-top:12px;color:#cfe8c8;font-size:14.5px}
.canais span{display:inline-block;border:1px solid #3a5a44;border-radius:20px;padding:3px 12px;margin:3px 4px 3px 0}
.rodape{text-align:center;color:#8a8a98;margin-top:20px;font-size:13.5px;font-style:italic}
</style></head><body><div class="sala">
<div class="antena"><i></i><i></i></div>
<div class="tv">
<section class="tela"><small>família ARA 6xx · automação &amp; integrações</small>
<h1>Monitor de Menções</h1>
<p id="subtitulo">sintonizando…</p>
<div class="sinal" id="sinal"></div>
<p class="legenda" id="legenda"></p>
<p class="termos" id="termos"></p>
<div class="canais" id="canais"></div></section>
<aside class="painel">
<div class="botao" id="botao-canal" title="girar para trocar de canal (fonte)"></div>
<div class="rotulo" id="canal-atual">canal: todos</div>
<div class="botao" id="botao-volume" title="volume do sinal"></div>
<div class="rotulo">volume</div>
<div class="altofalante"></div><div class="led"></div></aside>
</div>
<div class="pezinhos"><i></i><i></i></div>

<section class="fita" id="alertas" hidden><h2>📼 Fita de alertas</h2><div id="alertas-lista"></div></section>

<section class="mesa"><h2>Mesa de importação</h2>
<p>Cole o JSON das menções exportadas por você (redes, notícias, fóruns).
Nada sai desta máquina e nenhuma rede é consultada. Sentimento por léxico é
termômetro, não verdade: ironia e contexto escapam.</p>
<textarea id="entrada" spellcheck="false"></textarea>
<button id="sintonizar">Sintonizar</button>
<span id="erro" style="color:#ff8a80;margin-left:10px"></span></section>

<p class="rodape">ARA 670 · servidor só em 127.0.0.1:6700 · gire o botão para trocar de canal (fonte)</p>
</div>
<script>
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let rel=null,canal=0;
function mostrar(r){rel=r;canal=0;desenhar();
 $('alertas').hidden=r.alertas.length===0;
 $('alertas-lista').innerHTML=r.alertas.map(a=>'<div>⚠ <b>'+esc(a.tipo)+'</b>'+(a.data?' · '+esc(a.data):'')+(a.fonte?' · '+esc(a.fonte):'')+' — '+esc(a.detalhe)+'</div>').join('');}
function desenhar(){
 const fontes=['todos',...rel.por_fonte.map(f=>f.fonte)];
 const atual=fontes[canal%fontes.length];
 $('canal-atual').textContent='canal: '+atual;
 const mencoes=atual==='todos'?rel.mencoes:rel.mencoes.filter(m=>m.fonte===atual);
 const porDia={};mencoes.forEach(m=>porDia[m.data]=(porDia[m.data]||0)+1);
 const dias=Object.keys(porDia).sort(),maior=Math.max(...dias.map(d=>porDia[d]),1);
 const picos=new Set(rel.picos.map(p=>p.data));
 $('sinal').innerHTML=dias.map(d=>'<div class="'+(picos.has(d)&&atual==='todos'?'pico':'')+'" style="height:'+Math.max(6,porDia[d]/maior*100)+'%" title="'+d+': '+porDia[d]+'"><span>'+d.slice(8,10)+'/'+d.slice(5,7)+'</span></div>').join('');
 const s={positivo:0,neutro:0,negativo:0};mencoes.forEach(m=>s[m.sentimento]++);
 $('subtitulo').textContent=rel.marca+' vigiada em redes, notícias e fóruns · '+rel.periodo.de+' a '+rel.periodo.ate;
 $('legenda').innerHTML=mencoes.length+' menções neste canal · <b class="pos">'+s.positivo+' positivas</b> · <b class="neu">'+s.neutro+' neutras</b> · <b class="neg">'+s.negativo+' negativas</b>'+(rel.picos.length?' · pico em '+rel.picos.map(p=>p.data).join(', '):'');
 $('termos').textContent=rel.termos_associados.length?'termos associados: '+rel.termos_associados.map(t=>t.termo+' ('+t.mencoes+')').join(' · '):'';
 $('canais').innerHTML=rel.por_fonte.map(f=>'<span>'+esc(f.fonte)+': '+f.total+'</span>').join('');}
$('botao-canal').onclick=()=>{if(rel){canal++;desenhar()}};
$('botao-volume').onclick=()=>{document.querySelector('.tela').style.filter='brightness(1.15)';
 setTimeout(()=>document.querySelector('.tela').style.filter='',350)};
fetch('/api/demo').then(r=>r.json()).then(r=>{mostrar(r);
 $('entrada').value=JSON.stringify({marca:'Sua Marca',mencoes:[
  {fonte:'rede social',autor:'@alguem',data:'2026-12-14',texto:'Sua Marca excelente, recomendo!',alcance:500},
  {fonte:'fórum',autor:'outro',data:'2026-12-14',texto:'Problema e demora na Sua Marca.',alcance:200}]},null,2);});
$('sintonizar').onclick=async()=>{$('erro').textContent='';
 try{const r=await fetch('/api/analisar',{method:'POST',headers:{'Content-Type':'application/json'},body:$('entrada').value});
 const j=await r.json();if(!r.ok)throw new Error(j.erro||r.status);mostrar(j);}
 catch(e){$('erro').textContent='erro: '+e.message}};
</script></body></html>
"""
