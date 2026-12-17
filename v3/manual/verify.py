from playwright.sync_api import sync_playwright
from pathlib import Path
home=Path(__file__).resolve().parent
(home/'tmp/pdfs').mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True,args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 try:
  page=b.new_page(viewport={'width':1190,'height':780})
  page.on('pageerror',lambda e:print('ERROR',e))
  page.goto((home/'output/VR-QUAD-v3-3D.html').as_uri());page.wait_for_timeout(950)
  print(page.locator('body').inner_text()[:160])
  page.screenshot(path=home/'tmp/pdfs/view.png')
  print(page.evaluate("()=>{for(let i=1;i<=18;i++){select(i); if(![10,18].includes(i)){$('focus').click();$('mark').click();exp=1;draw()}}return gl.getError()}"))
  page.evaluate('select(14)');page.locator('#diagA').click();page.screenshot(path=home/'tmp/pdfs/a14.png')
  page.locator('#diagB').click();page.screenshot(path=home/'tmp/pdfs/b14.png')
  page.evaluate('select(18)');page.locator('#ctrl button').last.click()
  page.screenshot(path=home/'tmp/pdfs/final.png')
 finally:b.close()
