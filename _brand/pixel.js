// Pixel (פיקסל), the Levin Web Design mascot. pixel({eyes:"open|happy|wink|heart", hl:[x,y], hr:[x,y], extra:svg, mouth:bool}) -> SVG string (viewBox -30 -60 460 520).
const MARK='<path fill="#FFFFFF" d="M102.0,107.4 L63.7,107.0 L64.0,36.0 L77.3,42.0 L77.7,95.0 L94.0,95.7 L102.5,106.0 L102.0,107.4 Z"/><path fill="#0B1324" d="M148.0,107.3 L131.0,83.5 L128.0,83.7 L119.0,94.5 L110.7,84.0 L111.7,81.0 L130.0,58.9 L148.0,78.3 L165.1,53.0 L162.0,48.6 L182.0,41.8 L182.3,62.0 L180.0,63.3 L175.7,62.0 L148.0,107.3 Z M109.0,109.1 L85.7,82.0 L83.7,79.0 L84.6,77.0 L101.0,76.7 L110.3,87.0 L117.5,98.0 L109.0,109.1 Z"/>';
let uid=0;
function eyes(mode){
 const g='filter="url(#glow__)"';
 if(mode==='happy')return `<g ${g} fill="none" stroke="#8FE3FF" stroke-width="13" stroke-linecap="round"><path d="M148 190 q22 -26 44 0"/><path d="M208 190 q22 -26 44 0"/></g>`;
 if(mode==='wink')return `<g ${g}><rect x="156" y="150" width="28" height="52" rx="14" fill="#8FE3FF"/><path d="M212 182 h36" stroke="#8FE3FF" stroke-width="13" stroke-linecap="round"/></g>`;
 if(mode==='heart')return `<g ${g} fill="#8FE3FF"><path d="M170 196 l-20-20 a12 12 0 0 1 20-14 a12 12 0 0 1 20 14z"/><path d="M230 196 l-20-20 a12 12 0 0 1 20-14 a12 12 0 0 1 20 14z"/></g>`;
 return `<g ${g}><rect x="156" y="146" width="28" height="56" rx="14" fill="#8FE3FF"/><rect x="216" y="146" width="28" height="56" rx="14" fill="#8FE3FF"/><rect x="164" y="154" width="9" height="16" rx="4.5" fill="#fff"/><rect x="224" y="154" width="9" height="16" rx="4.5" fill="#fff"/></g>`;
}
function handAt(x,y,r=26){return `<g><circle cx="${x}" cy="${y}" r="${r}" fill="url(#hand__)"/><circle cx="${x-r*.3}" cy="${y-r*.35}" r="${r*.28}" fill="#fff" opacity=".7"/></g>`}
function pixel(o={}){
 const id=++uid, E=o.eyes||'open', hl=o.hl||[40,300], hr=o.hr||[360,300], extra=o.extra||'', mouth=o.mouth!==false;
 let s=`<svg viewBox="-30 -60 460 520"><defs>
 <linearGradient id="body${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6CB6FF"/><stop offset=".45" stop-color="#2F7BF0"/><stop offset="1" stop-color="#173FC4"/></linearGradient>
 <linearGradient id="vis${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0E1A33"/><stop offset="1" stop-color="#03060E"/></linearGradient>
 <radialGradient id="hand${id}" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".6" stop-color="#DCE9FF"/><stop offset="1" stop-color="#9DBCF0"/></radialGradient>
 <radialGradient id="ring${id}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#3F95F6" stop-opacity=".9"/><stop offset=".55" stop-color="#3F95F6" stop-opacity=".25"/><stop offset="1" stop-color="#3F95F6" stop-opacity="0"/></radialGradient>
 <filter id="glow${id}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 <filter id="soft${id}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
 <clipPath id="vc${id}"><rect x="110" y="112" width="180" height="120" rx="48"/></clipPath>
 </defs>
 <!-- hover glow + ring -->
 <ellipse cx="200" cy="420" rx="150" ry="34" fill="url(#ring${id})"/>
 <ellipse cx="200" cy="420" rx="92" ry="16" fill="none" stroke="#8FE3FF" stroke-width="3" opacity=".7" filter="url(#glow${id})"/>
 <path d="M170 362 L160 404 L240 404 L230 362 Z" fill="#3F95F6" opacity=".25" filter="url(#soft${id})"/>
 <!-- antenna: the logo arrow -->
 <g filter="url(#glow${id})"><path d="M262 78 L286 30 L306 44 L338 -4" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/><path d="M318 -10 L344 -12 L342 14 Z" fill="#fff" stroke="#fff" stroke-width="5" stroke-linejoin="round"/></g>
 <!-- side pods -->
 <rect x="52" y="160" width="26" height="70" rx="13" fill="#173FC4"/><rect x="58" y="176" width="8" height="38" rx="4" fill="#8FE3FF" filter="url(#glow${id})"/>
 <rect x="322" y="160" width="26" height="70" rx="13" fill="#173FC4"/><rect x="334" y="176" width="8" height="38" rx="4" fill="#8FE3FF" filter="url(#glow${id})"/>
 <!-- body squircle -->
 <path d="M200 60 C318 60 340 82 340 210 C340 338 318 370 200 370 C82 370 60 338 60 210 C60 82 82 60 200 60 Z" fill="url(#body${id})"/>
 <path d="M200 60 C318 60 340 82 340 210 C340 338 318 370 200 370 C82 370 60 338 60 210 C60 82 82 60 200 60 Z" fill="none" stroke="rgba(255,255,255,.55)" stroke-width="3"/>
 <path d="M96 120 C104 86 130 76 190 74" fill="none" stroke="rgba(255,255,255,.6)" stroke-width="10" stroke-linecap="round"/>
 <path d="M318 300 C312 340 290 352 230 356" fill="none" stroke="rgba(143,227,255,.6)" stroke-width="6" stroke-linecap="round"/>
 <!-- visor -->
 <rect x="104" y="106" width="192" height="132" rx="54" fill="rgba(255,255,255,.18)"/>
 <rect x="110" y="112" width="180" height="120" rx="48" fill="url(#vis${id})"/>
 <g clip-path="url(#vc${id})">${[0,1,2,3,4,5,6,7,8,9].map(i=>`<rect x="110" y="${116+i*12}" width="180" height="2" fill="#8FE3FF" opacity=".06"/>`).join('')}
  <path d="M120 112 L180 112 L130 232 L110 232 Z" fill="#fff" opacity=".07"/></g>
 ${eyes(E).replace(/glow__/g,'glow'+id)}
 ${mouth?`<path d="M184 218 q16 10 32 0" stroke="#8FE3FF" stroke-width="6" fill="none" stroke-linecap="round" opacity=".85" filter="url(#glow${id})"/>`:''}
 <!-- chest mark -->
 <g transform="translate(150 266) scale(.82)"><g transform="translate(-60 -34)">${MARK}</g></g>
 ${extra}
 ${handAt(hl[0],hl[1]).replace(/hand__/g,'hand'+id)}${handAt(hr[0],hr[1]).replace(/hand__/g,'hand'+id)}
 </svg>`;return s}
