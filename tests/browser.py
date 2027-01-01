"""End-to-end checks for a served portfolio. See CONTRIBUTING.md."""
import argparse
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('url', help='Home page ending with /')
parser.add_argument('--engine', choices=['chrome', 'firefox', 'webkit'], default='chrome')
parser.add_argument('--studio', action='store_true')
parser.add_argument('--mobile', action='store_true')
parser.add_argument('--film', action='store_true')
parser.add_argument('--fallback', action='store_true')
parser.add_argument('--shots', type=Path)
args = parser.parse_args()
assert args.url.endswith('/')
errors = []

def capture(name):
    if args.shots:
        args.shots.mkdir(exist_ok=True, parents=True)
        p.screenshot(path=args.shots/(name+'.png'))

def healthy():
    assert p.evaluate('!S.loading && $("failure").hidden && city?.ready && city.gl.getError()===0'), p.locator('#cause').text_content()
    assert not errors, errors

def settle():
    p.wait_for_timeout(260)
    p.wait_for_function('typeof S!=="undefined" && !S.loading && !request && !refinement && !city.draft')
    healthy()

with sync_playwright() as w:
    b = (w.chromium.launch(channel='chrome', args=['--use-angle=metal', '--enable-gpu'])
         if args.engine == 'chrome' else getattr(w,args.engine).launch(timeout=30000))
    p = b.new_page(viewport={'width':390,'height':844} if args.mobile else {'width':1360,'height':780},
                   has_touch=args.mobile, reduced_motion='reduce')
    p.set_default_timeout(90000)
    p.on('pageerror', lambda error: errors.append(str(error)))
    p.on('response', lambda response: errors.append((response.status,response.url))
         if response.status >= 400 else None)
    p.on('request',lambda request: errors.append('Unexpected request '+request.url)
         if urlsplit(request.url).scheme in ('http','https') and urlsplit(request.url).netloc!=urlsplit(args.url).netloc else None)
    click = p.tap if args.mobile else p.click
    p.goto(args.url)
    p.wait_for_function('document.querySelector("#plate").naturalWidth>0')
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth && !loop.src && !ambience.src')
    assert not p.evaluate('performance.getEntriesByType("resource").some(r=>r.name.endsWith(".bin"))')
    capture('opening')
    if args.mobile:
        click('#menu')
        assert p.locator('nav').is_visible()
        click('#menu')
    click('#next')
    assert p.locator('#sceneName').inner_text() == 'Aegon’s High Hill'
    click('#prev')
    if args.film:
        click('#motion')
        p.wait_for_function('loop.currentTime>.1')
        click('#motion')
        click('#sound')
        p.wait_for_function('ambience.currentTime>.1')
        click('#watch')
        p.wait_for_function('movie.currentTime>.1')
        assert p.evaluate('ambience.paused && loop.paused && Math.abs(movie.duration-30)<.05')
        p.evaluate('movie.currentTime=28')
        p.wait_for_function('!movie.seeking && movie.currentTime>=28')
        click('#closeFilm')
        p.wait_for_function('movie.paused && !screenDialog.open',timeout=2000)
        click('#sound')
    click('[data-layer=clay]')
    p.wait_for_function('el("layer").src.endsWith("clay.webp")&&el("layer").complete&&el("layer").naturalWidth')
    p.locator('#reveal').press('ArrowRight')
    assert p.locator('#reveal').input_value()=='44'
    click('summary')
    assert p.locator('details').get_attribute('open') is not None
    assert not errors, errors
    print(args.engine, 'portfolio passed',flush=True)
    if args.fallback:
        p.add_init_script("""const get=HTMLCanvasElement.prototype.getContext;
           HTMLCanvasElement.prototype.getContext=function(type,...rest){return type==='webgl2'?null:get.call(this,type,...rest)};
           Object.defineProperty(navigator,'gpu',{value:undefined});""")
        click('.gold')
        p.wait_for_selector('#returnGallery')
        click('#returnGallery')
    elif args.studio:
        click('.gold')
        p.wait_for_function('typeof S!=="undefined" && !S.loading && (city?.ready || !$("failure").hidden)')
        healthy()
        settle()
        capture('city')
        click('#studioBtn')
        click('[data-tab=layers]')
        for layer in ['wire','clay','material','lit']:
            click(f'[data-layer={layer}]')
            settle()
            assert p.evaluate('edition.layer')==layer
            capture(layer)
        click('#perfCheck')
        click('[data-tab=sky]')
        for weather in ('mist','rain'):
            click(f'[data-weather={weather}]')
            settle()
            assert p.evaluate('edition.weather')==weather
        click('#living')
        p.wait_for_function('city.playback?.moving && airLast>0')
        healthy()
        click('#worldReset')
        click('#dayCycle')
        p.wait_for_function('edition.hour!==null')
        click('#dayCycle')
        click('#listen')
        p.wait_for_function('citySound && !citySound.paused')
        click('[data-tab=director]')
        click('[data-mm="35"]')
        click('#thirdsCheck')
        settle()
        shared=p.evaluate('snapshotURL()')
        assert 'pose=' in shared and 'time=' in shared
        for selector, signature in [('#studioStill',b'\x89PNG'),('#saveCamera',b'#usda')]:
            if selector=='#saveCamera':
                click('#studioUSD')
            with p.expect_download() as pending:
                click(selector)
            assert pending.value.path().read_bytes().startswith(signature)
        if p.locator('#cameraLab').is_visible():
            click('#lensClose')
        click('[data-tab=flight]')
        click('#launchFlight')
        p.wait_for_function('edition.route.t>.002')
        click('#routePause')
        assert p.evaluate('!edition.route.playing')
        for progress in (0,350,740,1000):
            p.evaluate('v=>{let e=$("routePosition");e.value=v;e.dispatchEvent(new Event("input"))}',progress)
            settle()
            capture('route'+str(progress))
        click('#routeExit')
        click('#studioBtn')
        click('#freeFly')
        before=p.evaluate('eyePosition()')
        p.keyboard.down('w')
        p.wait_for_timeout(480)
        p.keyboard.up('w')
        assert before!=p.evaluate('eyePosition()')
        click('#leaveFlight')
        click('#walkBtn')
        click('#walkStarts button:first-child')
        p.wait_for_function('!!S.walk')
        settle()
        click('button[data-mode=tour]')
        p.wait_for_function('typeof S!=="undefined" && !S.loading && S.mode==="tour"')
        assert p.evaluate('$("failure").hidden && citySound.paused')
        click('button[data-mode=gallery]')
        print('Studio, flight, exports, walking and panorama passed',flush=True)
    else:
        p.goto(urljoin(args.url,'atlas.html'))
    p.wait_for_function('typeof S!=="undefined" && !S.loading && S.mode==="gallery" && $("plate").naturalWidth>0')
    click('#mapBtn')
    p.wait_for_selector('#atlas[open]')
    click('#mapClose')
    click('#home')
    p.wait_for_selector('#watch')
    assert not errors, errors
    print('Gallery, map and navigation passed')
    b.close()
