"""Run ONLY against a new temporary-memory server. Requires Playwright Chromium."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image
import os,tempfile
with sync_playwright() as pw,tempfile.TemporaryDirectory() as tmp:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME') or None,args=['--no-sandbox','--no-proxy-server'])
 t=b.new_page()
 t.set_default_timeout(15000)
 t.on('pageerror',lambda msg:print('JS error',msg))
 t.on("console",lambda m:print(m.text[:120]))
 t.on("response",lambda m:print(m.status,m.url))
 t.goto('http://127.0.0.1:8501')
 t.wait_for_selector('.drop')
 assert t.locator('#status').inner_text()=='Temporary memory'
 def click(s):t.locator(s).first.click()
 def inspect(i):
  for w in [360,768,1024,1280,1440,1920]:
   t.set_viewport_size({'width':w,'height':850})
   assert t.evaluate('document.documentElement.scrollWidth<=innerWidth'),(i,w)
   if w in (360,1280):t.screenshot(path=f'{tmp}/{i}-{w}.png')
 inspect(0)
 click('button[data-v="1"]')
 inspect(1)
 t.fill('#phrase','Python, SQL, ReactJS')
 click('[data-act=suggest]')
 t.wait_for_selector('[data-act=dismiss]')
 click('input[value=Python]')
 click('[data-act=save]')
 t.wait_for_selector('[data-act=target]')
 inspect(2)
 click('[data-act=target]')
 t.wait_for_selector('#target')
 t.wait_for_selector('[data-act=filter]')
 inspect(3)
 click('nav [data-v="4"]')
 inspect(4)
 click('[data-act=toggle]:enabled')
 t.get_by_text('Undo',exact=True).wait_for()
 click('button:text("Undo")')
 t.get_by_text('Undo',exact=True).wait_for(state='hidden')
 click('nav [data-v="5"]')
 inspect(5)
 with t.expect_download() as dl:click('[data-act=pdf]')
 assert dl.value.path().read_bytes().startswith(b'%PDF')
 click('nav [data-v="1"]')
 t.on('dialog',lambda d:d.accept())
 click('[data-act=reset]')
 t.wait_for_selector('.drop')
 grid=Image.new('RGB',(1200,900),'white')
 for i in range(6):
  for w in [360,1280]:
   a=Image.open(f'{tmp}/{i}-{w}.png');a.thumbnail((440,285));grid.paste(a,(i%2*600+(440 if w==360 else 0),i//2*300))
 grid.save(os.getenv('SCREENSHOT','screens.png'))
 print('Browser journey OK')
