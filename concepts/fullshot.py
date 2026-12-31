import asyncio
from playwright.async_api import async_playwright
from PIL import Image
S=['even-tal','tzafon19','kremer','noy-law','levi-peretz']
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for s in S:
            pg=await b.new_page(viewport={'width':1200,'height':800})
            await pg.goto(f'file:///home/claude/demos/concepts/{s}/index.html')
            await pg.evaluate("document.querySelectorAll('.rv,.reveal').forEach(e=>e.classList.add('in'));document.querySelector('.concept')?.remove()")
            await pg.wait_for_timeout(1800)
            await pg.screenshot(path=f'/tmp/{s}.png',full_page=True)
            im=Image.open(f'/tmp/{s}.png').convert('RGB')
            w,h=im.size; im=im.crop((0,0,w,min(h,4200)))
            im.save(f'/home/claude/demos/_site/img/c-{s}.jpg',quality=78,optimize=True)
            print(s,im.size)
        await b.close()
asyncio.run(main())
