import base64
from datetime import datetime
from io import BytesIO
import random
import re
from zoneinfo import ZoneInfo
import gspread
from google.oauth2.service_account import Credentials
import pandas as pd
import qrcode
import streamlit as st
from PIL import Image

# --- Page Configuration ---
st.set_page_config(
    page_title="Gyaan Setu", page_icon="📚", layout="wide"
)


# --- Global 3D "Midnight Library" theme (appearance only; no feature logic here) ---
THEME_CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&family=Playfair+Display:wght@600;700;800&family=Noto+Sans+Bengali:wght@400;500;600;700&family=Noto+Sans+Devanagari:wght@400;500;600;700&family=Noto+Serif+Bengali:wght@600;700&family=Noto+Serif+Devanagari:wght@600;700&display=swap');
:root{--em9:#06281b;--em8:#0b3d2a;--em7:#0f5132;--em6:#1e8449;--em5:#27ae60;--gold:#f4c542;--gold2:#f9e79f;--ink:#1d2b24}
html{scroll-behavior:smooth}
html,body,[class*="css"]{font-family:'Poppins','Noto Sans Bengali','Noto Sans Devanagari',sans-serif}
[data-testid="stIconMaterial"],.material-symbols-rounded{font-family:'Material Symbols Rounded' !important}
h1,h2,h3{font-family:'Playfair Display','Noto Serif Bengali','Noto Serif Devanagari',serif !important}
::selection{background:var(--gold);color:var(--em9)}
.stApp{color:var(--ink) !important;color-scheme:light;line-height:1.6;background-color:#d3e2cf;background-image:repeating-linear-gradient(0deg,rgba(15,81,50,.05) 0 1px,transparent 1px 36px),radial-gradient(900px 520px at 6% -5%,rgba(39,174,96,.30),transparent 62%),radial-gradient(800px 520px at 100% 8%,rgba(244,197,66,.38),transparent 62%),linear-gradient(180deg,#d9e7d4 0%,#c9dcc5 55%,#e3d9b0 100%);background-attachment:fixed}
[data-testid="stHeader"]{background:transparent !important}
.block-container{padding-top:2rem;max-width:1200px}
#MainMenu,footer{visibility:hidden}
[data-testid="stWidgetLabel"] p,.stApp label p{color:var(--ink) !important;font-weight:500}
.stCaption,[data-testid="stCaption"]{color:#1a5c35 !important}
hr{border-color:rgba(15,81,50,.18) !important}

/* ---------- keyframes ---------- */
@keyframes rise{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
@keyframes shimmer{0%{background-position:200% 0}100%{background-position:-200% 0}}
@keyframes twinkle{0%,100%{opacity:.35}50%{opacity:1}}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-.5em)}}
@keyframes pulse{0%,100%{transform:scale(.85);opacity:.7}50%{transform:scale(1.1);opacity:1}}
@keyframes ringspin{to{transform:rotateY(360deg)}}
@keyframes tumble{from{transform:rotateX(-18deg) rotateY(0)}to{transform:rotateX(-18deg) rotateY(360deg)}}
@keyframes coinspin{to{transform:rotateY(360deg)}}
@keyframes heroSpin{from{transform:rotateX(-10deg) rotateY(0)}to{transform:rotateX(-10deg) rotateY(360deg)}}
@keyframes ringturn{from{transform:translateY(-.6rem) rotateX(-12deg) rotateY(0)}to{transform:translateY(-.6rem) rotateX(-12deg) rotateY(360deg)}}
@keyframes gridmove{to{background-position:0 1.1em,0 0}}
@keyframes lean{0%,78%,100%{transform:none}88%{transform:translateY(-12px) rotate(-4deg)}}
@keyframes flylr{0%{transform:translate(0,.6em) scale(.1)}12%{transform:translate(calc(var(--dist)*.12),-1em) scale(.95)}50%{transform:translate(calc(var(--dist)*.5),-1.8em) scale(1.3)}88%{transform:translate(calc(var(--dist)*.88),-1em) scale(.95)}100%{transform:translate(var(--dist),.6em) scale(.1)}}
@keyframes flyrl{0%{transform:translate(0,.4em) scale(.1)}12%{transform:translate(calc(var(--dist)*-.12),1em) scale(.9)}50%{transform:translate(calc(var(--dist)*-.5),1.4em) scale(1.2)}88%{transform:translate(calc(var(--dist)*-.88),1em) scale(.9)}100%{transform:translate(calc(var(--dist)*-1),.4em) scale(.1)}}
.float-anim{animation:bob 5s ease-in-out infinite}
.float-slow{animation:bob 7s ease-in-out infinite}

/* ---------- reusable 3D book (pure CSS box) ---------- */
.bk{position:relative;width:var(--w);height:var(--h);transform-style:preserve-3d}
.bk>div{position:absolute;box-sizing:border-box}
.bk .f{inset:0;transform:translateZ(calc(var(--d)/2));background:linear-gradient(135deg,var(--c1),var(--c2));box-shadow:inset 0 0 0 .08em rgba(244,197,66,.7),inset .35em 0 .5em rgba(0,0,0,.28);border-radius:.1em .25em .25em .1em;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.3em;text-align:center;padding:.3em;overflow:hidden}
.bk .f span{font-size:calc(var(--w)*.3);line-height:1}
.bk .f em{font-style:normal;font-family:'Playfair Display','Noto Serif Bengali','Noto Serif Devanagari',serif;font-weight:700;font-size:calc(var(--w)*.115);line-height:1.15;color:var(--gold2)}
.bk .k{inset:0;transform:translateZ(calc(var(--d)/-2)) rotateY(180deg);background:linear-gradient(135deg,var(--c2),var(--c1))}
.bk .s{width:var(--d);height:100%;left:0;top:0;margin-left:calc(var(--d)/-2);transform:rotateY(-90deg);background:linear-gradient(90deg,var(--c1),var(--c2));display:flex;align-items:center;justify-content:center;overflow:hidden}
.bk .s em{writing-mode:vertical-rl;transform:rotate(180deg);font-style:normal;font-size:calc(var(--d)*.42);color:var(--gold2);font-weight:600;letter-spacing:.06em;white-space:nowrap}
.bk .p{width:var(--d);height:100%;left:100%;top:0;margin-left:calc(var(--d)/-2);transform:rotateY(90deg);background:repeating-linear-gradient(0deg,#fffdf5 0 2px,#e6dab9 2px 3px)}
.bk .t,.bk .u{width:100%;height:var(--d);left:0;margin-top:calc(var(--d)/-2);background:repeating-linear-gradient(90deg,#fffdf5 0 2px,#e6dab9 2px 3px)}
.bk .t{top:0;transform:rotateX(90deg)}
.bk .u{top:100%;transform:rotateX(-90deg)}

/* ---------- hero with the book-exchange stage ---------- */
.hero-3d{position:relative;overflow:hidden;border-radius:26px;padding:1.6rem 1.8rem 0;margin-bottom:1.4rem;color:#fff;background:radial-gradient(700px 260px at 85% 0%,rgba(244,197,66,.30),transparent 60%),radial-gradient(600px 300px at 0% 100%,rgba(39,174,96,.40),transparent 60%),linear-gradient(135deg,#06281b,#0b3d2a 45%,#0f5132);box-shadow:0 24px 60px rgba(6,40,27,.45),inset 0 0 0 1px rgba(249,231,159,.25);animation:rise .8s both}
.hero-3d::before{content:"";position:absolute;left:0;right:0;top:0;height:4px;z-index:5;background:linear-gradient(90deg,#f4c542,#27ae60,#f4c542);background-size:200% 100%;animation:shimmer 4s linear infinite}
.sky{position:absolute;inset:0;background-image:radial-gradient(1.5px 1.5px at 12% 22%,#fff,transparent),radial-gradient(1px 1px at 35% 12%,#f9e79f,transparent),radial-gradient(1.5px 1.5px at 58% 30%,#fff,transparent),radial-gradient(1px 1px at 78% 18%,#fff,transparent),radial-gradient(2px 2px at 92% 40%,#f9e79f,transparent),radial-gradient(1px 1px at 24% 46%,#fff,transparent);animation:twinkle 4s ease-in-out infinite}
.hero-text{position:relative;z-index:3;max-width:64%}
.hero-kicker{display:inline-block;font-size:.72rem;letter-spacing:.18em;text-transform:uppercase;color:var(--gold2);border:1px solid rgba(249,231,159,.4);border-radius:50px;padding:.2rem .8rem;margin-bottom:.6rem;background:rgba(255,255,255,.06)}
.hero-title{font-family:'Playfair Display','Noto Serif Bengali','Noto Serif Devanagari',serif;font-size:2.4rem;font-weight:800;line-height:1.15;color:#fff;text-shadow:0 4px 18px rgba(0,0,0,.4)}
.hero-subtitle{color:rgba(255,255,255,.9);margin-top:.5rem;font-size:1rem}
.hero-college{color:var(--gold);font-family:'Playfair Display','Noto Serif Bengali','Noto Serif Devanagari',serif;font-size:1.6rem;font-weight:700;text-shadow:0 2px 10px rgba(0,0,0,.3)}
.hero-location{color:rgba(255,255,255,.85);font-size:.88rem;margin-top:.2rem}
.hero-book-wrap{position:absolute;right:7%;top:1.4rem;perspective:900px;z-index:2;animation:bob 5s ease-in-out infinite;font-size:16px}
.hero-book{--w:112px;--h:156px;--d:34px;animation:heroSpin 16s linear infinite}
.stage{position:relative;height:11em;font-size:16px;margin:0 -1.8rem;container-type:inline-size;--dist:calc(100vw - 30em)}
@supports (width:1cqw){.stage{--dist:calc(100cqw - 12.8em)}}
.floor{position:absolute;left:0;right:0;bottom:0;height:5.5em;background:linear-gradient(rgba(244,197,66,.35) 1px,transparent 1px) 0 0/100% 1.1em,linear-gradient(90deg,rgba(244,197,66,.3) 1px,transparent 1px) 0 0/2.6em 100%;transform:perspective(18em) rotateX(62deg);transform-origin:50% 100%;-webkit-mask-image:linear-gradient(to top,#000 20%,transparent);mask-image:linear-gradient(to top,#000 20%,transparent);animation:gridmove 2s linear infinite}
.gate{position:absolute;left:50%;bottom:1.6em;width:7.4em;height:7.4em;margin-left:-3.7em;perspective:30em;z-index:1}
.gate i{position:absolute;inset:0;border-radius:50%;border:.2em solid var(--gold);box-shadow:0 0 1.2em var(--gold),inset 0 0 1em rgba(244,197,66,.6);animation:ringspin 7s linear infinite}
.gate i:nth-child(2){inset:.9em;border-color:#7dffb3;box-shadow:0 0 1em #27ae60,inset 0 0 .8em #27ae60;animation-duration:5s;animation-direction:reverse}
.gate i:nth-child(3){inset:1.8em;border-color:#fff;opacity:.8;animation-duration:3.5s}
.gate b{position:absolute;inset:2.4em;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.9),rgba(244,197,66,.5) 45%,transparent 70%);animation:pulse 2.4s ease-in-out infinite}
.gate-label{position:absolute;left:50%;bottom:.1em;transform:translateX(-50%);font-size:.62em;letter-spacing:.22em;text-transform:uppercase;color:var(--gold2);white-space:nowrap;z-index:3}
.person{position:absolute;bottom:1.7em;font-size:2.6em;line-height:1;z-index:3;animation:bob 3.4s ease-in-out infinite}
.person.l,.cap.l{left:.6em}.person.r,.cap.r{right:.6em}.person.r{animation-delay:.8s}
.cap{position:absolute;bottom:.2em;font-size:.62em;letter-spacing:.1em;text-transform:uppercase;color:var(--gold2);z-index:3;white-space:nowrap}
.stack{position:absolute;bottom:1.5em;width:4em;z-index:2}
.stack.l{left:4.4em}.stack.r{right:4.4em}
.sb{height:.85em;margin-top:.12em;border-radius:.12em .3em .3em .12em;background:linear-gradient(90deg,var(--c1),var(--c2));box-shadow:inset 0 0 0 1px rgba(255,255,255,.25),0 .2em .4em rgba(0,0,0,.35);position:relative}
.sb::after{content:"";position:absolute;right:0;top:.12em;bottom:.12em;width:.5em;background:repeating-linear-gradient(0deg,#fff 0 1px,#e8dcc0 1px 2px)}
.fly{position:absolute;bottom:3.65em;left:5.2em;perspective:30em;z-index:4;transform:scale(0);animation:flylr 8s ease-in-out infinite backwards;animation-delay:var(--dl,0s)}
.fly .bk{--w:2.4em;--h:3.3em;--d:.8em;animation:tumble 3.2s linear infinite}
.fly.rev{left:calc(100% - 7.4em);bottom:4.3em;animation-name:flyrl}
.coin{width:2em;height:2em}
.coin .ci{position:relative;width:100%;height:100%;transform-style:preserve-3d;animation:coinspin 1.6s linear infinite}
.coin b,.coin u{position:absolute;inset:0;border-radius:50%;backface-visibility:hidden;text-decoration:none;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:1.05em;color:#7a5200;background:radial-gradient(circle at 30% 30%,#fffbe0,#f4c542 55%,#b8860b);box-shadow:0 0 .8em rgba(244,197,66,.9)}
.coin u{transform:rotateY(180deg)}
.hero-3d.compact{padding-top:1.1rem}
.hero-3d.compact .hero-text{max-width:100%}
.hero-3d.compact .hero-title{font-size:1.8rem}
.hero-3d.compact .hero-college{font-size:1.2rem}
.hero-3d.compact .hero-book-wrap{display:none}
.hero-3d.compact .stage{font-size:11px}

/* ---------- 3D carousel + cards ---------- */
.show{position:relative;perspective:1200px;height:21rem;display:flex;align-items:center;justify-content:center;overflow:hidden;border-radius:26px;margin-bottom:1.6rem;background:radial-gradient(520px 200px at 50% 100%,rgba(244,197,66,.38),transparent 70%),linear-gradient(160deg,#06281b,#0f5132);box-shadow:0 20px 50px rgba(6,40,27,.4),inset 0 0 0 1px rgba(249,231,159,.25)}
.ring{position:relative;width:0;height:0;transform-style:preserve-3d;animation:ringturn 26s linear infinite}
.show:hover .ring{animation-play-state:paused}
.ring .bk{position:absolute;left:-55px;top:-75px;--w:110px;--h:150px;--d:30px;transform:rotateY(calc(var(--i)*45deg)) translateZ(230px)}
.show-cap{position:absolute;bottom:.7rem;left:0;right:0;text-align:center;color:var(--gold2);font-size:.75rem;letter-spacing:.14em;text-transform:uppercase;z-index:3}
.tilt{perspective:900px;margin-bottom:1rem}
.tilt .face{transition:transform .5s cubic-bezier(.2,.8,.2,1),box-shadow .5s}
.tilt:hover .face{transform:rotateX(5deg) rotateY(-7deg) translateY(-6px);box-shadow:0 26px 46px rgba(11,61,42,.28)}
.book-3d-card{text-align:center;padding:1.3rem 1.1rem;border-radius:6px 18px 18px 6px;border-left:10px solid var(--em7);background:linear-gradient(145deg,#fffefa,#fbf4e0);box-shadow:0 12px 28px rgba(11,61,42,.14),inset 0 1px 0 #fff}
.book-3d-card .ico{font-size:2.6rem}
.book-3d-card h3,.book-3d-card h4{color:var(--em7) !important;margin:.3rem 0}
.book-3d-card p{color:#4a4a4a;font-size:.93rem;margin:0}
.glass-card{background:rgba(255,254,250,.88);backdrop-filter:blur(12px);border-radius:18px;border:1px solid rgba(15,81,50,.15);box-shadow:0 8px 26px rgba(11,61,42,.1);padding:1.1rem 1.3rem;margin-bottom:1rem;transition:box-shadow .4s,border-color .4s}
.glass-card:hover{box-shadow:0 16px 36px rgba(11,61,42,.2);border-color:rgba(244,197,66,.8)}
.welcome{text-align:center;border-radius:16px;padding:1rem 1.5rem;margin-bottom:.8rem;color:var(--em8);font-weight:500;background:linear-gradient(135deg,rgba(255,255,255,.75),rgba(249,231,159,.55));border:1px solid rgba(15,81,50,.2);box-shadow:0 6px 20px rgba(15,81,50,.08)}
.section-header{position:relative;overflow:hidden;background:linear-gradient(100deg,var(--em8),var(--em7) 60%,var(--em6));padding:.9rem 1.4rem;border-radius:16px;margin-bottom:1.3rem;border-left:8px solid var(--gold);box-shadow:0 10px 24px rgba(11,61,42,.28);animation:rise .6s both}
.section-header::after{content:"📖";position:absolute;right:1.1rem;top:50%;transform:translateY(-50%);font-size:2rem;opacity:.25}
.section-header h2,.section-header h3{color:#fff !important;margin:0 !important;font-size:1.5rem !important;text-shadow:0 2px 6px rgba(0,0,0,.3)}
.section-header p{color:rgba(255,255,255,.9) !important;margin:.3rem 0 0}

/* ---------- listing cards, badges, images ---------- */
[class*="st-key-book_card_"]{background:linear-gradient(145deg,#fffefa,#fbf4e0);border:1px solid rgba(15,81,50,.28);border-left:8px solid var(--em7);border-radius:8px 18px 18px 8px;padding:1rem 1.2rem;margin-bottom:1rem;box-shadow:0 10px 26px rgba(11,61,42,.12),inset 0 1px 0 #fff;transition:box-shadow .4s,border-color .4s}
[class*="st-key-book_card_"]:hover{box-shadow:0 18px 40px rgba(11,61,42,.22);border-left-color:var(--gold)}
[data-testid="stImage"]{perspective:700px}
[data-testid="stImage"] img{border-radius:12px;border:3px solid #fff;box-shadow:0 10px 24px rgba(0,0,0,.2);transition:transform .5s}
[data-testid="stImage"]:hover img{transform:rotateY(-10deg) rotateX(3deg) scale(1.04)}
.price-badge{display:inline-block;background:linear-gradient(135deg,var(--em7),var(--em6));color:#fff;padding:.35rem .9rem;border-radius:50px;font-weight:700;font-size:1.05rem;box-shadow:0 4px 12px rgba(15,81,50,.3),0 0 0 2px var(--gold)}
.cond-chip{display:inline-block;padding:.2rem .7rem;border-radius:20px;font-size:.8rem;font-weight:600}
.cond-new{background:#D5F5E3;color:#145A32}.cond-good{background:#FCF3CF;color:#7D6608}.cond-fair{background:#FADBD8;color:#922B21}

/* ---------- buttons, forms, inputs, chat ---------- */
.stButton>button,[data-testid="stFormSubmitButton"]>button{border-radius:12px !important;font-weight:600 !important;border:1px solid rgba(15,81,50,.25) !important;background:linear-gradient(180deg,#fff,#eef6ef) !important;color:var(--em7) !important;box-shadow:0 4px 0 rgba(15,81,50,.25),0 8px 16px rgba(15,81,50,.12) !important;transition:transform .15s,box-shadow .15s !important}
.stButton>button p,[data-testid="stFormSubmitButton"]>button p{color:inherit !important}
.stButton>button:hover,[data-testid="stFormSubmitButton"]>button:hover{transform:translateY(-2px);border-color:var(--gold) !important;box-shadow:0 6px 0 rgba(15,81,50,.28),0 14px 22px rgba(15,81,50,.18) !important}
.stButton>button:active,[data-testid="stFormSubmitButton"]>button:active{transform:translateY(3px);box-shadow:0 1px 0 rgba(15,81,50,.3) !important}
[data-testid="stFormSubmitButton"]>button{background:linear-gradient(135deg,var(--em7),var(--em5)) !important;color:#fff !important;box-shadow:0 4px 0 #083622,0 10px 20px rgba(15,81,50,.3) !important}
[data-testid="stForm"]{background:linear-gradient(145deg,rgba(255,254,250,.96),rgba(251,244,224,.92));backdrop-filter:blur(14px);border-radius:20px;padding:1.6rem;border:1px solid rgba(15,81,50,.18);box-shadow:0 10px 32px rgba(15,81,50,.1),inset 0 1px 0 rgba(255,255,255,.7)}
.stApp input,.stApp textarea,.stApp [data-baseweb="select"]>div{background-color:#fff !important;color:var(--ink) !important;border-radius:10px !important}
.stApp input:focus,.stApp textarea:focus{box-shadow:0 0 0 3px rgba(244,197,66,.55) !important}
[data-testid="stAlert"]{border-radius:14px !important;border-left-width:5px !important}
[data-testid="stChatMessage"]{border-radius:16px !important;background:rgba(255,255,255,.8) !important;border:1px solid rgba(15,81,50,.12);box-shadow:0 6px 18px rgba(11,61,42,.08);margin-bottom:.6rem;color:var(--ink)}

.block-container [data-testid="stExpander"]{background:linear-gradient(145deg,#fffefa,#fbf4e0) !important;border:1px solid rgba(15,81,50,.28) !important;border-left:6px solid var(--em7) !important;border-radius:6px 14px 14px 6px !important;box-shadow:0 6px 16px rgba(11,61,42,.10);margin-bottom:.6rem;transition:box-shadow .3s,border-left-color .3s}
.block-container [data-testid="stExpander"]:hover{box-shadow:0 12px 26px rgba(11,61,42,.2);border-left-color:var(--gold) !important}
.block-container [data-testid="stExpander"] summary,.block-container [data-testid="stExpander"] summary p{color:var(--em7) !important;font-weight:600 !important}
.block-container [data-testid="stExpander"] [data-testid="stMarkdownContainer"] p{color:var(--ink)}
.block-container h3{color:var(--em8) !important;margin-top:1.1rem !important}
.block-container .section-header h3{color:#fff !important;margin-top:0 !important}
.block-container .book-3d-card h3{color:var(--em7) !important;margin-top:.3rem !important}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"]{background:linear-gradient(175deg,#06281b 0%,#0b3d2a 30%,#0f5132 65%,#1e8449 100%) !important;border-right:none !important;box-shadow:4px 0 24px rgba(6,40,27,.35)}
[data-testid="stSidebar"]>div:first-child{background:transparent !important;padding-top:1rem}
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3,[data-testid="stSidebar"] .stMarkdown p,[data-testid="stSidebar"] label,[data-testid="stSidebar"] span,[data-testid="stSidebar"] label p{color:#fff !important}
[data-testid="stSidebar"] h2{font-size:1.3rem !important;margin-bottom:.6rem !important}
[data-testid="stSidebar"] h3{font-size:1.05rem !important;color:var(--gold2) !important}
[data-testid="stSidebar"] [role="radiogroup"] label{background:rgba(255,255,255,.08) !important;border-radius:12px !important;padding:.55rem .9rem !important;margin-bottom:.35rem !important;border:1px solid rgba(255,255,255,.12) !important;transition:all .25s ease !important}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:rgba(255,255,255,.18) !important;border-color:rgba(249,231,159,.5) !important;transform:translateX(4px)}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:linear-gradient(135deg,rgba(249,231,159,.3),rgba(255,255,255,.15)) !important;border-color:var(--gold2) !important;box-shadow:0 4px 14px rgba(0,0,0,.22)}
[data-testid="stSidebar"] [data-testid="stExpander"]{background:rgba(255,255,255,.1) !important;border-radius:14px !important;border:1px solid rgba(255,255,255,.18) !important}
[data-testid="stSidebar"] [data-testid="stExpander"] summary,[data-testid="stSidebar"] [data-testid="stExpander"] p,[data-testid="stSidebar"] [data-testid="stExpander"] li,[data-testid="stSidebar"] [data-testid="stExpander"] strong{color:#fff !important}
[data-testid="stSidebar"] [data-testid="stExpander"] summary{font-weight:600 !important;color:var(--gold2) !important}
[data-testid="stSidebar"] hr{border-color:rgba(255,255,255,.22) !important}
.side-brand{display:flex;align-items:center;gap:.9rem;padding:.4rem .2rem 1rem;border-bottom:1px solid rgba(255,255,255,.2);margin-bottom:1rem}
.side-brand .mw{perspective:300px;width:46px;flex:none}
.side-brand .bk{--w:34px;--h:46px;--d:12px;animation:heroSpin 9s linear infinite}
.side-brand b{display:block;color:#fff;font-size:.95rem;line-height:1.2}
.side-brand small{color:var(--gold2);font-size:.72rem;letter-spacing:.08em}

.ta-out{font-size:1.25rem;font-weight:500;padding:.7rem 1rem;margin:.2rem 0 .6rem;border-radius:12px;background:#fffefa;border:2px dashed var(--em6);color:var(--em8);min-height:2.4rem;word-break:break-word}

@keyframes tileflip{from{transform:rotateX(-90deg);opacity:0}to{transform:rotateX(0);opacity:1}}
.visitors{text-align:center;margin:1.6rem auto 0;padding:1.1rem 1rem 1rem;max-width:520px;border-radius:22px;background:linear-gradient(160deg,#06281b,#0f5132);box-shadow:0 18px 40px rgba(6,40,27,.35),inset 0 0 0 1px rgba(249,231,159,.3)}
.v-label{color:var(--gold2);font-size:.8rem;letter-spacing:.2em;text-transform:uppercase;font-weight:600;margin-bottom:.6rem}
.v-digits{display:flex;justify-content:center;gap:.35rem;perspective:600px}
.v-digits span{width:2.3rem;height:3.1rem;display:flex;align-items:center;justify-content:center;font-family:'Playfair Display','Noto Serif Bengali','Noto Serif Devanagari',serif;font-weight:800;font-size:1.9rem;color:var(--gold);border-radius:8px;background:linear-gradient(180deg,#0b3d2a 0 49%,#06281b 50% 100%);box-shadow:0 5px 0 #021710,inset 0 1px 0 rgba(255,255,255,.18);animation:tileflip .7s cubic-bezier(.2,.8,.2,1) both}
.v-sub{color:rgba(255,255,255,.85);font-size:.85rem;margin-top:.8rem}

/* ---------- footer shelf ---------- */
.custom-footer{text-align:center;color:var(--em7);font-size:.9rem;font-weight:500;padding:1rem 0 .5rem;margin-top:2.2rem}
.shelf{display:flex;align-items:flex-end;justify-content:center;gap:3px;height:74px;border-bottom:9px solid #7a4e1d;border-radius:0 0 6px 6px;box-shadow:0 8px 14px rgba(0,0,0,.15)}
.shelf i{width:17px;border-radius:2px 2px 0 0;transform-origin:bottom;box-shadow:inset -3px 0 0 rgba(0,0,0,.18),inset 0 3px 0 rgba(255,255,255,.25);animation:lean 6s ease-in-out infinite;animation-delay:var(--d)}
.custom-footer p{margin:.9rem 0 0}

/* ---------- responsive + accessibility ---------- */
@media (max-width:760px){
.hero-text{max-width:100%}.hero-book-wrap{display:none}.hero-title{font-size:1.7rem}.hero-college{font-size:1.2rem}.stage{font-size:11px}
.show{height:15rem}.ring .bk{left:-40px;top:-55px;--w:80px;--h:110px;--d:22px;transform:rotateY(calc(var(--i)*45deg)) translateZ(165px)}}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none !important;transition:none !important}}
"""

def _h(s):
  """Collapse HTML to one line so Markdown never mistakes it for a code block."""
  return " ".join(line.strip() for line in s.strip().splitlines())


def book3d(icon, title, c1, c2, cls="", extra=""):
  """A real CSS-3D book (cover, spine, pages) used by the hero, carousel and sidebar."""
  return (
      f'<div class="bk {cls}" style="--c1:{c1};--c2:{c2};{extra}">'
      f'<div class="f"><span>{icon}</span><em>{title}</em></div><div class="k"></div>'
      f'<div class="s"><em>{title}</em></div><div class="p"></div><div class="t"></div><div class="u"></div></div>'
  )


def hero_html(compact=False):
  """Book-exchange stage: books fly through an exchange gate to juniors, rupee coins fly back."""
  palette = [("📕", "#7b1d1d", "#d35400"), ("📗", "#0b3d2a", "#27ae60"), ("📘", "#1a3a6b", "#3498db"),
             ("📙", "#7d4a0a", "#f39c12"), ("📓", "#3b2a6b", "#8e44ad")]
  books = "".join(
      f'<div class="fly" style="--dl:{i * 1.6}s">{book3d(ic, "", c1, c2)}</div>'
      for i, (ic, c1, c2) in enumerate(palette)
  )
  coins = "".join(
      f'<div class="fly rev" style="--dl:{d}s"><div class="coin"><div class="ci"><b>₹</b><u>₹</u></div></div></div>'
      for d in (0.8, 3.5, 6.2)
  )

  def stack(side, items):
    bars = "".join(
        f'<div class="sb" style="--c1:{c1};--c2:{c2};width:{w}%;margin-left:{(100 - w) // 2}%"></div>'
        for c1, c2, w in items
    )
    return f'<div class="stack {side}">{bars}</div>'

  left = stack("l", [("#3b2a6b", "#8e44ad", 88), ("#1a3a6b", "#3498db", 100), ("#7d4a0a", "#f39c12", 92), ("#0b3d2a", "#27ae60", 100)])
  right = stack("r", [("#7b1d1d", "#d35400", 96), ("#0b3d2a", "#27ae60", 100)])
  big = "" if compact else (
      '<div class="hero-book-wrap">'
      + book3d("📚", "Gyaan Setu", "#0b3d2a", "#1e8449", "hero-book")
      + "</div>"
  )
  kicker = "" if compact else '<div class="hero-kicker">Pass it on • Save more • Read together</div>'
  return _h(f"""
    <div class="hero-3d {'compact' if compact else ''}">
      <div class="sky"></div>
      <div class="hero-text">
        {kicker}
        <div class="hero-title">Gyaan Setu</div>
        <div class="hero-subtitle">Textbook Exchange Platform</div>
        <div class="hero-subtitle" style="margin-top:.15rem">Developed &amp; maintained by <b style="color:#f9e79f">Dr. Kisor Mukhopadhyay</b>, Associate Professor</div>
        <div class="hero-college">Prabhu Jagatbandhu College</div>
        <div class="hero-location">Andul-Mouri, Howrah • Pin-711302 &nbsp;|&nbsp; Campus Textbook Exchange Programme</div>
      </div>
      {big}
      <div class="stage" aria-hidden="true">
        <div class="floor"></div>
        <div class="gate"><i></i><i></i><i></i><b></b></div>
        <div class="gate-label">Exchange Hub</div>
        <div class="person l">👩‍🎓</div><div class="cap l">Seniors pass on</div>
        <div class="person r">👨‍🎓</div><div class="cap r">Juniors save</div>
        {left}{right}{books}{coins}
      </div>
    </div>
  """)


def carousel_html():
  subjects = [("⚛️", "Physics", "#0b3d2a", "#27ae60"), ("🧪", "Chemistry", "#1a3a6b", "#3498db"),
              ("➗", "Mathematics", "#7b1d1d", "#d35400"), ("💻", "Computer Sc.", "#3b2a6b", "#8e44ad"),
              ("🌿", "Botany", "#145a32", "#58d68d"), ("🦋", "Zoology", "#7d4a0a", "#f39c12"),
              ("📜", "History", "#5b2c0a", "#b9770e"), ("📊", "Commerce", "#0e4d5c", "#17a2b8")]
  items = "".join(book3d(i, t, c1, c2, extra=f"--i:{n}") for n, (i, t, c1, c2) in enumerate(subjects))
  return _h(f'<div class="show"><div class="ring">{items}</div>'
            '<div class="show-cap">Books of every department • hover to pause</div></div>')


def tilt_card(icon, title, desc, anim="float-anim", minh=200, tag="h3"):
  return _h(f'<div class="tilt"><div class="face book-3d-card" style="min-height:{minh}px">'
            f'<div class="ico {anim}">{icon}</div><{tag}>{title}</{tag}><p>{desc}</p></div></div>')


def set_background(image_file):
  """Optional campus photo; a parchment overlay keeps all text readable on top of it."""
  try:
    with open(image_file, "rb") as f:
      encoded_string = base64.b64encode(f.read()).decode()
    st.markdown(
        "<style>.stApp{background-image:linear-gradient(rgba(205,224,200,.80),rgba(205,224,200,.80)),"
        f'url("data:image/jpeg;base64,{encoded_string}") !important;background-size:cover !important;'
        "background-position:center !important;background-attachment:fixed !important}</style>",
        unsafe_allow_html=True,
    )
  except Exception:
    pass


st.markdown("<style>" + _h(THEME_CSS) + "</style>", unsafe_allow_html=True)
set_background("background.png")


# ==========================================================
# Language support: English / বাংলা / हिन्दी
# All wording lives in I18N_DATA below ("English ||| Bengali ||| Hindi", one per line).
# Edit or add lines there to change or extend translations. No feature logic is touched:
# stored data (book titles, PINs, departments in the sheet...) always stays as entered.
# ==========================================================
import re as _re
from streamlit.delta_generator import DeltaGenerator as _DG

I18N_DATA = r"""
# Format:  English ||| Bengali ||| Hindi      ("= " prefix = whole-string match only)
Gyaan Setu ||| জ্ঞান সেতু ||| ज्ञान सेतु
Textbook Exchange Platform ||| পাঠ্যপুস্তক বিনিময় মঞ্চ ||| पाठ्यपुस्तक विनिमय मंच
Maintained by ||| পরিচালনায় ||| संचालन
Prabhu Jagatbandhu College ||| প্রভু জগদ্বন্ধু কলেজ ||| प्रभु जगद्बंधु कॉलेज
Andul-Mouri ||| আন্দুল-মৌড়ি ||| आंदुल-मौड़ी
Pin-711302 ||| পিন-৭১১৩০২ ||| पिन-711302
Campus Textbook Exchange Programme ||| ক্যাম্পাস পাঠ্যপুস্তক বিনিময় কর্মসূচি ||| कैंपस पाठ्यपुस्तक विनिमय कार्यक्रम
Pass it on • Save more • Read together ||| এগিয়ে দিন • বেশি সাশ্রয় করুন • একসাথে পড়ুন ||| आगे बढ़ाएँ • ज़्यादा बचाएँ • साथ पढ़ें
Pass it on • Save more ||| এগিয়ে দিন • বেশি সাশ্রয় করুন ||| आगे बढ़ाएँ • ज़्यादा बचाएँ
Seniors pass on ||| সিনিয়ররা এগিয়ে দেয় ||| सीनियर आगे बढ़ाते हैं
Juniors save ||| জুনিয়ররা সাশ্রয় করে ||| जूनियर बचत करते हैं
Exchange Hub ||| বিনিময় কেন্দ্র ||| विनिमय केंद्र
Welcome to the official peer-to-peer textbook & reference book marketplace for students. ||| শিক্ষার্থীদের জন্য পাঠ্যবই ও রেফারেন্স বইয়ের অফিসিয়াল পিয়ার-টু-পিয়ার বাজারে স্বাগতম। ||| विद्यार्थियों के लिए पाठ्यपुस्तकों और संदर्भ पुस्तकों के आधिकारिक पीयर-टू-पीयर बाज़ार में आपका स्वागत है।
Pass down your old books to juniors at affordable prices and buy what you need directly from your seniors! ||| পুরনো বই জুনিয়রদের হাতে সাশ্রয়ী দামে তুলে দিন, আর প্রয়োজনীয় বই সরাসরি সিনিয়রদের কাছ থেকে কিনুন! ||| अपनी पुरानी किताबें जूनियर्स को किफ़ायती दाम पर दें और ज़रूरी किताबें सीधे सीनियर्स से खरीदें!
Dr. Kisor Mukhopadhyay ||| ডঃ কিশোর মুখোপাধ্যায় ||| डॉ. किशोर मुखोपाध्याय
All rights reserved. ||| সর্বস্বত্ব সংরক্ষিত। ||| सर्वाधिकार सुरक्षित।
Student Welfare Initiative ||| শিক্ষার্থী কল্যাণ উদ্যোগ ||| विद्यार्थी कल्याण पहल
= Navigation ||| নেভিগেশন ||| नेविगेशन
Quick User Guide ||| দ্রুত ব্যবহার নির্দেশিকা ||| त्वरित उपयोग मार्गदर्शिका
How to Use This App ||| এই অ্যাপ কীভাবে ব্যবহার করবেন ||| इस ऐप का उपयोग कैसे करें
About the Programme ||| কর্মসূচি পরিচিতি ||| कार्यक्रम परिचय
Browse available books ||| উপলব্ধ বই দেখুন ||| उपलब्ध पुस्तकें देखें
List a book for sale ||| বিক্রির জন্য বই তালিকাভুক্ত করুন ||| बिक्री के लिए पुस्तक सूचीबद्ध करें
App reviews and suggestions ||| অ্যাপ রিভিউ ও পরামর্শ ||| ऐप समीक्षा और सुझाव
Frequently Asked Questions ||| সচরাচর জিজ্ঞাসিত প্রশ্ন ||| अक्सर पूछे जाने वाले प्रश्न
1. Browse Available Books ||| ১. উপলব্ধ বই দেখুন ||| 1. उपलब्ध पुस्तकें देखें
Go to **Browse available books** from the main menu. ||| মেইন মেনু থেকে **উপলব্ধ বই দেখুন** -এ যান। ||| मुख्य मेनू से **उपलब्ध पुस्तकें देखें** पर जाएँ।
Use filters (Department, Semester) or search by title/author. ||| ফিল্টার (বিভাগ, সেমিস্টার) ব্যবহার করুন অথবা নাম/লেখক দিয়ে খুঁজুন। ||| फ़िल्टर (विभाग, सेमेस्टर) का उपयोग करें या शीर्षक/लेखक से खोजें।
Click **📱 WhatsApp QR** to scan and chat with the seller instantly. ||| **📱 হোয়াটসঅ্যাপ QR** ক্লিক করে স্ক্যান করুন এবং সঙ্গে সঙ্গে বিক্রেতার সাথে কথা বলুন। ||| **📱 व्हाट्सऐप QR** पर क्लिक करके स्कैन करें और तुरंत विक्रेता से बात करें।
See book photos when sellers have uploaded them! ||| বিক্রেতারা ছবি দিলে বইয়ের ছবিও দেখতে পাবেন! ||| विक्रेता ने फ़ोटो डाली हो तो किताब की तस्वीरें भी देखें!
2. List Your Old Book ||| ২. আপনার পুরনো বই তালিকাভুক্ত করুন ||| 2. अपनी पुरानी किताब सूचीबद्ध करें
Select **List a book for sale**. ||| **বিক্রির জন্য বই তালিকাভুক্ত করুন** বেছে নিন। ||| **बिक्री के लिए पुस्तक सूचीबद्ध करें** चुनें।
Fill out the book details, price, and your contact info. ||| বইয়ের বিবরণ, দাম ও আপনার যোগাযোগের তথ্য পূরণ করুন। ||| पुस्तक का विवरण, कीमत और अपनी संपर्क जानकारी भरें।
**Upload a clear photo** of your book (optional but highly recommended). ||| বইয়ের একটি **স্পষ্ট ছবি আপলোড করুন** (ঐচ্ছিক, তবে খুবই কাম্য)। ||| अपनी किताब की **साफ़ फ़ोटो अपलोड करें** (वैकल्पिक, पर अत्यंत अनुशंसित)।
*Important:* Set a **4-digit PIN** and a **Secret Recovery Word** so you can manage or edit your listing later. ||| *গুরুত্বপূর্ণ:* একটি **৪ সংখ্যার পিন** ও একটি **গোপন পুনরুদ্ধার শব্দ** দিন, যাতে পরে আপনার তালিকা পরিচালনা বা সম্পাদনা করতে পারেন। ||| *महत्वपूर्ण:* एक **4-अंकीय पिन** और एक **गुप्त रिकवरी शब्द** सेट करें ताकि आप बाद में अपनी लिस्टिंग संभाल या संपादित कर सकें।
3. Edit or Mark as Sold ||| ৩. সম্পাদনা করুন বা বিক্রীত চিহ্নিত করুন ||| 3. संपादित करें या बिका हुआ चिह्नित करें
Under **Browse available books**, click **Mark as Sold** or **Edit Listing** on your post. ||| **উপলব্ধ বই দেখুন** -এর নিচে আপনার পোস্টে **বিক্রীত চিহ্নিত করুন** বা **তালিকা সম্পাদনা** ক্লিক করুন। ||| **उपलब्ध पुस्तकें देखें** में अपनी पोस्ट पर **बिका हुआ चिह्नित करें** या **लिस्टिंग संपादित करें** पर क्लिक करें।
Enter your 4-digit PIN to confirm. ||| নিশ্চিত করতে আপনার ৪ সংখ্যার পিন দিন। ||| पुष्टि के लिए अपना 4-अंकीय पिन डालें।
Forgot your PIN? Click **🔄 Forgot PIN?** and use your Secret Recovery Word to generate a new one. ||| পিন ভুলে গেছেন? **🔄 পিন ভুলে গেছেন?** ক্লিক করে গোপন পুনরুদ্ধার শব্দ দিয়ে নতুন পিন তৈরি করুন। ||| पिन भूल गए? **🔄 पिन भूल गए?** पर क्लिक करें और गुप्त रिकवरी शब्द से नया पिन बनाएँ।
4. Read the FAQs ||| ৪. সচরাচর জিজ্ঞাসা পড়ুন ||| 4. अक्सर पूछे जाने वाले प्रश्न पढ़ें
Open the **Frequently Asked Questions** tab for quick answers about listing, photos, PINs and more! ||| তালিকাভুক্তি, ছবি, পিন ইত্যাদি বিষয়ে দ্রুত উত্তরের জন্য **সচরাচর জিজ্ঞাসিত প্রশ্ন** ট্যাব খুলুন! ||| लिस्टिंग, फ़ोटो, पिन आदि के त्वरित उत्तरों के लिए **अक्सर पूछे जाने वाले प्रश्न** टैब खोलें!
Browse Available Text / Reference Books ||| উপলব্ধ পাঠ্য / রেফারেন্স বই দেখুন ||| उपलब्ध पाठ्य / संदर्भ पुस्तकें देखें
No books are currently listed. ||| এখন কোনো বই তালিকাভুক্ত নেই। ||| अभी कोई पुस्तक सूचीबद्ध नहीं है।
No active books available right now. Check back later or list your old book! ||| এই মুহূর্তে কোনো বই উপলব্ধ নেই। পরে আবার দেখুন বা আপনার পুরনো বই তালিকাভুক্ত করুন! ||| अभी कोई पुस्तक उपलब्ध नहीं है। बाद में देखें या अपनी पुरानी किताब सूचीबद्ध करें!
Search by Title, Author, or Institution ||| নাম, লেখক বা প্রতিষ্ঠান দিয়ে খুঁজুন ||| शीर्षक, लेखक या संस्थान से खोजें
Filter by Department ||| বিভাগ অনুযায়ী ফিল্টার ||| विभाग के अनुसार फ़िल्टर
Filter by Semester ||| সেমিস্টার অনুযায়ী ফিল্টার ||| सेमेस्टर के अनुसार फ़िल्टर
Showing ||| &#8203; ||| &#8203;
available book(s) ||| টি বই উপলব্ধ ||| पुस्तकें उपलब्ध
**Department:** ||| **বিভাগ:** ||| **विभाग:**
**Semester:** ||| **সেমিস্টার:** ||| **सेमेस्टर:**
**District:** ||| **জেলা:** ||| **ज़िला:**
**Institution:** ||| **প্রতিষ্ঠান:** ||| **संस्थान:**
**Seller:** ||| **বিক্রেতা:** ||| **विक्रेता:**
Contact: ||| যোগাযোগ: ||| संपर्क:
WhatsApp QR ||| হোয়াটসঅ্যাপ QR ||| व्हाट्सऐप QR
Scan with phone ||| ফোন দিয়ে স্ক্যান করুন ||| फ़ोन से स्कैन करें
>Like New</span> ||| >নতুনের মতো</span> ||| >नई जैसी</span>
>Good</span> ||| >ভালো</span> ||| >अच्छी</span>
>Fair / Heavily Used</span> ||| >মোটামুটি / বেশি ব্যবহৃত</span> ||| >ठीक-ठाक / अधिक उपयोग की हुई</span>
= Like New ||| নতুনের মতো ||| नई जैसी
= Good ||| ভালো ||| अच्छी
= Fair / Heavily Used ||| মোটামুটি / বেশি ব্যবহৃত ||| ठीक-ठाक / अधिक उपयोग की हुई
= All ||| সব ||| सभी
Edit Listing Details ||| তালিকার বিবরণ সম্পাদনা ||| लिस्टिंग का विवरण संपादित करें
Edit Listing ||| তালিকা সম্পাদনা ||| लिस्टिंग संपादित करें
Mark as Sold ||| বিক্রীত চিহ্নিত করুন ||| बिका हुआ चिह्नित करें
Forgot PIN? ||| পিন ভুলে গেছেন? ||| पिन भूल गए?
Enter PIN to Edit: ||| সম্পাদনার জন্য পিন দিন: ||| संपादन के लिए पिन डालें:
Verify & Edit ||| যাচাই করে সম্পাদনা করুন ||| सत्यापित करें और संपादित करें
Incorrect PIN! Action denied. ||| ভুল পিন! কাজটি অনুমোদিত নয়। ||| गलत पिन! कार्रवाई अस्वीकृत।
Incorrect PIN! ||| ভুল পিন! ||| गलत पिन!
Enter Seller PIN: ||| বিক্রেতার পিন দিন: ||| विक्रेता का पिन डालें:
Confirm Sold ||| বিক্রয় নিশ্চিত করুন ||| बिक्री की पुष्टि करें
Book successfully marked as sold! ||| বইটি সফলভাবে বিক্রীত হিসেবে চিহ্নিত হয়েছে! ||| पुस्तक सफलतापूर्वक बिकी हुई चिह्नित हो गई!
Error updating status: ||| স্ট্যাটাস আপডেটে ত্রুটি: ||| स्थिति अपडेट करने में त्रुटि:
Enter your Secret Recovery Word: ||| আপনার গোপন পুনরুদ্ধার শব্দ দিন: ||| अपना गुप्त रिकवरी शब्द डालें:
Set when you listed the book ||| বই তালিকাভুক্ত করার সময় যা দিয়েছিলেন ||| जो किताब सूचीबद्ध करते समय सेट किया था
Regenerate New PIN ||| নতুন পিন তৈরি করুন ||| नया पिन बनाएँ
Verified! Your new 4-digit PIN is: ||| যাচাই সম্পন্ন! আপনার নতুন ৪ সংখ্যার পিন: ||| सत्यापित! आपका नया 4-अंकीय पिन है:
Please save it securely! ||| দয়া করে এটি নিরাপদে সংরক্ষণ করুন! ||| कृपया इसे सुरक्षित रखें!
Error resetting PIN: ||| পিন রিসেটে ত্রুটি: ||| पिन रीसेट करने में त्रुटि:
Incorrect Secret Recovery Word! Access denied. ||| ভুল গোপন পুনরুদ্ধার শব্দ! প্রবেশাধিকার অস্বীকৃত। ||| गलत गुप्त रिकवरी शब्द! प्रवेश अस्वीकृत।
Book Title ||| বইয়ের নাম ||| पुस्तक का शीर्षक
Author / Publisher ||| লেখক / প্রকাশক ||| लेखक / प्रकाशक
Department / Stream ||| বিভাগ / শাখা ||| विभाग / स्ट्रीम
Target Semester ||| লক্ষ্য সেমিস্টার ||| लक्षित सेमेस्टर
Select District ||| জেলা বেছে নিন ||| ज़िला चुनें
= District ||| জেলা ||| ज़िला
Expected Price (₹) ||| প্রত্যাশিত দাম (₹) ||| अपेक्षित कीमत (₹)
Book Condition ||| বইয়ের অবস্থা ||| पुस्तक की स्थिति
Your Full Name ||| আপনার পুরো নাম ||| आपका पूरा नाम
Your WhatsApp Number or Email ||| আপনার হোয়াটসঅ্যাপ নম্বর বা ইমেইল ||| आपका व्हाट्सऐप नंबर या ईमेल
Institution / Other ||| প্রতিষ্ঠান / অন্যান্য ||| संस्थान / अन्य
Update 4-digit PIN ||| ৪ সংখ্যার পিন আপডেট করুন ||| 4-अंकीय पिन अपडेट करें
Update Secret Recovery Word ||| গোপন পুনরুদ্ধার শব্দ আপডেট করুন ||| गुप्त रिकवरी शब्द अपडेट करें
**Update Book Photo** (optional) ||| **বইয়ের ছবি আপডেট করুন** (ঐচ্ছিক) ||| **पुस्तक की फ़ोटो अपडेट करें** (वैकल्पिक)
Upload a new photo of the book ||| বইয়ের নতুন ছবি আপলোড করুন ||| पुस्तक की नई फ़ोटो अपलोड करें
Keep existing photo (if any) ||| বিদ্যমান ছবি রাখুন (যদি থাকে) ||| मौजूदा फ़ोटो रखें (यदि हो)
Save All Changes ||| সব পরিবর্তন সংরক্ষণ করুন ||| सभी बदलाव सहेजें
Listing fully updated successfully! ||| তালিকা সম্পূর্ণভাবে আপডেট হয়েছে! ||| लिस्टिंग पूरी तरह सफलतापूर्वक अपडेट हो गई!
Error updating listing: ||| তালিকা আপডেটে ত্রুটি: ||| लिस्टिंग अपडेट करने में त्रुटि:
Sell Your Old Textbooks / Reference Books ||| আপনার পুরনো পাঠ্য / রেফারেন্স বই বিক্রি করুন ||| अपनी पुरानी पाठ्य / संदर्भ पुस्तकें बेचें
Tip: ||| পরামর্শ: ||| सुझाव:
Upload a clear photo of your book — listings with photos get significantly more responses! ||| আপনার বইয়ের একটি স্পষ্ট ছবি দিন — ছবিসহ তালিকায় অনেক বেশি সাড়া মেলে! ||| अपनी किताब की साफ़ फ़ोटो डालें — फ़ोटो वाली लिस्टिंग को कहीं ज़्यादा प्रतिक्रियाएँ मिलती हैं!
Set a 4-digit PIN to close/edit this listing ||| এই তালিকা বন্ধ/সম্পাদনার জন্য ৪ সংখ্যার পিন দিন ||| इस लिस्टिंग को बंद/संपादित करने के लिए 4-अंकीय पिन सेट करें
e.g. 1234 ||| যেমন ১২৩৪ ||| जैसे 1234
e.g., 9876543210 or email@domain.com ||| যেমন ৯৮৭৬৫৪৩২১০ বা email@domain.com ||| जैसे 9876543210 या email@domain.com
e.g., Prabhu Jagatbandhu College ||| যেমন প্রভু জগদ্বন্ধু কলেজ ||| जैसे प्रभु जगद्बंधु कॉलेज
Set a Secret Recovery Word (for password reset) ||| একটি গোপন পুনরুদ্ধার শব্দ দিন (পিন রিসেটের জন্য) ||| एक गुप्त रिकवरी शब्द सेट करें (पिन रीसेट के लिए)
e.g., your pet's name or secret phrase ||| যেমন আপনার পোষ্যের নাম বা গোপন বাক্য ||| जैसे आपके पालतू का नाम या कोई गुप्त वाक्यांश
**📸 Book Photo** (highly recommended) ||| **📸 বইয়ের ছবি** (খুবই কাম্য) ||| **📸 पुस्तक की फ़ोटो** (अत्यंत अनुशंसित)
Upload a clear photo of the book cover / pages ||| বইয়ের প্রচ্ছদ / পাতার একটি স্পষ্ট ছবি আপলোড করুন ||| पुस्तक के कवर / पन्नों की साफ़ फ़ोटो अपलोड करें
Images are automatically resized & compressed for fast loading. ||| দ্রুত লোডের জন্য ছবি স্বয়ংক্রিয়ভাবে ছোট ও সংকুচিত করা হয়। ||| तेज़ लोडिंग के लिए तस्वीरें अपने-आप छोटी और संपीड़ित हो जाती हैं।
Post Listing ||| তালিকা প্রকাশ করুন ||| लिस्टिंग पोस्ट करें
⚠️ Note: All listings are monitored. Uploading abusive, plagiarized, or inappropriate material will result in a permanent ban and reporting to college authorities. ||| ⚠️ দ্রষ্টব্য: সব তালিকা পর্যবেক্ষণ করা হয়। আপত্তিকর, চুরি করা বা অনুপযুক্ত উপাদান আপলোড করলে স্থায়ী নিষেধাজ্ঞা ও কলেজ কর্তৃপক্ষকে জানানো হবে। ||| ⚠️ ध्यान दें: सभी लिस्टिंग की निगरानी की जाती है। अपमानजनक, चोरी की गई या अनुचित सामग्री डालने पर स्थायी प्रतिबंध लगेगा और कॉलेज प्रशासन को सूचित किया जाएगा।
Please fill in all required fields, including the PIN and Secret Recovery Word. ||| পিন ও গোপন পুনরুদ্ধার শব্দসহ সব আবশ্যিক ঘর পূরণ করুন। ||| कृपया पिन और गुप्त रिकवरी शब्द सहित सभी आवश्यक फ़ील्ड भरें।
⚠️ Your submission contains prohibited or inappropriate language. Please review and try again. ||| ⚠️ আপনার জমা দেওয়া লেখায় নিষিদ্ধ বা অনুপযুক্ত ভাষা আছে। অনুগ্রহ করে দেখে আবার চেষ্টা করুন। ||| ⚠️ आपकी प्रविष्टि में निषिद्ध या अनुचित भाषा है। कृपया जाँचकर फिर कोशिश करें।
Success! Your book has been listed securely with your PIN and Secret Recovery Word. ||| সফল! আপনার বই পিন ও গোপন পুনরুদ্ধার শব্দসহ নিরাপদে তালিকাভুক্ত হয়েছে। ||| सफल! आपकी पुस्तक पिन और गुप्त रिकवरी शब्द के साथ सुरक्षित रूप से सूचीबद्ध हो गई है।
Photo uploaded successfully! ||| ছবি সফলভাবে আপলোড হয়েছে! ||| फ़ोटो सफलतापूर्वक अपलोड हो गई!
Failed to save listing: ||| তালিকা সংরক্ষণ ব্যর্থ: ||| लिस्टिंग सहेजने में विफल:
App Reviews & Modification Suggestions ||| অ্যাপ রিভিউ ও পরিবর্তনের পরামর্শ ||| ऐप समीक्षा और सुधार सुझाव
We'd love to hear your thoughts! Let us know how your experience has been or suggest new features you'd like to see added to this platform. ||| আপনার মতামত জানতে চাই! আপনার অভিজ্ঞতা কেমন হলো জানান বা নতুন কোনো ফিচারের পরামর্শ দিন। ||| हम आपके विचार जानना चाहते हैं! अपना अनुभव बताएँ या इस प्लेटफ़ॉर्म में जोड़ने के लिए नई सुविधाएँ सुझाएँ।
Leave Your Feedback ||| আপনার মতামত দিন ||| अपनी प्रतिक्रिया दें
Your Name / Student ID ||| আপনার নাম / ছাত্র আইডি ||| आपका नाम / छात्र आईडी
Your Department ||| আপনার বিভাগ ||| आपका विभाग
= Rating* ||| রেটিং* ||| रेटिंग*
(5/5 - Excellent) ||| (৫/৫ - চমৎকার) ||| (5/5 - उत्कृष्ट)
(4/5 - Very Good) ||| (৪/৫ - অতি উত্তম) ||| (4/5 - बहुत अच्छा)
(3/5 - Average) ||| (৩/৫ - মোটামুটি) ||| (3/5 - औसत)
(2/5 - Needs Improvement) ||| (২/৫ - উন্নতি প্রয়োজন) ||| (2/5 - सुधार की आवश्यकता)
(1/5 - Poor) ||| (১/৫ - খারাপ) ||| (1/5 - खराब)
Your Review or Suggested Modifications ||| আপনার রিভিউ বা প্রস্তাবিত পরিবর্তন ||| आपकी समीक्षा या सुझाए गए बदलाव
Share what works well or what features should be added... ||| কী ভালো কাজ করছে বা কোন ফিচার যোগ করা উচিত তা জানান... ||| बताएँ क्या अच्छा काम करता है या कौन-सी सुविधाएँ जोड़ी जानी चाहिए...
Submit Review ||| রিভিউ জমা দিন ||| समीक्षा जमा करें
Please fill in your name and review details. ||| অনুগ্রহ করে আপনার নাম ও রিভিউ লিখুন। ||| कृपया अपना नाम और समीक्षा विवरण भरें।
⚠️ Your feedback contains prohibited language. Please revise it. ||| ⚠️ আপনার মতামতে নিষিদ্ধ ভাষা আছে। অনুগ্রহ করে সংশোধন করুন। ||| ⚠️ आपकी प्रतिक्रिया में निषिद्ध भाषा है। कृपया इसे सुधारें।
Thank you! Your review and suggestions have been recorded. ||| ধন্যবাদ! আপনার রিভিউ ও পরামর্শ নথিভুক্ত হয়েছে। ||| धन्यवाद! आपकी समीक्षा और सुझाव दर्ज कर लिए गए हैं।
Failed to submit review: ||| রিভিউ জমা দিতে ব্যর্থ: ||| समीक्षा जमा करने में विफल:
Community Feedback & Suggestions ||| সম্প্রদায়ের মতামত ও পরামর্শ ||| समुदाय की प्रतिक्रियाएँ और सुझाव
No reviews yet. Be the first to share your feedback! ||| এখনো কোনো রিভিউ নেই। প্রথম মতামতটি আপনিই দিন! ||| अभी कोई समीक्षा नहीं है। अपनी प्रतिक्रिया देने वाले पहले व्यक्ति बनें!
About Gyaan Setu ||| জ্ঞান সেতু সম্পর্কে ||| ज्ञान सेतु के बारे में
A student welfare initiative that helps students of West Bengal save money by reusing textbooks & reference books sustainably. ||| একটি শিক্ষার্থী কল্যাণ উদ্যোগ, যা পাঠ্যবই ও রেফারেন্স বই পুনর্ব্যবহারের মাধ্যমে পশ্চিমবঙ্গের শিক্ষার্থীদের অর্থ সাশ্রয়ে সাহায্য করে। ||| एक विद्यार्थी कल्याण पहल जो पाठ्यपुस्तकों और संदर्भ पुस्तकों के टिकाऊ पुनः उपयोग से पश्चिम बंगाल के विद्यार्थियों को पैसे बचाने में मदद करती है।
Books of every department • hover to pause ||| প্রতিটি বিভাগের বই • থামাতে ওপরে কার্সার রাখুন ||| हर विभाग की पुस्तकें • रोकने के लिए ऊपर माउस रखें
<em>Physics</em> ||| <em>পদার্থবিজ্ঞান</em> ||| <em>भौतिकी</em>
<em>Chemistry</em> ||| <em>রসায়ন</em> ||| <em>रसायन</em>
<em>Mathematics</em> ||| <em>গণিত</em> ||| <em>गणित</em>
<em>Computer Sc.</em> ||| <em>কম্পিউটার বিজ্ঞান</em> ||| <em>कंप्यूटर विज्ञान</em>
<em>Botany</em> ||| <em>উদ্ভিদবিদ্যা</em> ||| <em>वनस्पति विज्ञान</em>
<em>Zoology</em> ||| <em>প্রাণিবিদ্যা</em> ||| <em>प्राणि विज्ञान</em>
<em>History</em> ||| <em>ইতিহাস</em> ||| <em>इतिहास</em>
<em>Commerce</em> ||| <em>বাণিজ্য</em> ||| <em>वाणिज्य</em>
Pass It On ||| এগিয়ে দিন ||| आगे बढ़ाएँ
Sell your old semester books to juniors at fair prices and free up your shelf space. ||| আপনার পুরনো সেমিস্টারের বই জুনিয়রদের ন্যায্য দামে বিক্রি করুন এবং তাক খালি করুন। ||| अपनी पुरानी सेमेस्टर की किताबें जूनियर्स को उचित दाम पर बेचें और अलमारी में जगह बनाएँ।
Save Money ||| টাকা বাঁচান ||| पैसे बचाएँ
Buy quality used textbooks directly from seniors — far cheaper than new copies. ||| সিনিয়রদের কাছ থেকে সরাসরি ভালো মানের পুরনো পাঠ্যবই কিনুন — নতুন বইয়ের চেয়ে অনেক সস্তা। ||| सीनियर्स से सीधे अच्छी हालत की पुरानी पाठ्यपुस्तकें खरीदें — नई किताबों से कहीं सस्ती।
Instant Contact ||| তাৎক্ষণিক যোগাযোগ ||| तुरंत संपर्क
Scan the WhatsApp QR on any listing and chat with the seller in seconds. ||| যেকোনো তালিকার হোয়াটসঅ্যাপ QR স্ক্যান করে কয়েক সেকেন্ডে বিক্রেতার সাথে কথা বলুন। ||| किसी भी लिस्टिंग का व्हाट्सऐप QR स्कैन करें और कुछ ही सेकंड में विक्रेता से बात करें।
How It Works ||| কীভাবে কাজ করে ||| यह कैसे काम करता है
List or Browse ||| তালিকাভুক্ত করুন বা দেখুন ||| सूचीबद्ध करें या देखें
Sellers upload book details + photo. Buyers filter by dept / semester. ||| বিক্রেতারা বইয়ের বিবরণ ও ছবি আপলোড করেন। ক্রেতারা বিভাগ / সেমিস্টার দিয়ে ফিল্টার করেন। ||| विक्रेता पुस्तक का विवरण और फ़ोटो अपलोड करते हैं। खरीदार विभाग / सेमेस्टर से फ़िल्टर करते हैं।
Secure PIN ||| নিরাপদ পিন ||| सुरक्षित पिन
Every listing is protected by a 4-digit PIN + secret recovery word. ||| প্রতিটি তালিকা ৪ সংখ্যার পিন ও গোপন পুনরুদ্ধার শব্দ দিয়ে সুরক্ষিত। ||| हर लिस्टिंग 4-अंकीय पिन और गुप्त रिकवरी शब्द से सुरक्षित है।
WhatsApp Connect ||| হোয়াটসঅ্যাপে যোগাযোগ ||| व्हाट्सऐप से संपर्क
One-tap QR code opens a pre-filled chat with the seller. ||| এক ট্যাপের QR কোড বিক্রেতার সাথে আগে থেকে লেখা বার্তাসহ চ্যাট খুলে দেয়। ||| एक टैप का QR कोड विक्रेता के साथ पहले से भरा हुआ चैट खोल देता है।
Mark Sold ||| বিক্রীত চিহ্নিত ||| बिका हुआ चिह्नित
Seller marks the book sold with PIN — listing disappears from browse. ||| বিক্রেতা পিন দিয়ে বইটি বিক্রীত চিহ্নিত করেন — তালিকাটি তালিকা থেকে সরে যায়। ||| विक्रेता पिन से पुस्तक को बिका हुआ चिह्नित करता है — लिस्टिंग सूची से हट जाती है।
How It Works ||| কীভাবে কাজ করে ||| यह कैसे काम करता है
Quick answers about buying, selling and managing books on Gyaan Setu. ||| জ্ঞান সেতুতে বই কেনা, বেচা ও পরিচালনা নিয়ে দ্রুত উত্তর। ||| ज्ञान सेतु पर किताबें खरीदने, बेचने और संभालने के त्वरित उत्तर।
About the platform ||| প্ল্যাটফর্ম সম্পর্কে ||| प्लेटफ़ॉर्म के बारे में
Buying a book ||| বই কেনা ||| किताब खरीदना
Selling a book ||| বই বেচা ||| किताब बेचना
Managing your listing ||| আপনার তালিকা পরিচালনা ||| अपनी लिस्टिंग संभालना
Community ||| সম্প্রদায় ||| समुदाय
What is Gyaan Setu? ||| জ্ঞান সেতু কী? ||| ज्ञान सेतु क्या है?
It is a student welfare initiative maintained by **Prabhu Jagatbandhu College**. It helps students pass down their old textbooks and reference books to juniors at affordable prices, or buy what they need directly from seniors, sustainably. ||| এটি **প্রভু জগদ্বন্ধু কলেজ** পরিচালিত একটি শিক্ষার্থী কল্যাণ উদ্যোগ। এটি শিক্ষার্থীদের পুরনো পাঠ্য ও রেফারেন্স বই জুনিয়রদের সাশ্রয়ী দামে তুলে দিতে, বা প্রয়োজনীয় বই সরাসরি সিনিয়রদের কাছ থেকে টেকসইভাবে কিনতে সাহায্য করে। ||| यह **प्रभु जगद्बंधु कॉलेज** द्वारा संचालित एक विद्यार्थी कल्याण पहल है। यह विद्यार्थियों को अपनी पुरानी पाठ्य और संदर्भ पुस्तकें जूनियर्स को किफ़ायती दाम पर देने, या ज़रूरी किताबें सीधे सीनियर्स से खरीदने में मदद करती है।
Who maintains it and where is the college? ||| কে এটি পরিচালনা করে এবং কলেজটি কোথায়? ||| इसे कौन संचालित करता है और कॉलेज कहाँ है?
The platform is maintained by **Prabhu Jagatbandhu College** (Andul-Mouri, Howrah, Pin-711302) as a student welfare initiative managed by **Dr. Kisor Mukhopadhyay**. ||| প্ল্যাটফর্মটি **প্রভু জগদ্বন্ধু কলেজ** (আন্দুল-মৌড়ি, হাওড়া, পিন-৭১১৩০২) একটি শিক্ষার্থী কল্যাণ উদ্যোগ হিসেবে পরিচালনা করে, যার দায়িত্বে **ডঃ কিশোর মুখোপাধ্যায়**। ||| यह प्लेटफ़ॉर्म **प्रभु जगद्बंधु कॉलेज** (आंदुल-मौड़ी, हावड़ा, पिन-711302) द्वारा एक विद्यार्थी कल्याण पहल के रूप में संचालित है, जिसका प्रबंधन **डॉ. किशोर मुखोपाध्याय** करते हैं।
How many departments are covered? ||| কতগুলি বিভাগ অন্তর্ভুক্ত? ||| कितने विभाग शामिल हैं?
Open **Browse available books** from the sidebar. Filter listings by department or semester, or search by title or author. When you find a book you like, use the **📱 WhatsApp QR** button to contact the seller. ||| সাইডবার থেকে **উপলব্ধ বই দেখুন** খুলুন। বিভাগ বা সেমিস্টার দিয়ে ফিল্টার করুন, বা নাম/লেখক দিয়ে খুঁজুন। পছন্দের বই পেলে বিক্রেতার সাথে যোগাযোগ করতে **📱 হোয়াটসঅ্যাপ QR** বোতাম ব্যবহার করুন। ||| साइडबार से **उपलब्ध पुस्तकें देखें** खोलें। विभाग या सेमेस्टर से लिस्टिंग फ़िल्टर करें, या शीर्षक/लेखक से खोजें। पसंद की किताब मिलने पर विक्रेता से संपर्क के लिए **📱 व्हाट्सऐप QR** बटन का उपयोग करें।
How do I find and buy a book? ||| আমি কীভাবে বই খুঁজব ও কিনব? ||| मैं किताब कैसे ढूँढूँ और खरीदूँ?
How do I contact a seller? ||| বিক্রেতার সাথে কীভাবে যোগাযোগ করব? ||| मैं विक्रेता से कैसे संपर्क करूँ?
Click the **📱 WhatsApp QR** button next to any listing. It generates a QR code with a pre-filled message. Scan it with your phone camera to chat directly with the seller on WhatsApp. ||| যেকোনো তালিকার পাশের **📱 হোয়াটসঅ্যাপ QR** বোতামে ক্লিক করুন। এটি আগে থেকে লেখা বার্তাসহ একটি QR কোড তৈরি করে। ফোনের ক্যামেরায় স্ক্যান করে সরাসরি হোয়াটসঅ্যাপে বিক্রেতার সাথে কথা বলুন। ||| किसी भी लिस्टिंग के बगल में **📱 व्हाट्सऐप QR** बटन पर क्लिक करें। यह पहले से भरे संदेश वाला QR कोड बनाता है। फ़ोन कैमरे से स्कैन करके सीधे व्हाट्सऐप पर विक्रेता से बात करें।
Can I see what the book actually looks like? ||| বইটি আসলে কেমন দেখতে তা কি দেখা যায়? ||| क्या मैं देख सकता/सकती हूँ कि किताब असल में कैसी है?
Many listings include a photo of the actual book. Sellers upload these themselves, so look for the picture on the left of each listing. ||| অনেক তালিকায় আসল বইয়ের ছবি থাকে। বিক্রেতারা নিজেরাই এগুলি আপলোড করেন, তাই প্রতিটি তালিকার বাঁ দিকে ছবিটি দেখুন। ||| कई लिस्टिंग में असली किताब की फ़ोटो होती है। विक्रेता इन्हें खुद अपलोड करते हैं, इसलिए हर लिस्टिंग के बाईं ओर तस्वीर देखें।
How do I list a book for sale? ||| বিক্রির জন্য বই কীভাবে তালিকাভুক্ত করব? ||| बिक्री के लिए किताब कैसे सूचीबद्ध करूँ?
Go to **List a book for sale** in the sidebar. Fill in your book details and price, add your WhatsApp number or email, set a 4-digit PIN with a Secret Recovery Word, and optionally upload a clear photo of the book. ||| সাইডবারে **বিক্রির জন্য বই তালিকাভুক্ত করুন** -এ যান। বইয়ের বিবরণ ও দাম দিন, হোয়াটসঅ্যাপ নম্বর বা ইমেইল দিন, গোপন পুনরুদ্ধার শব্দসহ ৪ সংখ্যার পিন ঠিক করুন, এবং চাইলে বইয়ের একটি স্পষ্ট ছবি আপলোড করুন। ||| साइडबार में **बिक्री के लिए पुस्तक सूचीबद्ध करें** पर जाएँ। पुस्तक का विवरण और कीमत भरें, व्हाट्सऐप नंबर या ईमेल दें, गुप्त रिकवरी शब्द के साथ 4-अंकीय पिन सेट करें, और चाहें तो किताब की साफ़ फ़ोटो अपलोड करें।
Is a photo required? ||| ছবি কি আবশ্যিক? ||| क्या फ़ोटो ज़रूरी है?
No, a photo is optional, but a clear photo makes your listing much more attractive to buyers. ||| না, ছবি ঐচ্ছিক, তবে স্পষ্ট ছবি আপনার তালিকাকে ক্রেতাদের কাছে অনেক বেশি আকর্ষণীয় করে। ||| नहीं, फ़ोटो वैकल्पिक है, पर साफ़ फ़ोटो आपकी लिस्टिंग को खरीदारों के लिए कहीं अधिक आकर्षक बनाती है।
Why do I need a PIN and a Secret Recovery Word? ||| পিন ও গোপন পুনরুদ্ধার শব্দ কেন দরকার? ||| पिन और गुप्त रिकवरी शब्द क्यों ज़रूरी हैं?
They protect your listing. Only someone who knows the 4-digit PIN can edit your listing or mark it as sold. The Secret Recovery Word lets you get a new PIN if you forget it. ||| এগুলি আপনার তালিকা সুরক্ষিত রাখে। ৪ সংখ্যার পিন যিনি জানেন কেবল তিনিই তালিকা সম্পাদনা করতে বা বিক্রীত চিহ্নিত করতে পারেন। পিন ভুলে গেলে গোপন পুনরুদ্ধার শব্দ দিয়ে নতুন পিন পাওয়া যায়। ||| ये आपकी लिस्टिंग की सुरक्षा करते हैं। केवल 4-अंकीय पिन जानने वाला ही लिस्टिंग संपादित कर सकता है या उसे बिका हुआ चिह्नित कर सकता है। पिन भूलने पर गुप्त रिकवरी शब्द से नया पिन मिल जाता है।
I forgot my PIN. What should I do? ||| আমি পিন ভুলে গেছি। কী করব? ||| मैं पिन भूल गया/गई हूँ। क्या करूँ?
Go to **Browse available books**, click **Mark as Sold** or **Edit Listing** on your book, and then click **🔄 Forgot PIN?**. Enter your Secret Recovery Word and a new PIN is generated automatically. ||| **উপলব্ধ বই দেখুন** -এ গিয়ে আপনার বইয়ে **বিক্রীত চিহ্নিত করুন** বা **তালিকা সম্পাদনা** ক্লিক করুন, তারপর **🔄 পিন ভুলে গেছেন?** ক্লিক করুন। গোপন পুনরুদ্ধার শব্দ দিলে স্বয়ংক্রিয়ভাবে নতুন পিন তৈরি হবে। ||| **उपलब्ध पुस्तकें देखें** में जाकर अपनी किताब पर **बिका हुआ चिह्नित करें** या **लिस्टिंग संपादित करें** क्लिक करें, फिर **🔄 पिन भूल गए?** पर क्लिक करें। गुप्त रिकवरी शब्द डालते ही नया पिन अपने-आप बन जाएगा।
How do I mark a book as sold? ||| বই বিক্রীত হিসেবে কীভাবে চিহ্নিত করব? ||| किताब को बिका हुआ कैसे चिह्नित करूँ?
In **Browse available books**, click **Mark as Sold** on your listing and enter your 4-digit seller PIN. The listing is then updated and no longer shows as available. ||| **উপলব্ধ বই দেখুন** -এ আপনার তালিকায় **বিক্রীত চিহ্নিত করুন** ক্লিক করে ৪ সংখ্যার বিক্রেতা পিন দিন। এরপর তালিকা আপডেট হয় এবং আর উপলব্ধ হিসেবে দেখায় না। ||| **उपलब्ध पुस्तकें देखें** में अपनी लिस्टिंग पर **बिका हुआ चिह्नित करें** क्लिक करें और अपना 4-अंकीय विक्रेता पिन डालें। इसके बाद लिस्टिंग अपडेट हो जाती है और उपलब्ध के रूप में नहीं दिखती।
How do I change the details or photo of my listing? ||| আমার তালিকার বিবরণ বা ছবি কীভাবে বদলাব? ||| अपनी लिस्टिंग का विवरण या फ़ोटो कैसे बदलूँ?
Click **Edit Listing** on your post in **Browse available books** and enter your 4-digit PIN to confirm. You can then update the details and photo. ||| **উপলব্ধ বই দেখুন** -এ আপনার পোস্টে **তালিকা সম্পাদনা** ক্লিক করে নিশ্চিত করতে ৪ সংখ্যার পিন দিন। তারপর বিবরণ ও ছবি আপডেট করতে পারবেন। ||| **उपलब्ध पुस्तकें देखें** में अपनी पोस्ट पर **लिस्टिंग संपादित करें** क्लिक करें और पुष्टि के लिए 4-अंकीय पिन डालें। फिर आप विवरण और फ़ोटो अपडेट कर सकते हैं।
What are the community rules? ||| সম্প্রদায়ের নিয়ম কী? ||| समुदाय के नियम क्या हैं?
All listings are monitored. Abusive, plagiarized or inappropriate material is not allowed and may lead to a permanent ban and reporting to college authorities. ||| সব তালিকা পর্যবেক্ষণ করা হয়। আপত্তিকর, চুরি করা বা অনুপযুক্ত উপাদান অনুমোদিত নয় এবং এর ফলে স্থায়ী নিষেধাজ্ঞা ও কলেজ কর্তৃপক্ষকে জানানো হতে পারে। ||| सभी लिस्टिंग की निगरानी की जाती है। अपमानजनक, चोरी की गई या अनुचित सामग्री की अनुमति नहीं है और इस पर स्थायी प्रतिबंध तथा कॉलेज प्रशासन को सूचना दी जा सकती है।
How can I give feedback or suggest an improvement? ||| আমি কীভাবে মতামত বা উন্নতির পরামর্শ দেব? ||| मैं प्रतिक्रिया या सुधार का सुझाव कैसे दूँ?
Open **App reviews and suggestions** from the sidebar to rate the app and share your ideas with the community. ||| অ্যাপটির রেটিং দিতে ও আপনার ভাবনা সবার সাথে ভাগ করতে সাইডবার থেকে **অ্যাপ রিভিউ ও পরামর্শ** খুলুন। ||| ऐप को रेटिंग देने और अपने विचार समुदाय से साझा करने के लिए साइडबार से **ऐप समीक्षा और सुझाव** खोलें।
Still have a question? ||| আরও কোনো প্রশ্ন আছে? ||| अभी भी कोई प्रश्न है?

departments are listed on the platform, covering Science, Arts, Commerce and professional courses like BBA and Law. You can see them all when listing or filtering books. ||| টি বিভাগ প্ল্যাটফর্মে তালিকাভুক্ত, যার মধ্যে বিজ্ঞান, কলা, বাণিজ্য এবং বিবিএ ও আইনের মতো পেশাগত কোর্স রয়েছে। বই তালিকাভুক্ত বা ফিল্টার করার সময় সবগুলি দেখতে পাবেন। ||| विभाग प्लेटफ़ॉर्म पर सूचीबद्ध हैं, जिनमें विज्ञान, कला, वाणिज्य और बीबीए व विधि जैसे पेशेवर पाठ्यक्रम शामिल हैं। किताब सूचीबद्ध या फ़िल्टर करते समय आप सभी देख सकते हैं।
Share it on the <em>App reviews and suggestions</em> page and it will reach the platform maintainers. ||| <em>অ্যাপ রিভিউ ও পরামর্শ</em> পাতায় আপনার প্রশ্ন জানান, তা প্ল্যাটফর্ম পরিচালকদের কাছে পৌঁছাবে। ||| <em>ऐप समीक्षा और सुझाव</em> पृष्ठ पर अपना प्रश्न साझा करें, वह प्लेटफ़ॉर्म संचालकों तक पहुँचेगा।
# --- semesters ---
1st Semester ||| ১ম সেমিস্টার ||| पहला सेमेस्टर
2nd Semester ||| ২য় সেমিস্টার ||| दूसरा सेमेस्टर
3rd Semester ||| ৩য় সেমিস্টার ||| तीसरा सेमेस्टर
4th Semester ||| ৪র্থ সেমিস্টার ||| चौथा सेमेस्टर
5th Semester ||| ৫ম সেমিস্টার ||| पाँचवाँ सेमेस्टर
6th Semester ||| ৬ষ্ঠ সেমিস্টার ||| छठा सेमेस्टर
7th Semester ||| ৭ম সেমিস্টার ||| सातवाँ सेमेस्टर
8th Semester ||| ৮ম সেমিস্টার ||| आठवाँ सेमेस्टर
# --- districts (names inside text are translated too) ---
Alipurduar ||| আলিপুরদুয়ার ||| अलीपुरद्वार
Arambagh ||| আরামবাগ ||| आरामबाग
Bankura ||| বাঁকুড়া ||| बाँकुड़ा
Basirhat ||| বসিরহাট ||| बशीरहाट
Birbhum ||| বীরভূম ||| बीरभूम
Cooch Behar ||| কোচবিহার ||| कूचबिहार
Dakshin Dinajpur ||| দক্ষিণ দিনাজপুর ||| दक्षिण दिनाजपुर
Darjeeling ||| দার্জিলিং ||| दार्जिलिंग
Hooghly ||| হুগলি ||| हुगली
Howrah ||| হাওড়া ||| हावड़ा
Jalpaiguri ||| জলপাইগুড়ি ||| जलपाईगुड़ी
Jangipur ||| জঙ্গিপুর ||| जंगीपुर
Jhargram ||| ঝাড়গ্রাম ||| झाड़ग्राम
Kalimpong ||| কালিম্পং ||| कालिम्पोंग
Kolkata ||| কলকাতা ||| कोलकाता
Malda ||| মালদা ||| मालदा
Murshidabad ||| মুর্শিদাবাদ ||| मुर्शिदाबाद
Nadia ||| নদিয়া ||| नदिया
North 24 Parganas ||| উত্তর ২৪ পরগনা ||| उत्तर 24 परगना
Paschim Bardhaman ||| পশ্চিম বর্ধমান ||| पश्चिम बर्धमान
Paschim Medinipur ||| পশ্চিম মেদিনীপুর ||| पश्चिम मेदिनीपुर
Purba Bardhaman ||| পূর্ব বর্ধমান ||| पूर्व बर्धमान
Purba Medinipur ||| পূর্ব মেদিনীপুর ||| पूर्व मेदिनीपुर
Purulia ||| পুরুলিয়া ||| पुरुलिया
South 24 Parganas ||| দক্ষিণ ২৪ পরগনা ||| दक्षिण 24 परगना
Sundarban ||| সুন্দরবন ||| सुंदरबन
Uttar Dinajpur ||| উত্তর দিনাজপুর ||| उत्तर दिनाजपुर
# --- departments (whole-string match, so book titles are never altered) ---
= Physics ||| পদার্থবিজ্ঞান ||| भौतिकी
= Mathematics ||| গণিত ||| गणित
= Chemistry ||| রসায়ন ||| रसायन विज्ञान
= Computer Science ||| কম্পিউটার বিজ্ঞান ||| कंप्यूटर विज्ञान
= Zoology ||| প্রাণিবিদ্যা ||| प्राणि विज्ञान
= Botany ||| উদ্ভিদবিদ্যা ||| वनस्पति विज्ञान
= Anthropology ||| নৃবিজ্ঞান ||| मानव विज्ञान
= Food & Nutrition ||| খাদ্য ও পুষ্টি ||| खाद्य एवं पोषण
= Electronics ||| ইলেকট্রনিক্স ||| इलेक्ट्रॉनिक्स
= Bengali ||| বাংলা ||| बांग्ला
= English ||| ইংরেজি ||| अंग्रेज़ी
= History ||| ইতিহাস ||| इतिहास
= Geography ||| ভূগোল ||| भूगोल
= Philosophy ||| দর্শন ||| दर्शनशास्त्र
= Physical Education ||| শারীরশিক্ষা ||| शारीरिक शिक्षा
= Sanskrit ||| সংস্কৃত ||| संस्कृत
= Education ||| শিক্ষাবিজ্ঞান ||| शिक्षा शास्त्र
= Sociology ||| সমাজবিজ্ঞান ||| समाजशास्त्र
= Psychology ||| মনোবিজ্ঞান ||| मनोविज्ञान
= Microbiology ||| অণুজীববিজ্ঞান ||| सूक्ष्मजीव विज्ञान
= Biotechnology / Biochemistry ||| জৈবপ্রযুক্তি / জৈব রসায়ন ||| जैव प्रौद्योगिकी / जैव रसायन
= Environmental Science ||| পরিবেশবিজ্ঞান ||| पर्यावरण विज्ञान
= Statistics ||| পরিসংখ্যান ||| सांख्यिकी
= Geology ||| ভূতত্ত্ব ||| भूविज्ञान
= Journalism & Mass Communication ||| সাংবাদিকতা ও গণযোগাযোগ ||| पत्रकारिता एवं जनसंचार
= Library & Information Science ||| গ্রন্থাগার ও তথ্যবিজ্ঞান ||| पुस्तकालय एवं सूचना विज्ञान
= Urdu ||| উর্দু ||| उर्दू
= Hindi ||| হিন্দি ||| हिन्दी
= Arabic ||| আরবি ||| अरबी
= Law / B.A. LL.B. ||| আইন / বি.এ. এল.এল.বি. ||| विधि / बी.ए. एल.एल.बी.
= Business Administration (BBA) ||| ব্যবসা প্রশাসন (বিবিএ) ||| व्यवसाय प्रशासन (बीबीए)
= Commerce / Accountancy ||| বাণিজ্য / হিসাবশাস্ত্র ||| वाणिज्य / लेखा शास्त्र
= General / Other ||| সাধারণ / অন্যান্য ||| सामान्य / अन्य
Error loading initial data: ||| প্রাথমিক ডেটা লোড করতে ত্রুটি: ||| प्रारंभिक डेटा लोड करने में त्रुटि:
Typing assistant — write this in Bengali or Hindi (optional) ||| টাইপিং সহায়ক — এটি বাংলা বা হিন্দিতে লিখুন (ঐচ্ছিক) ||| टाइपिंग सहायक — इसे बांग्ला या हिन्दी में लिखें (वैकल्पिक)
Type the text in English, choose how to convert it, then pick the right word from each list. Finally choose the field and press the button — the text is filled into the form below. ||| ইংরেজিতে লিখুন, রূপান্তরের পদ্ধতি বেছে নিন, তারপর প্রতিটি তালিকা থেকে সঠিক শব্দটি নির্বাচন করুন। শেষে ঘর বেছে বোতাম চাপুন — লেখাটি নিচের ফর্মে বসে যাবে। ||| अंग्रेज़ी में लिखें, रूपांतरण का तरीका चुनें, फिर हर सूची से सही शब्द चुनें। अंत में फ़ील्ड चुनकर बटन दबाएँ — पाठ नीचे के फ़ॉर्म में भर जाएगा।
Write in ||| যে ভাষায় লিখবেন ||| किस भाषा में लिखें
How to convert ||| রূপান্তরের পদ্ধতি ||| रूपांतरण का तरीका
Sound (phonetic) ||| উচ্চারণ অনুযায়ী (ফোনেটিক) ||| उच्चारण के अनुसार (फ़ोनेटिक)
Meaning (translate) ||| অর্থ অনুযায়ী (অনুবাদ) ||| अर्थ के अनुसार (अनुवाद)
Type in English ||| ইংরেজিতে লিখুন ||| अंग्रेज़ी में लिखें
e.g., Engineering Physics ||| যেমন: Engineering Physics ||| जैसे: Engineering Physics
Pick the right word for each: ||| প্রতিটির জন্য সঠিক শব্দটি বেছে নিন: ||| हर शब्द के लिए सही विकल्प चुनें:
Your text: ||| আপনার লেখা: ||| आपका पाठ:
Put this text in ||| এই লেখাটি বসান ||| यह पाठ यहाँ भरें
Use this text ||| এই লেখাটি ব্যবহার করুন ||| यह पाठ उपयोग करें
Text placed in the form below. ||| লেখাটি নিচের ফর্মে বসানো হয়েছে। ||| पाठ नीचे के फ़ॉर्म में भर दिया गया है।
Could not reach the online conversion service. You can still type directly in the form fields. ||| অনলাইন রূপান্তর পরিষেবায় পৌঁছানো যায়নি। আপনি সরাসরি ফর্মের ঘরেই লিখতে পারেন। ||| ऑनलाइन रूपांतरण सेवा तक नहीं पहुँच सके। आप सीधे फ़ॉर्म के फ़ील्ड में लिख सकते हैं।
Suggestions come from Google's online tools. Please check the spelling before posting. ||| প্রস্তাবগুলি গুগলের অনলাইন টুল থেকে আসে। পোস্ট করার আগে বানান দেখে নিন। ||| सुझाव गूगल के ऑनलाइन टूल से आते हैं। पोस्ट करने से पहले वर्तनी जाँच लें।
Developed &amp; maintained by ||| নির্মাণ ও পরিচালনায় ||| विकसित एवं संचालित:
Developed & maintained by ||| নির্মাণ ও পরিচালনায় ||| विकसित एवं संचालित:
Associate Professor ||| সহযোগী অধ্যাপক ||| एसोसिएट प्रोफ़ेसर
Visitors ||| দর্শনার্থী ||| आगंतुक
You are visitor number ||| আপনি দর্শনার্থী নম্বর ||| आप आगंतुक संख्या
Thank you for visiting Gyaan Setu! ||| জ্ঞান সেতু দেখতে আসার জন্য ধন্যবাদ! ||| ज्ञान सेतु पर आने के लिए धन्यवाद!
"""

_LANG_OPTIONS = ["English", "বাংলা", "हिन्दी"]


def _load_i18n():
  exact, phrases = {}, []
  for raw in I18N_DATA.strip().splitlines():
    raw = raw.strip()
    if not raw or raw.startswith("#"):
      continue
    is_exact = raw.startswith("= ")
    parts = [x.strip() for x in (raw[2:] if is_exact else raw).split("|||")]
    if len(parts) != 3:
      continue
    if is_exact:
      exact[parts[0]] = (parts[1], parts[2])
    else:
      phrases.append(parts)
  phrases.sort(key=lambda x: -len(x[0]))
  compiled = [(_re.compile(r"\s+".join(_re.escape(w) for w in en.split())), bn, hi) for en, bn, hi in phrases]
  return exact, compiled


_I18N_EXACT, _I18N_PHRASES = _load_i18n()


def _lang_index():
  lang = st.session_state.get("lang_value", "English")
  return {"বাংলা": 0, "हिन्दी": 1}.get(lang)


def tr(text):
  """Translate a UI string into the chosen language (English passes through unchanged)."""
  idx = _lang_index()
  if idx is None or not isinstance(text, str) or not text.strip() or text.lstrip().startswith("<style"):
    return text
  core = text.strip()
  if core in _I18N_EXACT:
    return text.replace(core, _I18N_EXACT[core][idx])
  out = text
  for pattern, bn, hi in _I18N_PHRASES:
    out = pattern.sub(lambda m, r=(hi if idx else bn): r, out)
  return out


_TR_FUNCS = ["markdown", "caption", "subheader", "header", "title", "success", "info", "warning", "error",
             "button", "form_submit_button", "text_input", "text_area", "number_input", "selectbox", "radio",
             "file_uploader", "expander", "checkbox", "write", "image"]


def _wrap_translating(fn, name, skip):
  def wrapper(*args, **kwargs):
    if _lang_index() is None:
      return fn(*args, **kwargs)
    args = list(args)
    if name == "write":
      args = [tr(a) if isinstance(a, str) else a for a in args]
    elif name != "image" and len(args) > skip and isinstance(args[skip], str):
      args[skip] = tr(args[skip])
    for key in ("placeholder", "help", "caption"):
      if isinstance(kwargs.get(key), str):
        kwargs[key] = tr(kwargs[key])
    label = args[skip] if len(args) > skip else ""
    if name in ("selectbox", "radio") and not str(label).startswith("🌐"):
      base = kwargs.get("format_func") or str
      kwargs["format_func"] = lambda o, _b=base: tr(_b(o))
    return fn(*args, **kwargs)
  return wrapper


def _install_translation():
  originals = st.__dict__.setdefault("_gs_originals", {})
  for name in _TR_FUNCS:
    originals.setdefault((name, "module"), getattr(st, name))
    originals.setdefault((name, "class"), getattr(_DG, name))
    setattr(st, name, _wrap_translating(originals[(name, "module")], name, 0))
    setattr(_DG, name, _wrap_translating(originals[(name, "class")], name, 1))


_install_translation()


# ==========================================================
# Typing assistant (Bengali / Hindi mode only): lets a seller write listing text in
# Bengali or Hindi by (a) phonetic conversion of English letters or (b) translation,
# choosing the right word from a drop-down for every word. Uses Google's online tools;
# if they cannot be reached the form still works with normal typing.
# ==========================================================
import html as _html
import json as _json
import urllib.parse as _urlparse
import urllib.request as _urlreq


@st.cache_data(ttl=3600, show_spinner=False)
def _fetch_json(url):
  req = _urlreq.Request(url, headers={"User-Agent": "Mozilla/5.0"})
  with _urlreq.urlopen(req, timeout=5) as resp:
    return _json.loads(resp.read().decode("utf-8"))


def _unique(items):
  seen, out = set(), []
  for item in items:
    if isinstance(item, str) and item.strip() and item not in seen:
      seen.add(item)
      out.append(item)
  return out


def phonetic_options(word, code):
  """English letters -> native-script spellings (e.g. 'ami' -> আমি)."""
  query = _urlparse.urlencode({"text": word, "ime": f"transliteration_en_{code}", "num": 6,
                               "cp": 0, "cs": 1, "ie": "utf-8", "oe": "utf-8", "app": "demopage"})
  data = _fetch_json("https://inputtools.google.com/request?" + query)
  if data and data[0] == "SUCCESS":
    return _unique(data[1][0][1])
  return []


def meaning_options(word, code):
  """English word -> translated words (main translation first, then alternatives)."""
  query = _urlparse.urlencode([("client", "gtx"), ("sl", "en"), ("tl", code),
                               ("dt", "t"), ("dt", "bd"), ("dt", "at"), ("q", word)])
  data = _fetch_json("https://translate.googleapis.com/translate_a/single?" + query)
  found = []
  try:
    found.append("".join(seg[0] for seg in data[0] if seg and seg[0]))
  except Exception:
    pass
  try:
    for entry in data[1] or []:
      found += list(entry[1])
  except Exception:
    pass
  try:
    for item in data[5] or []:
      for alt in item[2] or []:
        found.append(alt[0])
  except Exception:
    pass
  return _unique(found)


def _fill_field(field_key, value, done_key):
  st.session_state[field_key] = value
  st.session_state[done_key] = True


def typing_assistant(fields, prefix):
  """fields: {form label: session key of the form widget}."""
  ui_lang = st.session_state.get("lang_value", "English")
  if ui_lang == "English":
    return
  raw_selectbox = st.__dict__["_gs_originals"][("selectbox", "module")]  # keep English words untranslated
  with st.expander("✍️ Typing assistant — write this in Bengali or Hindi (optional)"):
    st.caption("Type the text in English, choose how to convert it, then pick the right word from each list. "
               "Finally choose the field and press the button — the text is filled into the form below.")
    c1, c2 = st.columns(2)
    with c1:
      target = st.radio("Write in", ["বাংলা", "हिन्दी"], index=0 if ui_lang == "বাংলা" else 1,
                        horizontal=True, key=f"{prefix}_ta_lang")
    with c2:
      mode = st.radio("How to convert", ["Sound (phonetic)", "Meaning (translate)"],
                      horizontal=True, key=f"{prefix}_ta_mode")
    code = "bn" if target == "বাংলা" else "hi"
    use_sound = mode.startswith("Sound")
    source = st.text_input("Type in English", key=f"{prefix}_ta_src", placeholder="e.g., Engineering Physics")
    words = source.split()[:12]
    if words:
      st.markdown("**" + "Pick the right word for each:" + "**")
      cols = st.columns(3)
      chosen, failed = [], False
      for i, word in enumerate(words):
        try:
          options = (phonetic_options if use_sound else meaning_options)(word, code) if any(c.isalpha() for c in word) else []
        except Exception:
          options, failed = [], True
        options = _unique(options + [word])  # the English word is always kept as the last choice
        with cols[i % 3]:
          chosen.append(raw_selectbox(word, options, key=f"{prefix}_ta_w{i}_{code}_{int(use_sound)}_{word}"))
      if failed:
        st.warning("Could not reach the online conversion service. You can still type directly in the form fields.")
      composed = " ".join(chosen)
      st.markdown("**" + "Your text:" + "**")
      st.markdown(f'<div class="ta-out">{_html.escape(composed)}</div>', unsafe_allow_html=True)
      d1, d2 = st.columns([2, 1])
      with d1:
        field_label = st.selectbox("Put this text in", list(fields.keys()), key=f"{prefix}_ta_field")
      with d2:
        st.markdown("<div style='height:1.9rem'></div>", unsafe_allow_html=True)
        st.button("✅ Use this text", key=f"{prefix}_ta_use", on_click=_fill_field,
                  args=(fields[field_label], composed, f"{prefix}_ta_done"))
      st.caption("Suggestions come from Google's online tools. Please check the spelling before posting.")
    if st.session_state.pop(f"{prefix}_ta_done", False):
      st.success("Text placed in the form below.")


# --- Direct Google Sheets Connection Setup ---
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

wb_districts = [
    "Alipurduar",
    "Arambagh",
    "Bankura",
    "Basirhat",
    "Birbhum",
    "Cooch Behar",
    "Dakshin Dinajpur",
    "Darjeeling",
    "Hooghly",
    "Howrah",
    "Jalpaiguri",
    "Jangipur",
    "Jhargram",
    "Kalimpong",
    "Kolkata",
    "Malda",
    "Murshidabad",
    "Nadia",
    "North 24 Parganas",
    "Paschim Bardhaman",
    "Paschim Medinipur",
    "Purba Bardhaman",
    "Purba Medinipur",
    "Purulia",
    "South 24 Parganas",
    "Sundarban",
    "Uttar Dinajpur",
]

departments_list = sorted([
    "Physics",
    "Mathematics",
    "Chemistry",
    "Computer Science",
    "Zoology",
    "Botany",
    "Anthropology",
    "Food & Nutrition",
    "Electronics",
    "Bengali",
    "English",
    "History",
    "Geography",
    "Philosophy",
    "Physical Education",
    "Sanskrit",
    "Education",
    "Sociology",
    "Psychology",
    "Microbiology",
    "Biotechnology / Biochemistry",
    "Environmental Science",
    "Statistics",
    "Geology",
    "Journalism & Mass Communication",
    "Library & Information Science",
    "Urdu",
    "Hindi",
    "Arabic",
    "Law / B.A. LL.B.",
    "Business Administration (BBA)",
    "Commerce / Accountancy",
    "General / Other",
])

semesters_list = [
    "1st Semester",
    "2nd Semester",
    "3rd Semester",
    "4th Semester",
    "5th Semester",
    "6th Semester",
    "7th Semester",
    "8th Semester",
]


def contains_profanity(text):
  banned_words = [
      "sex",
      "porn",
      "xxx",
      "adult",
      "nude",
      "erotic",
      "gangbang",
      "rape",
      "slut",
      "whore",
      "fuck",
      "shit",
      "bitch",
  ]
  text_lower = text.lower()
  for word in banned_words:
    if word in text_lower:
      return True
  return False


# --- Visitor counter: one visit per browser session, stored in a "Visitors" worksheet ---
VISITOR_COUNT_OFFSET = 0  # add earlier visits here if you already have a count from before this feature


def register_visit_and_get_total():
  """Records this session once (a timestamp row) and returns the running total, or None if unavailable."""
  if "visit_total" in st.session_state:
    return st.session_state["visit_total"]
  try:
    client = get_gspread_client()
    spreadsheet_url = "https://docs.google.com/spreadsheets/d/1nOYLY09PtuhZYuAEKED8Y5jSKTz1e4Bulh4mWtEsJbY/edit?gid=0#gid=0"
    book = client.open_by_url(spreadsheet_url)
    try:
      sheet = book.worksheet("Visitors")
    except gspread.WorksheetNotFound:
      sheet = book.add_worksheet(title="Visitors", rows=1000, cols=2)
      sheet.append_row(["Visit time (IST)"])
    sheet.append_row([datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d %H:%M:%S")])
    total = max(len(sheet.col_values(1)) - 1, 0) + VISITOR_COUNT_OFFSET
    st.session_state["visit_total"] = total
    return total
  except Exception:
    return None  # the counter simply stays hidden if the sheet cannot be reached


def visitor_counter_html(total):
  """Odometer-style 3D counter; digits follow the chosen language (Bengali / Devanagari numerals)."""
  lang = st.session_state.get("lang_value", "English")
  digit_map = {"বাংলা": "০১২৩৪৫৬৭৮৯", "हिन्दी": "०१२३४५६७८९"}.get(lang)
  text = str(total).zfill(6)
  shown = "".join(digit_map[int(c)] if digit_map else c for c in text)
  tiles = "".join(f'<span style="animation-delay:{i * 0.12}s">{c}</span>' for i, c in enumerate(shown))
  return _h(
      f'<div class="visitors"><div class="v-label">👁️ Visitors</div><div class="v-digits">{tiles}</div>'
      '<div class="v-sub">Thank you for visiting Gyaan Setu!</div></div>'
  )


def process_book_image(uploaded_file):
  """Resize image and convert to base64 string for storage."""
  if uploaded_file is None:
    return ""
  try:
    img = Image.open(uploaded_file)
    # Convert to RGB if necessary (handles PNG with alpha)
    if img.mode in ("RGBA", "P"):
      img = img.convert("RGB")
    # Resize keeping aspect ratio (max side 320px)
    max_side = 320
    img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=78, optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
    return b64
  except Exception:
    return ""


def get_gspread_client():
  creds_dict = dict(st.secrets["connections"]["gsheets"])
  creds_dict.pop("spreadsheet", None)
  creds_dict.pop("type", None)

  creds = Credentials.from_service_account_info(creds_dict, scopes=SCOPES)
  client = gspread.authorize(creds)
  return client


def load_data():
  client = get_gspread_client()
  spreadsheet_url = "https://docs.google.com/spreadsheets/d/1nOYLY09PtuhZYuAEKED8Y5jSKTz1e4Bulh4mWtEsJbY/edit?gid=0#gid=0"
  sheet = client.open_by_url(spreadsheet_url).worksheet("Sheet1")
  data = sheet.get_all_records()
  df = pd.DataFrame(data)
  if "Price (₹)" in df.columns:
    df["Price (₹)"] = (
        pd.to_numeric(df["Price (₹)"], errors="coerce").fillna(0).astype(int)
    )
  if "PIN" in df.columns:
    df["PIN"] = df["PIN"].astype(str).fillna("")
  if "Secret Word" in df.columns:
    df["Secret Word"] = df["Secret Word"].astype(str).fillna("")
  if "Book Image" not in df.columns:
    df["Book Image"] = ""
  else:
    df["Book Image"] = df["Book Image"].astype(str).fillna("")
  return df


def update_data(df):
  client = get_gspread_client()
  spreadsheet_url = "https://docs.google.com/spreadsheets/d/1nOYLY09PtuhZYuAEKED8Y5jSKTz1e4Bulh4mWtEsJbY/edit?gid=0#gid=0"
  sheet = client.open_by_url(spreadsheet_url).worksheet("Sheet1")
  # Clean NaN values to prevent JSON compliance errors
  df = df.fillna("")
  # Ensure Book Image column exists
  if "Book Image" not in df.columns:
    df["Book Image"] = ""
  sheet.update([df.columns.values.tolist()] + df.values.tolist(), "A1")


def load_reviews_data():
  try:
    client = get_gspread_client()
    spreadsheet_url = "https://docs.google.com/spreadsheets/d/1nOYLY09PtuhZYuAEKED8Y5jSKTz1e4Bulh4mWtEsJbY/edit?gid=0#gid=0"
    sheet = client.open_by_url(spreadsheet_url).worksheet("Reviews")
    data = sheet.get_all_records()
    return pd.DataFrame(data)
  except Exception:
    return pd.DataFrame(
        columns=[
            "Timestamp",
            "Name",
            "Department",
            "Rating",
            "Review / Suggestion",
        ]
    )


def append_review_data(new_row_df):
  client = get_gspread_client()
  spreadsheet_url = "https://docs.google.com/spreadsheets/d/1nOYLY09PtuhZYuAEKED8Y5jSKTz1e4Bulh4mWtEsJbY/edit?gid=0#gid=0"
  sheet = client.open_by_url(spreadsheet_url).worksheet("Reviews")
  existing_data = load_reviews_data()
  combined_df = pd.concat([existing_data, new_row_df], ignore_index=True).fillna(
      ""
  )
  sheet.update(
      [combined_df.columns.values.tolist()] + combined_df.values.tolist(), "A1"
  )


if "books_db" not in st.session_state:
  try:
    st.session_state.books_db = load_data()
  except Exception as e:
    st.session_state.books_db = pd.DataFrame()
    st.error(f"Error loading initial data: {e}")


# --- Sidebar Sequential Radio Navigation & User Guide ---
_lang_choice = st.sidebar.radio(
    "🌐 Language / ভাষা / भाषा",
    _LANG_OPTIONS,
    index=_LANG_OPTIONS.index(st.session_state.get("lang_value", "English")),
    horizontal=True,
    key="lang_selector",
)
st.session_state["lang_value"] = _lang_choice
if _lang_choice != "English":
  # Indic scripts need normal letter-spacing so conjunct letters join correctly.
  st.markdown(
      "<style>.hero-kicker,.cap,.gate-label,.show-cap,.side-brand small{letter-spacing:0 !important;text-transform:none !important}</style>",
      unsafe_allow_html=True,
  )
st.sidebar.markdown(
    _h('<div class="side-brand"><div class="mw">'
       + book3d("📚", "", "#f4c542", "#e8a317")
       + '</div><div><b>Gyaan Setu</b><small>Pass it on • Save more</small></div></div>'),
    unsafe_allow_html=True,
)
st.sidebar.header("Navigation")
NAV_ICONS = {
    "About the Programme": "🏛️ ",
    "Browse available books": "📖 ",
    "List a book for sale": "📝 ",
    "App reviews and suggestions": "💬 ",
    "Frequently Asked Questions": "❓ ",
}
_menu_options = [
    "About the Programme",
    "Browse available books",
    "List a book for sale",
    "App reviews and suggestions",
    "Frequently Asked Questions",
]
menu = st.sidebar.radio(
    "Go to",
    _menu_options,
    index=_menu_options.index(st.session_state.get("menu_value", _menu_options[0])),
    format_func=lambda x: NAV_ICONS.get(x, "") + x,
    label_visibility="collapsed",
)
st.session_state["menu_value"] = menu

st.sidebar.markdown("---")
st.sidebar.subheader("📖 Quick User Guide")

with st.sidebar.expander("How to Use This App", expanded=False):
  st.markdown("""
    **1. Browse Available Books**
    * Go to **Browse available books** from the main menu.
    * Use filters (Department, Semester) or search by title/author.
    * Click **📱 WhatsApp QR** to scan and chat with the seller instantly.
    * See book photos when sellers have uploaded them!
    
    **2. List Your Old Book**
    * Select **List a book for sale**.
    * Fill out the book details, price, and your contact info.
    * **Upload a clear photo** of your book (optional but highly recommended).
    * *Important:* Set a **4-digit PIN** and a **Secret Recovery Word** so you can manage or edit your listing later.
    
    **3. Edit or Mark as Sold**
    * Under **Browse available books**, click **Mark as Sold** or **Edit Listing** on your post.
    * Enter your 4-digit PIN to confirm.
    * Forgot your PIN? Click **🔄 Forgot PIN?** and use your Secret Recovery Word to generate a new one.
    
    **4. Read the FAQs**
    * Open the **Frequently Asked Questions** tab for quick answers about listing, photos, PINs and more!
    """)

# --- Header Section with Logo + 3D Book-Exchange Hero ---
# (Shown full-size on the About page, compact on working pages so content stays up front.)
col_logo, col_title = st.columns([1, 5])

with col_logo:
  try:
    st.image("logo_pjc.png", width=110)
  except Exception:
    st.markdown(
        """
        <div class="float-anim" style="font-size: 70px; text-align: center;">
          📚
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_title:
  st.markdown(hero_html(compact=(menu != "About the Programme")), unsafe_allow_html=True)

st.markdown(
    _h("""<div class="welcome">
      Welcome to the official peer-to-peer textbook & reference book marketplace for students.
      Pass down your old books to juniors at affordable prices and buy what you need directly from your seniors!
    </div>"""),
    unsafe_allow_html=True,
)

st.markdown(
    """<p style="color: #145A32; font-size: 13px; text-align: center; margin-top: 8px; font-weight: 500;">© Dr. Kisor Mukhopadhyay, Prabhu Jagatbandhu College. All rights reserved.</p>""",
    unsafe_allow_html=True,
)
st.divider()

# ==========================================
# 1. BROWSE, EDIT & MARK AS SOLD SECTION
# ==========================================
if menu == "Browse available books":
  st.markdown(
      '<div class="section-header"><h2 style="margin:0; color:#145A32;">📖 Browse Available Text / Reference Books</h2></div>',
      unsafe_allow_html=True,
  )

  try:
    st.session_state.books_db = load_data()
  except Exception:
    pass

  df = st.session_state.books_db

  if df is None or df.empty or "Status" not in df.columns:
    st.info("No books are currently listed.")
  else:
    available_df = df[df["Status"].astype(str).str.lower() == "available"]

    if available_df.empty:
      st.info(
          "No active books available right now. Check back later or list your"
          " old book!"
      )
    else:
      col1, col2, col3 = st.columns(3)

      with col1:
        search_query = st.text_input(
            "🔍 Search by Title, Author, or Institution", ""
        ).lower()
      with col2:
        departments = ["All"] + sorted(
            available_df["Department"].dropna().unique().tolist()
        )
        selected_dept = st.selectbox("Filter by Department", departments)
      with col3:
        semesters = ["All"] + sorted(
            available_df["Semester"].dropna().unique().tolist()
        )
        selected_sem = st.selectbox("Filter by Semester", semesters)

      filtered_df = available_df.copy()

      if search_query:
        filtered_df = filtered_df[
            filtered_df["Title"].astype(str).str.lower().str.contains(
                search_query, na=False
            )
            | filtered_df["Author"]
            .astype(str)
            .str.lower()
            .str.contains(search_query, na=False)
            | filtered_df["Institution"]
            .astype(str)
            .str.lower()
            .str.contains(search_query, na=False)
        ]
      if selected_dept != "All":
        filtered_df = filtered_df[filtered_df["Department"] == selected_dept]
      if selected_sem != "All":
        filtered_df = filtered_df[filtered_df["Semester"] == selected_sem]

      st.markdown(
          f"""
          <div style="background: linear-gradient(90deg, #145A32, #27AE60); 
                      color: white; padding: 0.6rem 1.2rem; border-radius: 12px; 
                      display: inline-block; margin: 0.8rem 0 1.2rem; font-weight: 600;">
            Showing {len(filtered_df)} available book(s)
          </div>
          """,
          unsafe_allow_html=True,
      )

      for index, row in filtered_df.iterrows():
        with st.container(key=f"book_card_{index}"):
          # Use columns: image | details | actions
          has_image = (
              "Book Image" in row
              and isinstance(row["Book Image"], str)
              and len(str(row["Book Image"]).strip()) > 50
          )

          if has_image:
            col_img, col_a, col_b, col_c = st.columns([1.1, 2.2, 1.2, 1.1])
          else:
            col_img = None
            col_a, col_b, col_c = st.columns([2.5, 1.2, 1.1])

          if has_image and col_img is not None:
            with col_img:
              try:
                img_bytes = base64.b64decode(row["Book Image"])
                st.markdown('<div class="book-img-frame">', unsafe_allow_html=True)
                st.image(img_bytes, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)
              except Exception:
                st.markdown(
                    '<div style="height:140px; background:#e8f5e9; border-radius:12px; display:flex; align-items:center; justify-content:center; font-size:40px;">📚</div>',
                    unsafe_allow_html=True,
                )

          with col_a:
            st.markdown(
                f"#### {row['Title']}  \n<em style='color:#555; font-size:0.95rem;'>{row['Author']}</em>",
                unsafe_allow_html=True,
            )
            st.caption(
                f"**Department:** {row['Department']} | **Semester:**"
                f" {row['Semester']}"
            )
            # Condition chip
            cond = str(row.get("Condition", "")).strip()
            if "Like New" in cond:
              chip_class = "cond-new"
            elif "Good" in cond:
              chip_class = "cond-good"
            else:
              chip_class = "cond-fair"
            st.markdown(
                f'<span class="cond-chip {chip_class}">{cond}</span>',
                unsafe_allow_html=True,
            )

            district_val = (
                row.get("District", "") if "District" in row else ""
            )
            inst_val = row.get("Institution", "") if "Institution" in row else ""
            if district_val or inst_val:
              st.caption(
                  f"📍 **District:** {district_val} | **Institution:**"
                  f" {inst_val}"
              )
            st.markdown(
                f'<div style="margin-top:8px;"><span class="price-badge">₹{row["Price (₹)"]}</span></div>',
                unsafe_allow_html=True,
            )

          with col_b:
            st.markdown(f"**Seller:** {row['Seller Name']}")
            st.info(f"📱 Contact:\n`{row['Contact (WhatsApp/Email)']}`")

          with col_c:
            st.markdown("### ")
            contact_info = str(row["Contact (WhatsApp/Email)"]).strip()

            parts = [p.strip() for p in contact_info.split(",")]
            phone_part = ""
            for part in parts:
              cleaned_digits = re.sub(r"\D", "", part)
              if len(cleaned_digits) >= 10:
                phone_part = cleaned_digits
                break

            if phone_part:
              clean_num = phone_part
              wa_num = "91" + clean_num if len(clean_num) == 10 else clean_num
              wa_text = f"Hi {row['Seller Name']}, I am interested in your textbook '{row['Title']}' listed on Gyaan Setu."
              wa_url = (
                  f"https://wa.me/{wa_num}?text={wa_text.replace(' ', '%20')}"
              )

              if st.button(
                  "📱 WhatsApp QR", key=f"qr_btn_{index}", use_container_width=True
              ):
                st.session_state[f"show_qr_{index}"] = not st.session_state.get(
                    f"show_qr_{index}", False
                )

              if st.session_state.get(f"show_qr_{index}", False):
                st.markdown(
                    """
                            <div style="background-color: rgba(220, 225, 235, 0.65); padding: 8px; border-radius: 8px; border: 1px solid rgba(200, 205, 215, 0.8); text-align: center; margin-top: 5px; margin-bottom: 5px;">
                                <p style="margin: 0; font-size: 11px; color: #145A32; font-weight: bold;">SCAN TO CHAT</p>
                            </div>
                            """,
                    unsafe_allow_html=True,
                )
                img = qrcode.make(wa_url)
                buf = BytesIO()
                img.save(buf, format="PNG")
                st.image(buf.getvalue(), width=130, caption="Scan with phone")

            # --- EDIT LISTING BUTTON & LOGIC ---
            if st.button(
                "✏️ Edit Listing", key=f"edit_btn_{index}", use_container_width=True
            ):
              current_edit_state = st.session_state.get(
                  f"show_edit_box_{index}", False
              )
              st.session_state[f"show_edit_box_{index}"] = not current_edit_state
              st.session_state[f"show_pin_box_{index}"] = False
              st.session_state[f"show_forgot_box_{index}"] = False
              st.session_state[f"authorized_edit_{index}"] = False
              st.rerun()

            if st.session_state.get(f"show_edit_box_{index}", False):
              edit_pin = st.text_input(
                  "Enter PIN to Edit:",
                  type="password",
                  max_chars=4,
                  key=f"edit_pin_input_{index}",
              )
              if st.button("Verify & Edit", key=f"verify_edit_{index}"):
                saved_pin = str(row.get("PIN", "")).strip()
                if saved_pin and str(edit_pin).strip() == saved_pin:
                  st.session_state[f"authorized_edit_{index}"] = True
                  st.rerun()
                else:
                  st.error("Incorrect PIN!")

              if st.button("🔄 Forgot PIN?", key=f"forgot_edit_btn_{index}"):
                st.session_state[f"show_forgot_box_{index}"] = (
                    not st.session_state.get(
                        f"show_forgot_box_{index}", False
                    )
                )
                st.rerun()

            # --- MARK AS SOLD BUTTON & LOGIC ---
            if st.button(
                "🏷️ Mark as Sold", key=f"sold_{index}", use_container_width=True
            ):
              current_sold_state = st.session_state.get(
                  f"show_pin_box_{index}", False
              )
              st.session_state[f"show_pin_box_{index}"] = not current_sold_state
              st.session_state[f"show_edit_box_{index}"] = False
              st.session_state[f"show_forgot_box_{index}"] = False
              st.session_state[f"authorized_edit_{index}"] = False
              st.rerun()

            if st.session_state.get(f"show_pin_box_{index}", False):
              entered_pin = st.text_input(
                  "Enter Seller PIN:",
                  type="password",
                  max_chars=4,
                  key=f"pin_input_{index}",
              )
              if st.button("Confirm Sold", key=f"confirm_sold_{index}"):
                saved_pin = str(row.get("PIN", "")).strip()
                if saved_pin and str(entered_pin).strip() == saved_pin:
                  try:
                    full_df = load_data()
                    full_df.at[index, "Status"] = "Sold"
                    full_df["Price (₹)"] = (
                        pd.to_numeric(full_df["Price (₹)"], errors="coerce")
                        .fillna(0)
                        .astype(int)
                    )
                    full_df["PIN"] = full_df["PIN"].astype(str).fillna("")
                    full_df["Secret Word"] = (
                        full_df["Secret Word"].astype(str).fillna("")
                    )
                    if "Book Image" not in full_df.columns:
                      full_df["Book Image"] = ""
                    update_data(full_df)
                    st.session_state.books_db = full_df
                    st.session_state[f"show_pin_box_{index}"] = False
                    st.success("Book successfully marked as sold!")
                    st.rerun()
                  except Exception as e:
                    st.error(f"Error updating status: {e}")
                else:
                  st.error("Incorrect PIN! Action denied.")

              if st.button("🔄 Forgot PIN?", key=f"forgot_sold_btn_{index}"):
                st.session_state[f"show_forgot_box_{index}"] = (
                    not st.session_state.get(
                        f"show_forgot_box_{index}", False
                    )
                )
                st.rerun()

            # --- SHARED SECRET RECOVERY BOX ---
            if st.session_state.get(f"show_forgot_box_{index}", False):
              st.markdown("---")
              secret_input = st.text_input(
                  "Enter your Secret Recovery Word:",
                  type="password",
                  key=f"secret_input_{index}",
                  placeholder="Set when you listed the book",
              )
              if st.button("Regenerate New PIN", key=f"do_reset_{index}"):
                actual_secret = str(row.get("Secret Word", "")).strip().lower()
                if (
                    secret_input.strip()
                    and secret_input.strip().lower() == actual_secret
                ):
                  new_random_pin = f"{random.randint(1000, 9999)}"
                  try:
                    full_df = load_data()
                    full_df.at[index, "PIN"] = str(new_random_pin)
                    full_df["Price (₹)"] = (
                        pd.to_numeric(full_df["Price (₹)"], errors="coerce")
                        .fillna(0)
                        .astype(int)
                    )
                    full_df["PIN"] = full_df["PIN"].astype(str).fillna("")
                    full_df["Secret Word"] = (
                        full_df["Secret Word"].astype(str).fillna("")
                    )
                    if "Book Image" not in full_df.columns:
                      full_df["Book Image"] = ""
                    update_data(full_df)
                    st.session_state.books_db = full_df
                    st.success(
                        f"✅ Verified! Your new 4-digit PIN is:"
                        f" **{new_random_pin}**. Please save it securely!"
                    )
                    st.session_state[f"show_forgot_box_{index}"] = False
                  except Exception as e:
                    st.error(f"Error resetting PIN: {e}")
                else:
                  st.error("❌ Incorrect Secret Recovery Word! Access denied.")

          # --- FULL-WIDTH EDIT FORM ---
          if st.session_state.get(f"authorized_edit_{index}", False):
            st.markdown("---")
            with st.form(key=f"update_form_{index}"):
              st.markdown("### 📝 Edit Listing Details")
              form_col1, form_col2 = st.columns(2)

              with form_col1:
                new_title = st.text_input("Book Title", value=row["Title"])
                new_author = st.text_input(
                    "Author / Publisher", value=row["Author"]
                )

                curr_dept = (
                    row["Department"]
                    if row["Department"] in departments_list
                    else departments_list[0]
                )
                new_dept = st.selectbox(
                    "Department / Stream",
                    departments_list,
                    index=departments_list.index(curr_dept),
                )

                curr_sem = (
                    row["Semester"]
                    if row["Semester"] in semesters_list
                    else semesters_list[0]
                )
                new_sem = st.selectbox(
                    "Target Semester",
                    semesters_list,
                    index=semesters_list.index(curr_sem),
                )

                curr_dist = (
                    row["District"]
                    if "District" in row and row["District"] in wb_districts
                    else wb_districts[0]
                )
                new_dist = st.selectbox(
                    "District",
                    wb_districts,
                    index=wb_districts.index(curr_dist),
                )

              with form_col2:
                new_price = st.number_input(
                    "Expected Price (₹)",
                    min_value=0,
                    value=int(row["Price (₹)"])
                    if pd.notna(row["Price (₹)"])
                    else 100,
                )

                cond_options = ["Like New", "Good", "Fair / Heavily Used"]
                curr_cond = (
                    row["Condition"]
                    if row["Condition"] in cond_options
                    else cond_options[0]
                )
                new_cond = st.selectbox(
                    "Book Condition",
                    cond_options,
                    index=cond_options.index(curr_cond),
                )

                new_seller_name = st.text_input(
                    "Your Full Name", value=row["Seller Name"]
                )
                new_contact = st.text_input(
                    "Your WhatsApp Number or Email",
                    value=row["Contact (WhatsApp/Email)"],
                )
                new_inst = st.text_input(
                    "Institution / Other",
                    value=row.get("Institution", ""),
                )
                new_pin = st.text_input(
                    "Update 4-digit PIN",
                    value=str(row.get("PIN", "")),
                    type="password",
                    max_chars=4,
                )
                new_secret = st.text_input(
                    "Update Secret Recovery Word",
                    value=str(row.get("Secret Word", "")),
                    type="password",
                )

              # Image update option
              st.markdown("**Update Book Photo** (optional)")
              new_image_file = st.file_uploader(
                  "Upload a new photo of the book",
                  type=["jpg", "jpeg", "png", "webp"],
                  key=f"edit_img_{index}",
              )
              keep_old_img = st.checkbox(
                  "Keep existing photo (if any)",
                  value=True,
                  key=f"keep_img_{index}",
              )

              update_submitted = st.form_submit_button(
                  "💾 Save All Changes", use_container_width=True
              )
              if update_submitted:
                try:
                  full_df = load_data()
                  full_df.at[index, "Title"] = new_title
                  full_df.at[index, "Author"] = new_author
                  full_df.at[index, "Department"] = new_dept
                  full_df.at[index, "Semester"] = new_sem
                  full_df.at[index, "District"] = new_dist
                  full_df.at[index, "Institution"] = new_inst
                  full_df.at[index, "Price (₹)"] = int(new_price)
                  full_df.at[index, "Condition"] = new_cond
                  full_df.at[index, "Seller Name"] = new_seller_name
                  full_df.at[index, "Contact (WhatsApp/Email)"] = new_contact

                  if new_pin.strip():
                    full_df.at[index, "PIN"] = str(new_pin).strip()
                  if new_secret.strip():
                    full_df.at[index, "Secret Word"] = (
                        str(new_secret).strip().lower()
                    )

                  # Handle image
                  if "Book Image" not in full_df.columns:
                    full_df["Book Image"] = ""
                  if new_image_file is not None:
                    full_df.at[index, "Book Image"] = process_book_image(
                        new_image_file
                    )
                  elif not keep_old_img:
                    full_df.at[index, "Book Image"] = ""

                  full_df["Price (₹)"] = (
                      pd.to_numeric(full_df["Price (₹)"], errors="coerce")
                      .fillna(0)
                      .astype(int)
                  )
                  full_df["PIN"] = full_df["PIN"].astype(str).fillna("")
                  full_df["Secret Word"] = (
                      full_df["Secret Word"].astype(str).fillna("")
                  )
                  full_df["Book Image"] = full_df["Book Image"].astype(str).fillna("")

                  update_data(full_df)
                  st.session_state.books_db = full_df
                  st.success("Listing fully updated successfully!")
                  st.session_state[f"authorized_edit_{index}"] = False
                  st.session_state[f"show_edit_box_{index}"] = False
                  st.rerun()
                except Exception as e:
                  st.error(f"Error updating listing: {e}")

          st.divider()

# ==========================================
# 2. LIST A BOOK SECTION
# ==========================================
elif menu == "List a book for sale":
  st.markdown(
      '<div class="section-header"><h2 style="margin:0; color:#145A32;">📝 Sell Your Old Textbooks / Reference Books</h2></div>',
      unsafe_allow_html=True,
  )

  st.markdown(
      """
      <div style="background: rgba(39,174,96,0.12); border-left: 4px solid #27AE60; 
                  padding: 0.8rem 1.2rem; border-radius: 0 12px 12px 0; margin-bottom: 1.2rem;">
        <strong>💡 Tip:</strong> Upload a clear photo of your book — listings with photos get significantly more responses!
      </div>
      """,
      unsafe_allow_html=True,
  )

  typing_assistant(
      {"Book Title": "lf_title", "Author / Publisher": "lf_author",
       "Institution / Other": "lf_inst", "Your Full Name": "lf_name"},
      "list",
  )

  with st.form("book_list_form"):
    col1, col2 = st.columns(2)

    with col1:
      title = st.text_input("Book Title*", key="lf_title")
      author = st.text_input("Author / Publisher*", key="lf_author")
      department = st.selectbox("Department / Stream*", departments_list)
      semester = st.selectbox("Target Semester*", semesters_list)
      district = st.selectbox("Select District*", options=wb_districts)
      seller_pin = st.text_input(
          "Set a 4-digit PIN to close/edit this listing*",
          type="password",
          max_chars=4,
          placeholder="e.g. 1234",
      )

    with col2:
      price = st.number_input(
          "Expected Price (₹)*", min_value=0, step=10, value=100
      )
      condition = st.selectbox(
          "Book Condition*", ["Like New", "Good", "Fair / Heavily Used"]
      )
      seller_name = st.text_input("Your Full Name*", key="lf_name")
      contact = st.text_input(
          "Your WhatsApp Number or Email*",
          placeholder="e.g., 9876543210 or email@domain.com",
      )
      institution = st.text_input(
          "Institution / Other*",
          key="lf_inst",
          placeholder="e.g., Prabhu Jagatbandhu College",
      )
      secret_word = st.text_input(
          "Set a Secret Recovery Word (for password reset)*",
          type="password",
          placeholder="e.g., your pet's name or secret phrase",
      )

    # Book image upload
    st.markdown("**📸 Book Photo** (highly recommended)")
    book_image = st.file_uploader(
        "Upload a clear photo of the book cover / pages",
        type=["jpg", "jpeg", "png", "webp"],
        help="Images are automatically resized & compressed for fast loading.",
    )

    submitted = st.form_submit_button("🚀 Post Listing", use_container_width=True)
    st.caption(
        "⚠️ Note: All listings are monitored. Uploading abusive, plagiarized,"
        " or inappropriate material will result in a permanent ban and reporting"
        " to college authorities."
    )

    if submitted:
      if (
          not title
          or not author
          or not seller_name
          or not contact
          or not institution
          or not seller_pin
          or not secret_word
      ):
        st.error(
            "Please fill in all required fields, including the PIN and Secret"
            " Recovery Word."
        )
      elif contains_profanity(title) or contains_profanity(author):
        st.error(
            "⚠️ Your submission contains prohibited or inappropriate language."
            " Please review and try again."
        )
      else:
        try:
          current_df = load_data()
          img_b64 = process_book_image(book_image) if book_image else ""

          new_entry = pd.DataFrame([
              {
                  "Status": "Available",
                  "Title": title,
                  "Author": author,
                  "Department": department,
                  "Semester": semester,
                  "District": district,
                  "Institution": institution,
                  "Price (₹)": int(price),
                  "Condition": condition,
                  "Seller Name": seller_name,
                  "Contact (WhatsApp/Email)": contact,
                  "Date Posted": datetime.now(ZoneInfo("Asia/Kolkata")).strftime(
                      "%Y-%m-%d"
                  ),
                  "PIN": str(seller_pin).strip(),
                  "Secret Word": str(secret_word).strip().lower(),
                  "Book Image": img_b64,
              }
          ])

          updated_df = pd.concat([current_df, new_entry], ignore_index=True)
          updated_df["Price (₹)"] = (
              pd.to_numeric(updated_df["Price (₹)"], errors="coerce")
              .fillna(0)
              .astype(int)
          )
          updated_df["PIN"] = updated_df["PIN"].astype(str).fillna("")
          updated_df["Secret Word"] = (
              updated_df["Secret Word"].astype(str).fillna("")
          )
          if "Book Image" not in updated_df.columns:
            updated_df["Book Image"] = ""
          updated_df["Book Image"] = updated_df["Book Image"].astype(str).fillna("")

          update_data(updated_df)
          st.session_state.books_db = updated_df

          st.success(
              "🎉 Success! Your book has been listed securely with your PIN and"
              " Secret Recovery Word."
              + (" Photo uploaded successfully!" if img_b64 else "")
          )
          st.balloons()
        except Exception as e:
          st.error(f"Failed to save listing: {e}")

# ==========================================
# 3. REVIEWS & FEEDBACK SECTION
# ==========================================
elif menu == "App reviews and suggestions":
  st.markdown(
      '<div class="section-header"><h2 style="margin:0; color:#145A32;">💬 App Reviews & Modification Suggestions</h2></div>',
      unsafe_allow_html=True,
  )
  st.write(
      "We'd love to hear your thoughts! Let us know how your experience has"
      " been or suggest new features you'd like to see added to this platform."
  )

  col_form, col_list = st.columns([1, 1.2], gap="large")

  with col_form:
    st.subheader("📝 Leave Your Feedback")
    typing_assistant(
        {"Your Name / Student ID": "rv_name", "Your Review or Suggested Modifications": "rv_text"},
        "rev",
    )
    with st.form("review_form"):
      rev_name = st.text_input("Your Name / Student ID*", key="rv_name")
      rev_dept = st.selectbox("Your Department*", departments_list)
      rev_rating = st.selectbox(
          "Rating*",
          [
              "⭐⭐⭐⭐⭐ (5/5 - Excellent)",
              "⭐⭐⭐⭐ (4/5 - Very Good)",
              "⭐⭐⭐ (3/5 - Average)",
              "⭐⭐ (2/5 - Needs Improvement)",
              "⭐ (1/5 - Poor)",
          ],
      )
      rev_text = st.text_area(
          "Your Review or Suggested Modifications*",
          key="rv_text",
          placeholder="Share what works well or what features should be added...",
      )

      review_submitted = st.form_submit_button("Submit Review", use_container_width=True)

      if review_submitted:
        if not rev_name.strip() or not rev_text.strip():
          st.error("Please fill in your name and review details.")
        elif contains_profanity(rev_text):
          st.error(
              "⚠️ Your feedback contains prohibited language. Please revise it."
          )
        else:
          try:
            ist_time = datetime.now(ZoneInfo("Asia/Kolkata")).strftime(
                "%Y-%m-%d %H:%M:%S"
            )
            new_review_df = pd.DataFrame([
                {
                    "Timestamp": ist_time,
                    "Name": rev_name.strip(),
                    "Department": rev_dept,
                    "Rating": rev_rating,
                    "Review / Suggestion": rev_text.strip(),
                }
            ])
            append_review_data(new_review_df)
            st.success(
                "🎉 Thank you! Your review and suggestions have been recorded."
            )
            st.balloons()
          except Exception as e:
            st.error(f"Failed to submit review: {e}")

  with col_list:
    st.subheader("⭐ Community Feedback & Suggestions")
    reviews_df = load_reviews_data()

    if reviews_df.empty:
      st.info("No reviews yet. Be the first to share your feedback!")
    else:
      for idx, r_row in reviews_df.iloc[::-1].iterrows():
        with st.container():
          st.markdown(
              f"""
              <div class="glass-card" style="padding: 1rem 1.2rem;">
                <strong>{r_row.get('Name', 'Anonymous')}</strong>
                <span style="color:#666; font-size:0.9rem;"> ({r_row.get('Department', 'General')}) — {r_row.get('Timestamp', '')}</span><br>
                <span style="font-size:1.1rem;">{r_row.get('Rating', '')}</span><br>
                <span style="color:#333;">💭 {r_row.get('Review / Suggestion', '')}</span>
              </div>
              """,
              unsafe_allow_html=True,
          )

# ==========================================
# 4. FREQUENTLY ASKED QUESTIONS
# ==========================================
elif menu == "Frequently Asked Questions":
  st.markdown(
      _h("""<div class="section-header"><h2>❓ Frequently Asked Questions</h2>
      <p>Quick answers about buying, selling and managing books on Gyaan Setu.</p></div>"""),
      unsafe_allow_html=True,
  )

  faq_groups = [
      ("🏛️ About the platform", [
          ("What is Gyaan Setu?",
           "It is a student welfare initiative maintained by **Prabhu Jagatbandhu College**. It helps students pass down their old textbooks and reference books to juniors at affordable prices, or buy what they need directly from seniors, sustainably."),
          ("Who maintains it and where is the college?",
           "The platform is maintained by **Prabhu Jagatbandhu College** (Andul-Mouri, Howrah, Pin-711302) as a student welfare initiative managed by **Dr. Kisor Mukhopadhyay**."),
          ("How many departments are covered?",
           f"**{len(departments_list)}** departments are listed on the platform, covering Science, Arts, Commerce and professional courses like BBA and Law. You can see them all when listing or filtering books."),
      ]),
      ("📖 Buying a book", [
          ("How do I find and buy a book?",
           "Open **Browse available books** from the sidebar. Filter listings by department or semester, or search by title or author. When you find a book you like, use the **📱 WhatsApp QR** button to contact the seller."),
          ("How do I contact a seller?",
           "Click the **📱 WhatsApp QR** button next to any listing. It generates a QR code with a pre-filled message. Scan it with your phone camera to chat directly with the seller on WhatsApp."),
          ("Can I see what the book actually looks like?",
           "Many listings include a photo of the actual book. Sellers upload these themselves, so look for the picture on the left of each listing."),
      ]),
      ("📝 Selling a book", [
          ("How do I list a book for sale?",
           "Go to **List a book for sale** in the sidebar. Fill in your book details and price, add your WhatsApp number or email, set a 4-digit PIN with a Secret Recovery Word, and optionally upload a clear photo of the book."),
          ("Is a photo required?",
           "No, a photo is optional, but a clear photo makes your listing much more attractive to buyers."),
          ("Why do I need a PIN and a Secret Recovery Word?",
           "They protect your listing. Only someone who knows the 4-digit PIN can edit your listing or mark it as sold. The Secret Recovery Word lets you get a new PIN if you forget it."),
      ]),
      ("🔐 Managing your listing", [
          ("I forgot my PIN. What should I do?",
           "Go to **Browse available books**, click **Mark as Sold** or **Edit Listing** on your book, and then click **🔄 Forgot PIN?**. Enter your Secret Recovery Word and a new PIN is generated automatically."),
          ("How do I mark a book as sold?",
           "In **Browse available books**, click **Mark as Sold** on your listing and enter your 4-digit seller PIN. The listing is then updated and no longer shows as available."),
          ("How do I change the details or photo of my listing?",
           "Click **Edit Listing** on your post in **Browse available books** and enter your 4-digit PIN to confirm. You can then update the details and photo."),
      ]),
      ("🤝 Community", [
          ("What are the community rules?",
           "All listings are monitored. Abusive, plagiarized or inappropriate material is not allowed and may lead to a permanent ban and reporting to college authorities."),
          ("How can I give feedback or suggest an improvement?",
           "Open **App reviews and suggestions** from the sidebar to rate the app and share your ideas with the community."),
      ]),
  ]

  first = True
  for group_title, items in faq_groups:
    st.markdown(f"### {group_title}")
    for question, answer in items:
      with st.expander(question, expanded=first):
        st.markdown(answer)
      first = False

  st.markdown(
      _h("""<div class="glass-card" style="text-align: center; margin-top: 1.2rem;">
        <p style="margin: 0; color: #145A32;"><strong>Still have a question?</strong>
        Share it on the <em>App reviews and suggestions</em> page and it will reach the platform maintainers.</p></div>"""),
      unsafe_allow_html=True,
  )

# ==========================================
# 5. ABOUT SECTION (Attractive Front-end Landing)
# ==========================================
else:
  st.markdown(
      _h("""<div class="section-header"><h2>ℹ️ About Gyaan Setu</h2>
      <p>A student welfare initiative that helps students of West Bengal save money by reusing textbooks & reference books sustainably.</p></div>"""),
      unsafe_allow_html=True,
  )
  st.markdown(carousel_html(), unsafe_allow_html=True)

  f1, f2, f3 = st.columns(3)
  with f1:
    st.markdown(tilt_card("📚", "Pass It On", "Sell your old semester books to juniors at fair prices and free up your shelf space.", minh=220), unsafe_allow_html=True)
  with f2:
    st.markdown(tilt_card("💰", "Save Money", "Buy quality used textbooks directly from seniors — far cheaper than new copies.", "float-slow", 220), unsafe_allow_html=True)
  with f3:
    st.markdown(tilt_card("📱", "Instant Contact", "Scan the WhatsApp QR on any listing and chat with the seller in seconds.", minh=220), unsafe_allow_html=True)

  st.markdown("<br>", unsafe_allow_html=True)
  st.markdown('<div class="section-header"><h3>How It Works</h3></div>', unsafe_allow_html=True)

  h1, h2, h3, h4 = st.columns(4)
  steps = [
      ("1️⃣", "List or Browse", "Sellers upload book details + photo. Buyers filter by dept / semester."),
      ("2️⃣", "Secure PIN", "Every listing is protected by a 4-digit PIN + secret recovery word."),
      ("3️⃣", "WhatsApp Connect", "One-tap QR code opens a pre-filled chat with the seller."),
      ("4️⃣", "Mark Sold", "Seller marks the book sold with PIN — listing disappears from browse."),
  ]
  for col, (emoji, title, desc) in zip([h1, h2, h3, h4], steps):
    with col:
      st.markdown(tilt_card(emoji, title, desc, "", 170, "h4"), unsafe_allow_html=True)

  st.markdown("<br>", unsafe_allow_html=True)
  st.markdown(
      _h("""<div class="glass-card" style="text-align: center;">
        <p style="font-size: 1.1rem; color: #145A32; margin-bottom: 0.4rem;"><strong>Developed &amp; maintained by Dr. Kisor Mukhopadhyay, Associate Professor</strong></p>
        <p style="color: #666; margin: 0;">Prabhu Jagatbandhu College • Andul-Mouri, Howrah • Student Welfare Initiative</p>
      </div>"""),
      unsafe_allow_html=True,
  )

  visitor_total = register_visit_and_get_total()
  if visitor_total is not None:
    st.markdown(visitor_counter_html(visitor_total), unsafe_allow_html=True)


# --- Footer: a little bookshelf with books that take turns leaning out ---
_spines = [("#0b3d2a", "#27ae60", 54), ("#7b1d1d", "#d35400", 62), ("#1a3a6b", "#3498db", 48), ("#7d4a0a", "#f39c12", 58),
           ("#3b2a6b", "#8e44ad", 52), ("#145a32", "#58d68d", 64), ("#5b2c0a", "#b9770e", 50), ("#0e4d5c", "#17a2b8", 60)] * 3
st.markdown(
    _h('<div class="custom-footer"><div class="shelf">'
       + "".join(f'<i style="height:{h}px;background:linear-gradient(90deg,{a},{b});--d:{n * 0.35}s"></i>'
                 for n, (a, b, h) in enumerate(_spines))
       + "</div><p>Gyaan Setu • Prabhu Jagatbandhu College • Student Welfare Initiative</p></div>"),
    unsafe_allow_html=True,
)
