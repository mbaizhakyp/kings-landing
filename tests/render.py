"""Chrome/Metal benchmark. See docs/performance.md for setup and units."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,json,base64
tag=sys.argv[1]
out=Path(tag)
out.mkdir(exist_ok=True)
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',args=['--use-angle=metal','--enable-gpu'])
 p=b.new_page(viewport={'width':1360,'height':780})
 p.on('pageerror',lambda e:print('ERROR',str(e)[:300],flush=True))
 p.on('console',lambda e:print('CONSOLE',e.text[:200]) if e.type=='error' else None)
 p.goto(sys.argv[2],timeout=90000)
 p.wait_for_function("!S.loading && document.querySelector('#plate').naturalWidth>0")
 p.evaluate("""()=>{window.flush=()=>city.gl.readPixels(0,0,1,1,city.gl.RGBA,city.gl.UNSIGNED_BYTE,new Uint8Array(4));window.st=performance.now();window.mark=0;
 const draw=CityRenderer.prototype.draw;CityRenderer.prototype.draw=function(...args){let r=draw.apply(this,args);if(!mark){flush();window.mark=performance.now()-st}return r}
 }""")
 p.click('button[data-mode="model"]')
 p.wait_for_function("!S.loading && (city?.ready || !document.getElementById('failure').hidden)",timeout=90000)
 print(p.evaluate("document.querySelector('#cause').textContent"),flush=True)
 print(p.evaluate("()=>{flush();return [mark,performance.now()-st,city.gl.getError(),city.gl.getParameter(city.gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)]}"),flush=True)
 p.wait_for_timeout(1400)
 for key,walk in [('Blackwater',False),('Through Flea Bottom',False),('Kingsgate',True),('Market',True),('Steps',True),('Fountain',False)]:
    result=p.evaluate("""async ([key,walk])=>{
      const c=modelCamera(key);if(walk)await prepareSurvey();
      const pose=walk?feetCamera(below(MODEL.cams[key].eye),c.yaw,clamp(c.pitch,-21,29)):c;
      city.setCam(pose);S.cam=pose;
      function time(draft){let start=performance.now();city.draw(draft);flush();return +(performance.now()-start).toFixed(2)}
      let cold=time(false),full=[time(false),time(false),time(false)];
      let frame=()=>city.canvas.toDataURL().split(',')[1];
      let final=frame();
      time(true);time(true);let moving=frame();
      let draft=[];
      for(let i=0;i<17;i++){pose.yaw+=.12;draft.push(time(true))}
      return {cold,full,draft,tri:city.tris,error:city.gl.getError(),final,moving}
    }""",[key,walk])
    for name in ['final','moving']:(out/(key+name+'.png')).write_bytes(base64.b64decode(result.pop(name)))
    (out/(key+'.json')).write_text(json.dumps(result))
    assert result['error']==0, result
    print(key,result['cold'],sorted(result['full'])[1],sorted(result['draft'])[8],result['tri'],result['error'],flush=True)
 p.close()
 b.close()
