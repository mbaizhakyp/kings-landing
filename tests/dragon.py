"""Exercise the real browser flight, texture stream, opt-out, LOD and route controls."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import argparse

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('root')
parser.add_argument('--mobile',action='store_true')
parser.add_argument('--shots',type=Path)
args=parser.parse_args()
with sync_playwright() as w:
    browser=w.chromium.launch(channel='chrome',args=['--use-angle=metal','--enable-gpu'])
    p=browser.new_page(viewport={'width':390,'height':844} if args.mobile else {'width':1360,'height':780},
        has_touch=args.mobile,is_mobile=args.mobile)
    p.set_default_timeout(90000)
    errors=[]
    fetches=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('response',lambda r:errors.append((r.status,r.url)) if r.status>=400 else None)
    p.on('request',lambda r:fetches.append(r.url) if 'wyvern.bin' in r.url else None)
    click=p.tap if args.mobile else p.click
    def capture(name):
        if args.shots:
            args.shots.mkdir(parents=True,exist_ok=True)
            p.screenshot(path=args.shots/(name+'.png'))
    def settled():
        p.wait_for_timeout(330)
        p.wait_for_function('!S.loading&&!request&&!refinement&&!city.draft')
        assert p.evaluate('city.gl.getError()===0 && $("failure").hidden && !city.gl.isContextLost()')
        assert not errors,errors
    p.goto(args.root+'atlas.html?mode=model')
    p.wait_for_function('typeof dragon!=="undefined" && city?.ready && !!dragon.asset && !!dragon.scene')
    settled()
    p.evaluate('()=>{dragon.clock=0;dragon.epoch=performance.now()}')
    p.wait_for_function('!!dragon.dirty')
    capture('harbor')
    stats=p.evaluate("""async()=>{
      let a=dragon.last,frames=0,prev=a,changes=0,old=dragon.asset.bones.slice();
      while(performance.now()-a<1700){
       await new Promise(requestAnimationFrame);
       if(dragon.last!==prev){frames++;prev=dragon.last}
      }
      return [frames,dragon.asset.lods.map(l=>l.count/3),dragon.level,old.some((x,i)=>x!==dragon.asset.bones[i])];
    }""")
    print('Stationary camera, 1.7s',stats,flush=True)
    assert stats[0]>5 and stats[3]
    click('#studioBtn')
    click('#showDragon')
    settled()
    assert p.evaluate('!dragon.enabled&&!dragon.frame&&!dragon.scene')
    click('#showDragon')
    click('#chaseDragon')
    p.wait_for_function('edition.route?.dragon && edition.route.t>.001')
    click('#routePause')
    settled()
    assert p.evaluate('!edition.route.playing && !dragon.frame && dragon.level===0')
    for t in [0,35,150,284,379,522,703,886,999]:
        p.evaluate('t=>{const s=$("routePosition");s.value=t;s.dispatchEvent(new Event("input"))}',t)
        settled()
        assert p.evaluate('dragon.dirty!==null && Math.abs(dragonTime()/dragonPeriod-edition.route.t)<.00001')
        capture('route'+str(t))
    click('#routeExit')
    click('#studioBtn')
    click('[data-tab=sky]')
    click('[data-weather=rain]')
    click('#living')
    p.wait_for_function('city.playback?.moving&&airLast>0')
    settled()
    click('#worldReset')
    click('[data-tab=layers]')
    click('[data-layer=wire]')
    settled()
    assert p.evaluate('!dragon.scene&&!dragon.frame')
    click('[data-layer=lit]')
    settled()
    click('#studioClose')
    click('[data-mode=gallery]')
    p.wait_for_function('!S.loading&&S.mode==="gallery"')
    assert p.evaluate('!dragon.scene&&!dragon.frame')
    assert len(fetches)==1,fetches
    p.emulate_media(reduced_motion='reduce')
    p.goto(args.root+'atlas.html?mode=model')
    p.wait_for_function('typeof dragon!=="undefined"&&city?.ready&&!S.loading')
    settled()
    assert p.evaluate('!dragon.enabled&&!dragon.asset')
    assert len(fetches)==1
    p.goto(args.root)
    click('a[href*="dragon=follow"]')
    p.wait_for_function('typeof dragon!=="undefined" && !!edition.route?.dragon')
    settled()
    assert p.evaluate('!edition.route.playing')
    click('#routePause')
    p.wait_for_function('edition.route.t>.001')
    click('#routeExit')
    assert not errors,errors
    print('Dragon controls, movement, playback, weather, layers, navigation and reduced motion passed')
    browser.close()