const CONF='<g><rect x="20" y="40" width="14" height="22" rx="4" fill="#8FE3FF" transform="rotate(-20 27 51)"/><rect x="370" y="80" width="14" height="22" rx="4" fill="#fff" transform="rotate(25 377 91)"/><rect x="380" y="200" width="12" height="18" rx="4" fill="#3F95F6"/><circle cx="10" cy="170" r="8" fill="#fff"/><circle cx="60" cy="-20" r="7" fill="#3F95F6"/><path d="M0 260l6 14 14 6-14 6-6 14-6-14-14-6 14-6z" fill="#8FE3FF"/></g>';
const WACARD='<g transform="translate(318 236) rotate(-8)"><rect x="0" y="0" width="120" height="70" rx="20" fill="#25D366"/><circle cx="34" cy="35" r="17" fill="none" stroke="#073B1F" stroke-width="5"/><path d="M58 30h44M58 44h30" stroke="#073B1F" stroke-width="7" stroke-linecap="round" opacity=".7"/></g>';
const MINI='<g transform="translate(300 200) rotate(10)"><rect x="0" y="0" width="80" height="150" rx="16" fill="#0B1324" stroke="#9DBCF0" stroke-width="4"/><rect x="8" y="12" width="64" height="40" rx="8" fill="#E7C2B2"/><rect x="8" y="60" width="50" height="8" rx="4" fill="#fff"/><rect x="8" y="74" width="36" height="8" rx="4" fill="#fff" opacity=".6"/><rect x="8" y="118" width="64" height="20" rx="7" fill="#25D366"/></g>';
