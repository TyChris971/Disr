import re,sys
src=open(sys.argv[1]).read()
tpl=src[src.index('</helmet>')+9:src.index('</x-dc>')].strip()
js=re.search(r'data-dc-script[^>]*>(.*?)</script>',src,re.S).group(1)
old='style="width:390px;height:844px;box-sizing:border-box;'
assert tpl.count(old)==1
tpl=tpl.replace(old,'id="root" style="width:100%;max-width:520px;margin:0 auto;height:100vh;height:100dvh;box-sizing:border-box;')
tpl=tpl.replace('onClick=','data-on-click=').replace('onChange=','data-on-change=')
tpl=re.sub(r'\s+hint-placeholder-(?:val|count)="[^"]*"','',tpl)
assert '</script' not in tpl
runtime=r"""
class DCLogic{constructor(p){this.props=p||{};}
 setState(s){Object.assign(this.state,s);App.render();}}
const App={
 get(ctx,path){return path.split('.').reduce((o,k)=>o==null?undefined:o[k],ctx);},
 hole(ctx,s){return s.replace(/\{\{\s*([\w.]+)\s*\}\}/g,(m,p)=>{const v=App.get(ctx,p);return v==null?'':String(v);});},
 whole(s){const m=/^\{\{\s*([\w.]+)\s*\}\}$/.exec(s.trim());return m?m[1]:null;},
 build(node,ctx,out){
  if(node.nodeType===3){out.push(document.createTextNode(App.hole(ctx,node.nodeValue)));return;}
  if(node.nodeType!==1)return;
  const tag=node.tagName.toLowerCase();
  if(tag==='sc-if'){if(App.get(ctx,App.whole(node.getAttribute('value'))))node.childNodes.forEach(c=>App.build(c,ctx,out));return;}
  if(tag==='sc-for'){const list=App.get(ctx,App.whole(node.getAttribute('list')))||[],as=node.getAttribute('as');
   list.forEach(it=>{const c2=Object.assign({},ctx,{[as]:it});node.childNodes.forEach(c=>App.build(c,c2,out));});return;}
  const svg=tag==='svg'||ctx.__svg;const el=svg?document.createElementNS('http://www.w3.org/2000/svg',node.tagName):document.createElement(tag);if(svg&&!ctx.__svg)ctx=Object.assign({},ctx,{__svg:true});
  for(const a of node.attributes){
   if(a.name==='data-on-click'){const f=App.get(ctx,App.whole(a.value));if(typeof f==='function')el.addEventListener('click',f);continue;}
   if(a.name==='data-on-change'){const f=App.get(ctx,App.whole(a.value));if(typeof f==='function')el.addEventListener('input',f);continue;}
   const p=App.whole(a.value);
   if(p){const v=App.get(ctx,p);if(v===false||v==null){if(a.name!=='aria-expanded')continue;}
    if(a.name==='value'){el.value=v==null?'':String(v);el.setAttribute('value',el.value);continue;}
    el.setAttribute(a.name,String(v));}
   else el.setAttribute(a.name,App.hole(ctx,a.value));}
  const kids=[];node.childNodes.forEach(c=>App.build(c,ctx,kids));kids.forEach(k=>el.appendChild(k));out.push(el);},
 render(){if(!App.c)return;
  const act=document.activeElement,id=act&&act.id,ss=act&&act.selectionStart,se=act&&act.selectionEnd;
  const scr=[...document.querySelectorAll('#root [data-scroll]')].map(e=>e.scrollTop);
  const out=[];App.tpl.content.childNodes.forEach(c=>App.build(c,App.c.renderVals(),out));
  App.host.replaceChildren(...out);
  App.host.querySelectorAll('#root > div, #root > div > div').forEach(e=>{if(getComputedStyle(e).overflowY==='auto')e.setAttribute('data-scroll','');});
  if(id){const n=document.getElementById(id);if(n){n.focus();try{n.setSelectionRange(ss,se);}catch(e){}}}
  if(App.c.componentDidUpdate&&App.ready)App.c.componentDidUpdate();},
 start(){App.tpl=document.getElementById('tpl');App.host=document.getElementById('app');
  App.c=new Component({});App.render();
  const oldStep=()=>App.c.state.step+'|'+App.c.state.tab+'|'+App.c.state.inOv;
  if(App.c.componentDidMount)App.c.componentDidMount();App.ready=true;App.render();}
};
"""
# remet le défilement en haut quand on change d'étape
html=f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Impôt 2026">
<meta name="theme-color" content="#F4F5F7">
<title>Calcul impôt sur le revenu 2026</title>
<style>
html,body{{margin:0;background:#F4F5F7;font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,system-ui,sans-serif;-webkit-text-size-adjust:100%}}
a{{color:#1D4ED8}}
button,input{{font-family:inherit;cursor:pointer}}
input{{cursor:text}}
button{{-webkit-tap-highlight-color:transparent}}
</style>
</head>
<body>
<div id="app"></div>
<template id="tpl">
{tpl}
</template>
<script>
{runtime}
{js}
App.start();
</script>
</body>
</html>
"""
open(sys.argv[2],'w').write(html)
print(len(html))
