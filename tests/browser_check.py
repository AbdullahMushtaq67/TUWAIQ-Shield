"""Offline Chromium DOM smoke test using real TestClient responses; not a live network test."""
import base64, os
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
from fastapi.testclient import TestClient
from tuwaiq.api import app
from tuwaiq import store, reporting
from tuwaiq.lab import ROOT

def main():
    with TemporaryDirectory() as tmp, sync_playwright() as w:
        store.DB=Path(tmp)/'test.sqlite3'; reporting.ARCHIVE=Path(tmp)/'reports'; c=TestClient(app,base_url='http://127.0.0.1:8000')
        for d,r in [('toy',20),('simulated',30),('simulated',50)]:c.post('/api/runs',json={'dataset':d,'rate':r})
        browser=w.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox']); page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
        errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
        def bridge(path,opts):
            r=c.request(opts.get('method','GET'),path,content=opts.get('body'),headers=opts.get('headers',{}));return {'ok':r.is_success,'status':r.status_code,'headers':dict(r.headers),'data':r.json() if 'json' in r.headers.get('content-type','') else None,'bytes':base64.b64encode(r.content).decode()}
        page.expose_function('backend',bridge)
        html=(ROOT/'web/index.html').read_text().replace('<script src="/assets/app.js" defer></script>','').replace('<link rel="stylesheet" href="/assets/style.css">','<style>'+(ROOT/'web/style.css').read_text()+'</style>')
        for n in ['crest','wordmark']:
            html=html.replace('/assets/branding/'+n+'.png','data:image/png;base64,'+base64.b64encode((ROOT/'web/branding'/f'{n}.png').read_bytes()).decode())
        page.set_content(html); page.evaluate("""() => {let saved={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>saved[k]||null,setItem:(k,v)=>{saved[k]=v}}});window.fetch=async(path,opts={})=>{const r=await window.backend(path,opts);return {ok:r.ok,status:r.status,json:async()=>r.data,headers:{get:k=>r.headers[k.toLowerCase()]},blob:async()=>new Blob([Uint8Array.from(atob(r.bytes),c=>c.charCodeAt(0))],{type:r.headers['content-type']})}};}"""); page.add_script_tag(content=(ROOT/'web/app.js').read_text()); page.wait_for_function("document.querySelector('#clean-kpi').textContent !== '—'");page.wait_for_function("document.querySelector('#system-facts').textContent.includes('Version')")
        sd=os.environ.get('SCREENSHOT_DIR');
        if sd: page.screenshot(path=str(Path(sd)/'dashboard-dark.png'))
        page.click('#theme');assert page.locator('html').evaluate("e=>e.classList.contains('light')")
        if sd: page.screenshot(path=str(Path(sd)/'dashboard-light.png'))
        page.click('#theme');page.click('nav a[href="#experiment"]');page.select_option('#dataset','toy');page.fill('#message','Fictional meeting reminder');page.click('#run-button');page.wait_for_function("document.querySelector('#form-status').textContent.includes('complete')");assert '60.0%'==page.locator('#poison-kpi').inner_text();assert 'clean:' in page.locator('#preview').inner_text()
        page.click('nav a[href="#analysis"]');assert page.locator('#metrics tr').count()==9
        page.click('nav a[href="#datasets"]');assert page.locator('#dataset-cards article').count()==3
        page.click('nav a[href="#reports"]');page.select_option('#report-scope','40');page.click('#report-preview');page.wait_for_function("document.querySelector('#report-status').textContent.includes('4 matching')")
        if sd: page.screenshot(path=str(Path(sd)/'report-center.png'))
        with page.expect_download(timeout=15000) as info: page.click('#report-generate')
        dl=info.value; dl.save_as(Path(tmp)/'browser.pdf'); assert (Path(tmp)/'browser.pdf').read_bytes().startswith(b'%PDF');page.wait_for_function("document.querySelector('#archive-rows').textContent.includes('TS-')");page.click('#archive-rows button');page.wait_for_function("document.querySelector('#verify-status').textContent.includes('Digest matches')")
        page.click('nav a[href="#governance"]');assert page.locator('#risk-findings article').count()==4
        page.click('nav a[href="#academic"]');assert 'tuwaiq.cli' in page.locator('#reproduce').inner_text();page.click('nav a[href="#overview"]');page.set_viewport_size({'width':390,'height':844});page.evaluate('window.scrollTo(0,0)');assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
        if sd: page.screenshot(path=str(Path(sd)/'dashboard-mobile.png'))
        assert not errors,errors; browser.close()
    print('PASS: offline Chromium + actual backend bridge: themes, navigation, training, analysis, dataset cards, PDF preview and binary download, archive verification, risk, academic and mobile layout.')
if __name__=='__main__':main()
