#!/usr/bin/env python3
"""Technical helper only: embeds fonts (base64 woff2) into each concept site.
Usage: python3 build.py <slug>  -> reads <slug>/src.html, writes <slug>/index.html
In src.html put lines like:  /*FONT heebo 400,700,900*/
"""
import base64, re, sys, pathlib
FS = pathlib.Path('/home/claude/fontdl/node_modules/@fontsource')
NAMES = {'heebo':'Heebo','frank-ruhl-libre':'Frank Ruhl Libre','rubik':'Rubik','david-libre':'David Libre',
         'secular-one':'Secular One','suez-one':'Suez One','assistant':'Assistant'}

def face(pkg, weights):
    out = []
    for w in weights:
        for sub in ('hebrew', 'latin'):
            f = FS / pkg / 'files' / f'{pkg}-{sub}-{w}-normal.woff2'
            if not f.exists():
                continue
            b = base64.b64encode(f.read_bytes()).decode()
            rng = 'U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F' if sub == 'hebrew' else 'U+0000-00FF,U+2000-206F,U+20AC,U+2122,U+2212'
            out.append(f"@font-face{{font-family:'{NAMES[pkg]}';font-weight:{w};font-style:normal;font-display:swap;"
                       f"src:url(data:font/woff2;base64,{b}) format('woff2');unicode-range:{rng}}}")
    return '\n'.join(out)

slug = sys.argv[1]
src = pathlib.Path(slug, 'src.html').read_text()
src = re.sub(r'/\*FONT (\S+) ([\d,]+)\*/', lambda m: face(m.group(1), m.group(2).split(',')), src)
pathlib.Path(slug, 'index.html').write_text(src)
print(slug, len(src) // 1024, 'KB')
