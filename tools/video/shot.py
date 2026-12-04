import sys,asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1920})
        for spec in sys.argv[1:]:
            f,t=spec.split('@'); await pg.goto(f'file:///tmp/vid/{f}.html'); await pg.wait_for_timeout(300)
            await pg.evaluate(f'setT({t})'); await pg.screenshot(path=f'/tmp/vid/s_{f}_{t}.jpg',type='jpeg',quality=70)
            print(f, await pg.evaluate('TOTAL'))
        await b.close()
asyncio.run(main())
