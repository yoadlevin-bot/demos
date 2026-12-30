import sys, asyncio
from playwright.async_api import async_playwright
async def main(slug):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        errs=[]
        for name,w,h in (('d',1440,900),('m',390,844)):
            pg = await b.new_page(viewport={'width':w,'height':h})
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(f'file:///home/claude/demos/concepts/{slug}/index.html')
            await pg.wait_for_timeout(2800)
            await pg.screenshot(path=f'/home/claude/shots/{slug}-{name}.png')
            await pg.screenshot(path=f'/home/claude/shots/{slug}-{name}-full.png', full_page=True)
            sw = await pg.evaluate('document.documentElement.scrollWidth')
            print(name, 'scrollWidth', sw, 'viewport', w)
        print('errors', errs)
        await b.close()
asyncio.run(main(sys.argv[1]))
