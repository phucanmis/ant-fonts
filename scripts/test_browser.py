"""Load every published web-font face in real browser engines and test fallback."""
import argparse, functools, json, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
SAMPLE='Tiếng Việt: Ấ Ầ Ẩ Ẫ Ậ Ắ Ằ Ẳ Ẵ Ặ Ơ ơ Ư ư Đ đ ₫ — The quick brown fox jumps over the lazy dog. 0123456789.'
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--engines',nargs='+',default=['chromium','firefox','webkit']);ap.add_argument('--chromium-executable');ap.add_argument('--url',help='Optional published HTTPS index.html to validate instead of local files');a=ap.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url=a.url or f'http://127.0.0.1:{server.server_port}/index.html'
    report=[];out=ROOT/'qa/browser';out.mkdir(parents=True,exist_ok=True)
    try:
        with sync_playwright() as p:
            for engine in a.engines:
                args={'headless':True}
                if engine=='chromium' and a.chromium_executable:args['executable_path']=a.chromium_executable
                browser=getattr(p,engine).launch(**args)
                page=browser.new_page(viewport={'width':1280,'height':1100})
                failures=[];loaded=set()
                page.on('requestfailed',lambda req: failures.append(req.url))
                page.on('response',lambda res: loaded.add(res.url) if '.woff2' in res.url and res.status<400 else (failures.append(res.url) if res.status>=400 else None))
                page.goto(url,wait_until='networkidle')
                checks=page.evaluate('''async sample => {
                    const checks=[];
                    for(const [family,max] of [['Ant Sans',1000],['Ant Mono',800]]) {
                      for(const style of ['normal','italic']) {
                        for(let weight=100; weight<=max; weight+=100){
                          const faces=await document.fonts.load(`${style} ${weight} 25px "${family}"`,sample);
                          checks.push({family,weight,style,loaded:faces.length>0&&faces.every(f=>f.status==='loaded'&&f.family.replace(/["']/g,'')===family)});
                        }
                      }
                    }
                    return checks;
                }''',SAMPLE)
                assert all(x['loaded'] for x in checks),(engine,checks)
                assert len(loaded)==22,(engine,'expected 22 web-font requests',len(loaded),sorted(loaded))
                assert not failures,(engine,failures)
                equal=page.evaluate('''() => {const c=document.createElement('canvas').getContext('2d');c.font='400 24px "Ant Mono"';return Math.abs(c.measureText('iiiiiiii').width-c.measureText('WWWWWWWW').width)<0.1}''')
                assert equal,(engine,'Mono advance differs')
                page.screenshot(path=str(out/(engine+'-preview.png')),full_page=True)
                # New context to bypass cached fonts. Block just font requests;
                # UI must still show readable text using the configured fallback.
                fallback=browser.new_page()
                fallback.route('**/*.woff2',lambda route:route.abort())
                fallback.goto(url,wait_until='networkidle')
                assert fallback.locator('#tester').is_visible()
                assert fallback.locator('#tester').bounding_box()['width']>0
                assert fallback.locator('#tester').input_value().startswith('Cộng hòa')
                report.append({'engine':engine,'style_weight_checks':len(checks),'woff2_loaded':len(loaded),'mono_equal_advance':equal,'fallback_visible':True,'status':'PASS'})
                print(engine,report[-1],flush=True)
                browser.close()
    finally:server.shutdown()
    (out/'results.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
