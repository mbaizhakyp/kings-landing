"""Chrome/Metal benchmark. See docs/performance.md for setup and units."""
from playwright.sync_api import sync_playwright
import sys,time
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',args=['--use-angle=metal','--enable-gpu'])
 p=b.new_page(viewport={'width':1360,'height':780})
 p.on('pageerror',lambda e:print('error',str(e)[:130],flush=True))
 p.goto(sys.argv[1],timeout=90000)
 p.wait_for_function("!S.loading && document.querySelector('#plate').naturalWidth>0")
 if '--throttle' in sys.argv:
    cdp=p.context.new_cdp_session(p);cdp.send('Network.enable');cdp.send('Network.emulateNetworkConditions',dict(offline=False,latency=25,downloadThroughput=8500000,uploadThroughput=1000000))
 t=time.monotonic()
 p.click('button[data-mode=model]')
 p.wait_for_function("!S.loading && city?.ready && !request && !city.draft",timeout=100000)
 p.evaluate("()=>city.gl.readPixels(0,0,1,1,city.gl.RGBA,city.gl.UNSIGNED_BYTE,new Uint8Array(4))")
 print('loaded',time.monotonic()-t,flush=True)
 p.wait_for_timeout(800)
 for key in ['Blackwater','Through Flea Bottom','Kingsgate','Market','Steps','Fountain']:
    data=p.evaluate("""async key=>{
     const c=modelCamera(key),walk=['Market','Steps','Kingsgate'].includes(key);if(walk)await prepareSurvey();
     const cam=walk?feetCamera(below(MODEL.cams[key].eye),c.yaw,clamp(c.pitch,-21,29)):c;
     city.setCam(cam);S.cam=cam;
     const next=()=>new Promise(r=>requestAnimationFrame(r));
     const g=city.gl;city.draw(false);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(4));
     const orig=city.draw;let times=[];
     city.draw=function(d){if(d)times.push(performance.now());return orig.call(this,d)};
     const start=performance.now(),yaw=cam.yaw,eye=eyePosition();
     let elapsed=0;
     while(elapsed<1800){
      cam.yaw=yaw+10*Math.sin(elapsed/1800*6.283185);
      if(walk)cam.focus=add(eye,mul(basis(cam.yaw,cam.pitch).f,cam.range));
      askDraw(true);await next();elapsed=performance.now()-start;
     }
     askDraw(false);
     const end=performance.now();
     await next();while(request||city.draft||typeof refinement!=='undefined'&&refinement)await next();
     g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(4));
     city.draw=orig;
     return [times.length/((end-start)/1000),performance.now()-end,g.getError()]
    }""",key)
    assert data[-1]==0, data
    print(key,data,flush=True)
 p.close()
 b.close()
