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
    page_title="PJC Textbook Exchange", page_icon="📚", layout="wide"
)


# --- Global 3D "Midnight Library" theme (appearance only; no feature logic here) ---
THEME_CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&family=Playfair+Display:wght@600;700;800&display=swap');
:root{--em9:#06281b;--em8:#0b3d2a;--em7:#0f5132;--em6:#1e8449;--em5:#27ae60;--gold:#f4c542;--gold2:#f9e79f;--ink:#1d2b24}
html{scroll-behavior:smooth}
html,body,[class*="css"]{font-family:'Poppins',sans-serif}
[data-testid="stIconMaterial"],.material-symbols-rounded{font-family:'Material Symbols Rounded' !important}
h1,h2,h3{font-family:'Playfair Display',serif !important}
::selection{background:var(--gold);color:var(--em9)}
.stApp{color:var(--ink) !important;color-scheme:light;line-height:1.6;background-color:#f6f0e0;background-image:radial-gradient(900px 500px at 8% -5%,rgba(39,174,96,.16),transparent 60%),radial-gradient(800px 500px at 100% 10%,rgba(244,197,66,.18),transparent 60%),linear-gradient(180deg,#fbf7ec,#f1e9d3);background-attachment:fixed}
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
.bk .f em{font-style:normal;font-family:'Playfair Display',serif;font-weight:700;font-size:calc(var(--w)*.115);line-height:1.15;color:var(--gold2)}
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
.hero-title{font-family:'Playfair Display',serif;font-size:2.4rem;font-weight:800;line-height:1.15;color:#fff;text-shadow:0 4px 18px rgba(0,0,0,.4)}
.hero-subtitle{color:rgba(255,255,255,.9);margin-top:.5rem;font-size:1rem}
.hero-college{color:var(--gold);font-family:'Playfair Display',serif;font-size:1.6rem;font-weight:700;text-shadow:0 2px 10px rgba(0,0,0,.3)}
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
.book-3d-card{text-align:center;padding:1.3rem 1.1rem;border-radius:6px 18px 18px 6px;border-left:10px solid var(--em7);background:linear-gradient(145deg,#fffdf7,#f6efdc);box-shadow:0 12px 28px rgba(11,61,42,.14),inset 0 1px 0 #fff}
.book-3d-card .ico{font-size:2.6rem}
.book-3d-card h3,.book-3d-card h4{color:var(--em7) !important;margin:.3rem 0}
.book-3d-card p{color:#4a4a4a;font-size:.93rem;margin:0}
.glass-card{background:rgba(255,255,255,.72);backdrop-filter:blur(12px);border-radius:18px;border:1px solid rgba(15,81,50,.15);box-shadow:0 8px 26px rgba(11,61,42,.1);padding:1.1rem 1.3rem;margin-bottom:1rem;transition:box-shadow .4s,border-color .4s}
.glass-card:hover{box-shadow:0 16px 36px rgba(11,61,42,.2);border-color:rgba(244,197,66,.8)}
.welcome{text-align:center;border-radius:16px;padding:1rem 1.5rem;margin-bottom:.8rem;color:var(--em8);font-weight:500;background:linear-gradient(135deg,rgba(15,81,50,.10),rgba(244,197,66,.18));border:1px solid rgba(15,81,50,.2);box-shadow:0 6px 20px rgba(15,81,50,.08)}
.section-header{position:relative;overflow:hidden;background:linear-gradient(100deg,var(--em8),var(--em7) 60%,var(--em6));padding:.9rem 1.4rem;border-radius:16px;margin-bottom:1.3rem;border-left:8px solid var(--gold);box-shadow:0 10px 24px rgba(11,61,42,.28);animation:rise .6s both}
.section-header::after{content:"📖";position:absolute;right:1.1rem;top:50%;transform:translateY(-50%);font-size:2rem;opacity:.25}
.section-header h2,.section-header h3{color:#fff !important;margin:0 !important;font-size:1.5rem !important;text-shadow:0 2px 6px rgba(0,0,0,.3)}
.section-header p{color:rgba(255,255,255,.9) !important;margin:.3rem 0 0}

/* ---------- listing cards, badges, images ---------- */
[class*="st-key-book_card_"]{background:linear-gradient(145deg,#fffdf7,#f7f0de);border:1px solid rgba(15,81,50,.15);border-left:8px solid var(--em7);border-radius:8px 18px 18px 8px;padding:1rem 1.2rem;margin-bottom:1rem;box-shadow:0 10px 26px rgba(11,61,42,.12),inset 0 1px 0 #fff;transition:box-shadow .4s,border-color .4s}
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
[data-testid="stForm"]{background:linear-gradient(145deg,rgba(255,255,255,.85),rgba(244,250,244,.8));backdrop-filter:blur(14px);border-radius:20px;padding:1.6rem;border:1px solid rgba(15,81,50,.18);box-shadow:0 10px 32px rgba(15,81,50,.1),inset 0 1px 0 rgba(255,255,255,.7)}
.stApp input,.stApp textarea,.stApp [data-baseweb="select"]>div{background-color:#fff !important;color:var(--ink) !important;border-radius:10px !important}
.stApp input:focus,.stApp textarea:focus{box-shadow:0 0 0 3px rgba(244,197,66,.55) !important}
[data-testid="stAlert"]{border-radius:14px !important;border-left-width:5px !important}
[data-testid="stChatMessage"]{border-radius:16px !important;background:rgba(255,255,255,.8) !important;border:1px solid rgba(15,81,50,.12);box-shadow:0 6px 18px rgba(11,61,42,.08);margin-bottom:.6rem;color:var(--ink)}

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
      + book3d("📚", "PJC Textbook Exchange", "#0b3d2a", "#1e8449", "hero-book")
      + "</div>"
  )
  kicker = "" if compact else '<div class="hero-kicker">Pass it on • Save more • Read together</div>'
  return _h(f"""
    <div class="hero-3d {'compact' if compact else ''}">
      <div class="sky"></div>
      <div class="hero-text">
        {kicker}
        <div class="hero-title">Textbook Exchange Platform</div>
        <div class="hero-subtitle">Maintained by</div>
        <div class="hero-college">Prabhu Jagatbandhu College</div>
        <div class="hero-location">Andul-Mouri, Howrah • Pin-711302 &nbsp;|&nbsp; Campus Textbook Exchange Programme</div>
      </div>
      {big}
      <div class="stage" aria-hidden="true">
        <div class="floor"></div>
        <div class="gate"><i></i><i></i><i></i><b></b></div>
        <div class="gate-label">PJC Exchange Hub</div>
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
        "<style>.stApp{background-image:linear-gradient(rgba(251,247,236,.90),rgba(251,247,236,.90)),"
        f'url("data:image/jpeg;base64,{encoded_string}") !important;background-size:cover !important;'
        "background-position:center !important;background-attachment:fixed !important}</style>",
        unsafe_allow_html=True,
    )
  except Exception:
    pass


st.markdown("<style>" + _h(THEME_CSS) + "</style>", unsafe_allow_html=True)
set_background("background.png")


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
st.sidebar.markdown(
    _h('<div class="side-brand"><div class="mw">'
       + book3d("📚", "", "#f4c542", "#e8a317")
       + '</div><div><b>PJC Textbook Exchange</b><small>Pass it on • Save more</small></div></div>'),
    unsafe_allow_html=True,
)
st.sidebar.header("Navigation")
NAV_ICONS = {
    "About the Programme": "🏛️ ",
    "Browse available books": "📖 ",
    "List a book for sale": "📝 ",
    "App reviews and suggestions": "💬 ",
    "FAQ Chatbot": "🤖 ",
}
menu = st.sidebar.radio(
    "Go to",
    [
        "About the Programme",
        "Browse available books",
        "List a book for sale",
        "App reviews and suggestions",
        "FAQ Chatbot",
    ],
    format_func=lambda x: NAV_ICONS.get(x, "") + x,
)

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
    
    **4. Ask the Assistant**
    * Head over to the **FAQ Chatbot** tab if you have questions about available stock or app features!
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
              wa_text = f"Hi {row['Seller Name']}, I am interested in your textbook '{row['Title']}' listed on PJC Textbook Exchange."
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

  with st.form("book_list_form"):
    col1, col2 = st.columns(2)

    with col1:
      title = st.text_input("Book Title*")
      author = st.text_input("Author / Publisher*")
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
      seller_name = st.text_input("Your Full Name*")
      contact = st.text_input(
          "Your WhatsApp Number or Email*",
          placeholder="e.g., 9876543210 or email@domain.com",
      )
      institution = st.text_input(
          "Institution / Other*",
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
    with st.form("review_form"):
      rev_name = st.text_input("Your Name / Student ID*")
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
# 4. FAQ CHATBOT SECTION
# ==========================================
elif menu == "FAQ Chatbot":
  st.markdown(
      '<div class="section-header"><h2 style="margin:0; color:#145A32;">🤖 PJC Textbook / Reference Book Exchange Assistant</h2></div>',
      unsafe_allow_html=True,
  )
  st.write(
      "Have questions about how to use the platform or looking for a specific"
      " book? Ask our assistant below!"
  )

  if "chatbot_messages" not in st.session_state:
    st.session_state.chatbot_messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! I am your PJC Textbook Exchange guide. How can I help"
                " you today? You can ask me about listing books, finding"
                " textbooks, resetting PINs, uploading photos, or contacting sellers."
            ),
        }
    ]

  for message in st.session_state.chatbot_messages:
    with st.chat_message(message["role"]):
      st.markdown(message["content"])

  if user_query := st.chat_input(
      "Ask a question (e.g., 'How do I reset my PIN?')"
  ):
    st.session_state.chatbot_messages.append(
        {"role": "user", "content": user_query}
    )
    with st.chat_message("user"):
      st.markdown(user_query)

    query_lower = user_query.lower()
    bot_response = ""

    # --- DYNAMIC INVENTORY CHECK ---
    is_inventory_query = any(
        kw in query_lower
        for kw in [
            "available",
            "stock",
            "have",
            "list",
            "book for",
            "physics",
            "chemistry",
            "mathematics",
            "sem",
            "semester",
            "find",
            "search",
        ]
    )

    if is_inventory_query:
      try:
        live_df = load_data()
        available_books = live_df[
            live_df["Status"].astype(str).str.lower() == "available"
        ]

        matched_books = pd.DataFrame(columns=available_books.columns)
        stop_words = {
            "do",
            "you",
            "have",
            "any",
            "book",
            "books",
            "the",
            "a",
            "an",
            "is",
            "for",
        }
        keywords = [
            w for w in query_lower.split() if w not in stop_words and len(w) > 2
        ]

        if keywords:
          pattern = "|".join(keywords)
          matched_books = available_books[
              available_books["Title"]
              .astype(str)
              .str.lower()
              .str.contains(pattern, na=False)
              | available_books["Department"]
              .astype(str)
              .str.lower()
              .str.contains(pattern, na=False)
              | available_books["Author"]
              .astype(str)
              .str.lower()
              .str.contains(pattern, na=False)
          ]

        if matched_books.empty:
          bot_response = (
              "I checked our active inventory, but I couldn't find any books"
              " matching your request right now. You can check the **'Browse"
              " available books'** page to see all active listings!"
          )
        else:
          bot_response = (
              f"Yes! Here are **{len(matched_books)} matching book(s)**"
              " currently available in our inventory:\n\n"
          )
          for _, b_row in matched_books.head(5).iterrows():
            bot_response += f"- **{b_row['Title']}** by *{b_row['Author']}* ({b_row['Department']}, {b_row['Semester']}) — **₹{b_row['Price (₹)']}** [Contact: `{b_row['Contact (WhatsApp/Email)']}`]\n"
          if len(matched_books) > 5:
            bot_response += (
                "\n*(Showing top 5 matches. Visit 'Browse available books' to"
                " see more!)*"
            )
      except Exception:
        bot_response = (
            "I tried fetching the live inventory but encountered an error."
            " Please check the **'Browse available books'** section directly!"
        )

    # --- STANDARD FAQ MATCHING ---
    if not bot_response:
      if any(
          kw in query_lower
          for kw in [
              "purpose",
              "what is",
              "about",
              "app do",
              "platform",
              "exchange",
              "use it",
              "how can i use",
          ]
      ):
        bot_response = (
            "The **PJC Textbook/reference book Exchange Platform** is a student welfare"
            " initiative maintained by Prabhu Jagatbandhu College. It helps"
            " students pass down their old textbooks/reference books to juniors at affordable"
            " prices or buy what they need directly from seniors sustainably!"
        )
      elif any(
          kw in query_lower
          for kw in [
              "buy",
              "purchase",
              "get a book",
              "browse",
          ]
      ):
        bot_response = (
            "To buy a book, go to **'Browse available books'** from the sidebar."
            " You can filter listings by department, semester, or search by"
            " title/author. Once you find a book you like, click the **'📱"
            " WhatsApp QR'** button to instantly scan and chat with the seller"
            " on WhatsApp! Many listings now also show photos of the actual book."
        )
      elif any(
          kw in query_lower for kw in ["list", "sell", "upload", "add book", "photo", "picture", "image"]
      ):
        bot_response = (
            "To list a book for sale, go to the **'List a book for sale'**"
            " section from the sidebar. Fill out your book details, price,"
            " upload your WhatsApp number/email, set a 4-digit PIN along"
            " with a Secret Recovery Word, and **optionally upload a clear photo** of the book."
            " Photos make your listing much more attractive!"
        )
      elif any(
          kw in query_lower for kw in ["pin", "forgot", "password", "recover"]
      ):
        bot_response = (
            "If you forgot your 4-digit PIN to mark a book as sold or edit it,"
            " go to **'Browse available books'**, click on your book's"
            " **'Mark as Sold'** or **'Edit Listing'** button, and click on"
            " **'🔄 Forgot PIN?'**. Enter your Secret Recovery Word to"
            " automatically generate a new PIN!"
        )
      elif any(
          kw in query_lower for kw in ["whatsapp", "chat", "contact", "qr"]
      ):
        bot_response = (
            "When browsing books, you can click the **'📱 WhatsApp QR'** button"
            " next to any listing. It will generate a custom QR code containing"
            " a pre-filled message that you can scan with your phone camera to"
            " chat directly with the seller on WhatsApp."
        )
      elif any(
          kw in query_lower for kw in ["sold", "remove", "status", "delete"]
      ):
        bot_response = (
            "To mark a book as sold, navigate to **'Browse available"
            " books'**, click **'Mark as Sold'** on your listing, and enter your"
            " 4-digit seller PIN to securely update its status."
        )
      elif any(
          kw in query_lower
          for kw in [
              "department",
              "departments",
              "streams",
              "subjects",
              "how many",
          ]
      ):
        bot_response = (
            f"There are **{len(departments_list)} departments** listed on the"
            " platform, covering Science, Arts, Commerce, and professional"
            " courses like BBA and Law. You can view them all when listing or"
            " filtering books!"
        )
      elif any(kw in query_lower for kw in ["college", "prabhu", "pjc", "where"]):
        bot_response = (
            "This platform is maintained by **Prabhu Jagatbandhu College**"
            " (Andul-Mouri, Howrah, Pin-711302) as a student welfare initiative"
            " managed by Dr. Kisor Mukhopadhyay to help students pass down"
            " books sustainably."
        )
      else:
        bot_response = (
            "I'm not quite sure about that specific query. You can ask me"
            " questions about **what this app is**, **listing books**,"
            " **uploading photos**, **recovering your PIN**, **using WhatsApp QR codes**, or"
            " **marking books as sold**!"
        )

    st.session_state.chatbot_messages.append(
        {"role": "assistant", "content": bot_response}
    )
    with st.chat_message("assistant"):
      st.markdown(bot_response)

# ==========================================
# 5. ABOUT SECTION (Attractive Front-end Landing)
# ==========================================
else:
  st.markdown(
      _h("""<div class="section-header"><h2>ℹ️ About PJC Textbook Exchange</h2>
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
        <p style="font-size: 1.1rem; color: #145A32; margin-bottom: 0.4rem;"><strong>Maintained by Dr. Kisor Mukhopadhyay</strong></p>
        <p style="color: #666; margin: 0;">Prabhu Jagatbandhu College • Andul-Mouri, Howrah • Student Welfare Initiative</p>
      </div>"""),
      unsafe_allow_html=True,
  )


# --- Footer: a little bookshelf with books that take turns leaning out ---
_spines = [("#0b3d2a", "#27ae60", 54), ("#7b1d1d", "#d35400", 62), ("#1a3a6b", "#3498db", 48), ("#7d4a0a", "#f39c12", 58),
           ("#3b2a6b", "#8e44ad", 52), ("#145a32", "#58d68d", 64), ("#5b2c0a", "#b9770e", 50), ("#0e4d5c", "#17a2b8", 60)] * 3
st.markdown(
    _h('<div class="custom-footer"><div class="shelf">'
       + "".join(f'<i style="height:{h}px;background:linear-gradient(90deg,{a},{b});--d:{n * 0.35}s"></i>'
                 for n, (a, b, h) in enumerate(_spines))
       + "</div><p>Prabhu Jagatbandhu College • Student Welfare Initiative • Textbook Exchange Platform</p></div>"),
    unsafe_allow_html=True,
)
