import sys,asyncio,subprocess,os
from playwright.async_api import async_playwright
async def one(b,f):
    pg=await b.new_page(viewport={'width':1080,'height':1920})
    await pg.goto(f'file:///tmp/vid/{f}.html'); await pg.wait_for_timeout(400)
    T=await pg.evaluate('TOTAL'); n=int(T*30)
    tmp=f'/tmp/vid/{f}.tmp.mp4'
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
    for i in range(n):
        await pg.evaluate(f'setT({i/30})')
        ff.stdin.write(await pg.screenshot(type='jpeg',quality=92))
    ff.stdin.close(); ff.wait()
    if ff.returncode==0: os.rename(tmp,f'/tmp/vid/{f}.mp4')
    print(f,n,ff.returncode,flush=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        await asyncio.gather(*[one(b,f) for f in sys.argv[1:]])
asyncio.run(main())
