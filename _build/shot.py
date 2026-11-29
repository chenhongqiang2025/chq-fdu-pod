import os,subprocess,sys,time
from playwright.sync_api import sync_playwright
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
srv=subprocess.Popen([sys.executable,"-m","http.server","8899","--bind","127.0.0.1"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(1.2)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/local/bin/chromium",args=["--no-sandbox","--disable-dev-shm-usage"])
    pg=b.new_page(viewport={"width":1440,"height":900},device_scale_factor=1)
    pg.goto("http://127.0.0.1:8899/index.html",wait_until="load",timeout=60000)
    pg.wait_for_timeout(4200)
    pg.screenshot(path="_shots/01_hero.png")
    for sid,name in [("manifesto","02_manifesto"),("scene","03_scene"),("insight","04_insight"),
                     ("frame","05_frame"),("kit","06_kit"),("proof","07_proof"),
                     ("domain","08_domain"),("cases","09_cases"),("story","10_story"),
                     ("assets","11_assets"),("alt","12_alt"),("end","13_end")]:
      pg.eval_on_selector("#"+sid,"el=>el.scrollIntoView({block:'start'})")
      pg.wait_for_timeout(1600)
      pg.screenshot(path="_shots/%s.png"%name)
    # charts
    for cid,proc in [("vizKPI","scroll"),("vizTCO","scroll"),("vizCases","scroll"),("vizROI","scroll"),("vizAlt","scroll")]:
      try:
        pg.eval_on_selector("#"+cid,"el=>el.scrollIntoView({block:'center'})")
        pg.wait_for_timeout(1400)
        pg.screenshot(path="_shots/chart_%s.png"%cid)
      except Exception as e: print("chart fail",cid,e)
    print("height",pg.evaluate("document.body.scrollHeight"))
    print("charts",pg.evaluate("window.echarts?1:0"),"three",pg.evaluate("window.THREE?1:0"))
    b.close()
finally:
  srv.terminate()
print("done")
