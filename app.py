import html
import json
from pathlib import Path

import altair as alt
import mysql.connector
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# ---------------------------------------------------------------------------
# PAGE CONFIG + PALETTE (black, white, graphite, silver)
# ---------------------------------------------------------------------------
st.set_page_config(page_title="MARQUE", layout="wide", initial_sidebar_state="collapsed")

BLACK, SILVER, MUTED, HAIR = "#0A0A0B", "#B8BBC0", "#6B6F76", "#E3E4E6"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500&display=swap');
html,body,.stApp,button,input{font-family:'Inter',sans-serif}
.stApp{background:#fff;color:#0A0A0B}
#MainMenu,footer,header[data-testid="stHeader"],[data-testid="stToolbar"]{display:none!important}
div.block-container{max-width:100%;padding:0!important;position:relative}
div.block-container>div[data-testid="stVerticalBlock"]{gap:0}

/* Navigation: thin bar floating over the hero, wordmark centred */
.st-key-nav{position:fixed;top:0;left:0;right:0;z-index:50;padding:1.4rem 4vw;border-bottom:1px solid rgba(255,255,255,.14);background:#0A0A0B;transition:background .4s,padding .4s,border-color .4s}
.st-key-nav [data-testid="stVerticalBlock"]{gap:0}
.wm{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);padding-left:.55em;color:#fff;font-weight:500;font-size:1.05rem;letter-spacing:.55em}
[data-testid="stRadio"] label>div:first-child{display:none}
.st-key-nav [role="radiogroup"]{gap:2.2rem}
.st-key-nav label{padding:.3rem 0;border-bottom:1px solid transparent;cursor:pointer;transition:border-color .3s}
.st-key-nav label p{color:rgba(255,255,255,.82);font-size:.82rem;font-weight:400;transition:color .3s}
.st-key-nav label:hover p,.st-key-nav label:has(input:checked) p{color:#fff}
.st-key-nav label:has(input:checked){border-bottom-color:#fff}

/* Scroll progress line + sticky nav states (classes are set by the motion script) */
.stApp::before{content:"";position:fixed;top:0;left:0;width:100%;height:2px;background:#B87A4B;transform:scaleX(var(--pg,0));transform-origin:left;z-index:60;pointer-events:none}
html.mq-js:not(.mq-scrolled) .st-key-nav{background:transparent}
html.mq-scrolled .st-key-nav{padding:.85rem 4vw;border-bottom-color:rgba(255,255,255,.1)}

/* Nav buttons: animated copper underline */
.st-key-nav [data-testid="stHorizontalBlock"]{gap:.5rem}
.st-key-nav .stButton>button{position:relative;background:transparent!important;border:0!important;border-radius:0!important;padding:.3rem 0!important;min-height:0!important;width:auto;box-shadow:none!important;outline:none!important;color:rgba(255,255,255,.72)!important;transition:color .3s,transform .4s}
.st-key-nav .stButton>button p{color:inherit!important;font-size:.82rem;font-weight:400;white-space:nowrap}
.st-key-nav .stButton>button::after{content:"";position:absolute;left:0;right:0;bottom:0;height:1px;background:#B87A4B;transform:scaleX(0);transform-origin:right;transition:transform .5s cubic-bezier(.2,.7,.2,1)}
.st-key-nav .stButton>button:hover{color:#fff!important;transform:translateY(-1px)}
.st-key-nav .stButton>button:hover::after,.st-key-nav .stButton>button[kind="primary"]::after,.st-key-nav .stButton>button[data-testid="stBaseButton-primary"]::after{transform:scaleX(1);transform-origin:left}
.st-key-nav .stButton>button[kind="primary"],.st-key-nav .stButton>button[data-testid="stBaseButton-primary"]{color:#fff!important}
.st-key-nav [data-testid="stColumn"]:nth-child(n+4) .stButton,.st-key-nav [data-testid="column"]:nth-child(n+4) .stButton{display:flex;justify-content:flex-end}

/* Home: fixed "stage" holding the car drawing; the hero text scrolls over it, dark sections later cover it */
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes rise{from{transform:translateY(105%)}}
@keyframes fadeup{from{opacity:0;transform:translateY(14px)}}
.stage{position:fixed;inset:0;z-index:0;background:#0A0A0B;display:flex;align-items:center;justify-content:flex-end;padding:0 3vw;pointer-events:none;opacity:calc(1 - var(--ex,0))}
.stage svg{width:min(58vw,1020px);height:auto;margin-top:7vh}
.dr path,.dr circle{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 2.6s cubic-bezier(.4,0,.2,1) var(--d,.3s) both}
html.mq-js .bp1{opacity:clamp(0,calc((var(--sp,0) - .08) * 3),1)}
html.mq-js .bp2{opacity:clamp(0,calc((var(--sp,0) - .3) * 3),1)}
html.mq-js .bp3{opacity:clamp(0,calc((var(--sp,0) - .6) * 4),1)}
html.mq-js .bpd path{stroke-dasharray:1;stroke-dashoffset:calc(1 - clamp(0,calc((var(--sp,0) - .3) * 2.5),1))}
html.mq-js:not(.mq-reduce) .stage svg{transform:translate3d(0,calc(var(--py,0) * -.05px),0) scale(calc(1 + var(--sp,0) * .05))}
html.mq-js:not(.mq-reduce) .hh{transform:translateY(calc(var(--py,0) * .1px))}
.st-key-homehero{position:relative;z-index:2;min-height:175vh;padding:9rem 4vw 4rem}
.hh h1{font-size:clamp(2.6rem,4.8vw,5rem);font-weight:300;letter-spacing:-.05em;line-height:1;color:#fff;margin:0 0 1.8rem;padding:0}
.ln{display:block;overflow:hidden;padding-bottom:.1em}
.ln>span{display:block;animation:rise 1.2s cubic-bezier(.2,.7,.2,1) var(--d,0s) both}
.hh p{color:#B8BBC0;font-size:1.08rem;line-height:1.7;max-width:29rem;margin:0 0 1.6rem;animation:fadeup 1s .7s both}
.st-key-homehero .stButton{animation:fadeup 1s .95s both}
.st-key-homehero .stButton>button{background:#fff!important;color:#0A0A0B!important;border:1px solid #fff!important;border-radius:0!important;height:3.4rem;padding:0 2.2rem!important;width:auto;transition:background .35s,color .35s,transform .35s}
.st-key-homehero .stButton>button p{color:inherit!important;font-size:.95rem;font-weight:500}
.st-key-homehero .stButton>button:hover{background:transparent!important;color:#fff!important;transform:translateY(-2px)}
.story{margin-top:62vh;max-width:36rem}
.story .k{color:#B87A4B;font-size:.78rem;letter-spacing:.16em;text-transform:uppercase;margin-bottom:1.1rem}
.story h2{font-size:clamp(1.8rem,3.2vw,3rem);font-weight:300;letter-spacing:-.03em;line-height:1.15;color:#fff;margin:0;padding:0}

/* Scroll reveals: content is only hidden once the motion script is running, so nothing is lost if it fails */
html.mq-js .rv{opacity:0;transform:translateY(32px);transition:opacity 1s cubic-bezier(.2,.7,.2,1) var(--d,0s),transform 1s cubic-bezier(.2,.7,.2,1) var(--d,0s)}
html.mq-js .rv.in{opacity:1;transform:none}

/* Home sections (dark, opaque so they cover the stage) */
.st-key-home{position:relative;z-index:5;background:#0A0A0B;padding:7rem 4vw 3rem;border-top:1px solid #1E2024}
.stats.four{grid-template-columns:repeat(4,1fr);gap:2rem;margin-bottom:8rem}
.st-key-home .stat{border-top-color:#3A3D42}
.st-key-home .stat .n{color:#fff;font-size:clamp(1.8rem,3.1vw,3.2rem);letter-spacing:-.04em;font-variant-numeric:tabular-nums}
.st-key-home .stat .l{color:#8D9096}
.ed{display:grid;grid-template-columns:5fr 7fr;gap:6vw;margin-bottom:9rem}
.ed h2{font-size:clamp(2rem,4vw,3.8rem);font-weight:300;letter-spacing:-.04em;line-height:1.05;color:#fff;margin:0;padding:0}
.ed .it{border-top:1px solid #3A3D42;padding:1.4rem 0 1.8rem}
.ed .it h3{font-size:.78rem;letter-spacing:.14em;text-transform:uppercase;font-weight:500;color:#B87A4B;margin:0 0 .7rem;padding:0}
.ed .it p{color:#B8BBC0;font-size:1.02rem;line-height:1.75;margin:0;max-width:34rem}
.sec{font-size:clamp(1.8rem,3vw,2.8rem);font-weight:300;letter-spacing:-.03em;color:#fff;margin-bottom:2.5rem}
.hr{border-top:1px solid #3A3D42}
.st-key-features [data-testid="stHorizontalBlock"]{padding:2.2rem 0;border-top:1px solid #3A3D42;align-items:center}
.fn{color:#8D9096;font-size:.85rem}.fd{color:#B8BBC0;font-size:.98rem;line-height:1.7}
.st-key-features .stButton>button{position:relative;background:transparent!important;border:0!important;border-radius:0!important;padding:0!important;min-height:0!important;width:auto;box-shadow:none!important;color:#fff!important;text-align:left;transition:color .4s,transform .6s cubic-bezier(.2,.7,.2,1)}
.st-key-features .stButton>button p{color:inherit!important;font-size:clamp(1.9rem,3.6vw,3.4rem);font-weight:300;letter-spacing:-.045em;line-height:1.1}
.st-key-features .stButton>button p::after{content:"→";display:inline-block;margin-left:0;opacity:0;transition:opacity .4s,margin .5s cubic-bezier(.2,.7,.2,1)}
.st-key-features .stButton>button:hover{color:#C98F62!important;transform:translateX(18px)}
.st-key-features .stButton>button:hover p::after{opacity:1;margin-left:.35em}
.credit{border-top:1px solid #3A3D42;margin-top:5rem;padding-top:1.5rem;color:#8D9096;font-size:.82rem;line-height:1.8;max-width:48rem}
.credit a{color:#fff}
html.mq-reduce .rv,html.mq-reduce .cu{opacity:1!important;transform:none!important;transition:none!important}
html.mq-reduce .bp1,html.mq-reduce .bp2,html.mq-reduce .bp3{opacity:1!important}
html.mq-reduce .bpd path{stroke-dashoffset:0!important}
@media (prefers-reduced-motion:reduce){.ln>span,.hh p,.st-key-homehero .stButton,.dr path,.dr circle{animation:none!important}.dr path,.dr circle{stroke-dashoffset:0}}
@media (max-width:900px){.ed{grid-template-columns:1fr}.stats.four{grid-template-columns:repeat(2,1fr)}.stage{opacity:calc((1 - var(--ex,0)) * .5);align-items:flex-start}.stage svg{width:94vw;margin-top:16vh}.st-key-homehero{min-height:140vh}}

/* Hero: full-bleed photograph fading into the black tools band */
.hero{position:relative;min-height:90vh;display:flex;align-items:flex-end;padding:0 4vw 6rem;
background:radial-gradient(120% 90% at 70% 15%,#2B2E33 0%,#0A0A0B 72%) center/cover no-repeat}
.hero::before{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,10,11,.6) 0%,rgba(10,10,11,0) 32%,rgba(10,10,11,.35) 62%,#0A0A0B 100%)}
.hero>div{position:relative}
.hero h1 a,[data-testid="stHeaderActionElements"]{display:none!important}
.hero h1{font-size:clamp(3rem,8.2vw,8.2rem);font-weight:300;letter-spacing:-.05em;line-height:.95;color:#fff;margin:0 0 1.8rem;padding:0;text-shadow:0 2px 24px rgba(0,0,0,.4)}
.hero p{max-width:27rem;color:#C9CBCF;font-size:1.05rem;line-height:1.65;margin:0;text-shadow:0 1px 14px rgba(0,0,0,.5)}

/* Tools band (black, continues the hero) */
.st-key-tools{background:#0A0A0B;padding:1rem 4vw 5.5rem}
.st-key-tools [data-testid="stWidgetLabel"] p{color:#8D9096;font-size:.78rem;font-weight:400}
.st-key-tools .blurb{color:#8D9096;font-size:.95rem;line-height:1.7;max-width:32rem}
[data-testid="stForm"]{border:0;padding:0}
/* Inputs: one shared field style for st.text_input and st.number_input */
.st-key-tools [data-testid="stTextInput"] div[data-baseweb="input"],.st-key-tools [data-testid="stNumberInput"] [data-testid="stNumberInputContainer"]{display:flex;align-items:center;box-sizing:border-box;height:3.6rem;background:#F2F2F3!important;border:1px solid #B8BBC0!important;border-radius:0!important;overflow:hidden;transition:border-color .3s,box-shadow .3s,background .3s}
.st-key-tools [data-testid="stTextInput"] div[data-baseweb="input"]:hover,.st-key-tools [data-testid="stNumberInput"] [data-testid="stNumberInputContainer"]:hover{background:#fff!important;border-color:#fff!important}
.st-key-tools [data-testid="stTextInput"] div[data-baseweb="input"]:focus-within,.st-key-tools [data-testid="stNumberInput"] [data-testid="stNumberInputContainer"]:focus-within{background:#fff!important;border-color:#fff!important;box-shadow:0 0 0 2px rgba(255,255,255,.55)}
.st-key-tools [data-testid="stNumberInput"] [data-baseweb="input"],.st-key-tools [data-testid="stNumberInput"] [data-baseweb="base-input"],.st-key-tools [data-testid="stTextInput"] [data-baseweb="base-input"]{background:transparent!important;border:0!important;border-radius:0!important;box-shadow:none!important;height:100%;flex:1}
.st-key-tools [data-testid="stTextInput"],.st-key-tools [data-testid="stNumberInput"],.st-key-tools [data-testid="stFormSubmitButton"]{margin:0}
.st-key-tools input,.st-key-tools input:hover,.st-key-tools input:focus,.st-key-tools input:active{background:transparent!important;color:#111111!important;-webkit-text-fill-color:#111111!important;caret-color:#111111!important;font-size:1.4rem!important;font-weight:300!important;padding:0 1rem!important;height:100%;opacity:1!important}
.st-key-tools input::selection{background:#111111!important;color:#fff!important;-webkit-text-fill-color:#fff!important}
.st-key-tools input::placeholder{color:#6B6F76!important;-webkit-text-fill-color:#6B6F76!important;opacity:1!important}
.st-key-tools input:-webkit-autofill,.st-key-tools input:-webkit-autofill:focus{-webkit-box-shadow:0 0 0 100px #F2F2F3 inset!important;-webkit-text-fill-color:#111111!important}
.st-key-tools [data-testid="stNumberInputStepUp"],.st-key-tools [data-testid="stNumberInputStepDown"]{background:transparent!important;color:#111111!important;border:0!important;border-left:1px solid #B8BBC0!important;border-radius:0!important;height:100%;transition:background .25s}
.st-key-tools [data-testid="stNumberInputStepUp"]:hover,.st-key-tools [data-testid="stNumberInputStepDown"]:hover{background:#E3E4E6!important}
.st-key-tools [data-testid="stNumberInputStepUp"] svg,.st-key-tools [data-testid="stNumberInputStepDown"] svg,.st-key-tools [data-testid="stNumberInputStepUp"] svg *,.st-key-tools [data-testid="stNumberInputStepDown"] svg *{fill:#111111!important;color:#111111!important}
.st-key-tools [data-testid="stNumberInputStepUp"]:disabled,.st-key-tools [data-testid="stNumberInputStepDown"]:disabled{opacity:.35}
.st-key-tools [data-testid="stRadio"] [role="radiogroup"]{gap:.6rem;flex-wrap:wrap}
.st-key-tools [data-testid="stRadio"] label{border:1px solid rgba(255,255,255,.4);padding:.65rem 1.2rem;cursor:pointer;transition:all .25s}
.st-key-tools [data-testid="stRadio"] label p{color:#fff;font-size:.9rem}
.st-key-tools [data-testid="stRadio"] label:hover{border-color:#fff}
.st-key-tools [data-testid="stRadio"] label:has(input:checked){background:#fff;border-color:#fff}
.st-key-tools [data-testid="stRadio"] label:has(input:checked) p{color:#0A0A0B}
.st-key-tools [data-testid="stSlider"] div[role="slider"]{background:#fff;box-shadow:none}
.st-key-tools [data-testid="stSliderThumbValue"]{color:#fff;font-size:.95rem}
.st-key-tools [data-testid="stTickBarMin"],.st-key-tools [data-testid="stTickBarMax"]{color:#8D9096}
.st-key-tools [data-testid="stFormSubmitButton"]>button,.st-key-tools .stButton>button{width:100%;background:#fff;color:#0A0A0B;border:1px solid #fff;border-radius:0;height:3.6rem;margin:0;padding:0 2rem;transition:background .3s,color .3s}
.st-key-tools [data-testid="stFormSubmitButton"]>button p,.st-key-tools .stButton>button p{font-size:.95rem;font-weight:500}
.st-key-tools [data-testid="stFormSubmitButton"]>button:hover,.st-key-tools .stButton>button:hover{background:transparent;color:#fff}

div[data-baseweb="popover"]>div{background:#17191C!important;border:1px solid rgba(184,187,192,.3)!important;border-radius:0!important}
div[data-baseweb="popover"] [role="option"],div[data-baseweb="popover"] li{background:#17191C!important;color:#fff!important}
div[data-baseweb="popover"] [role="option"]:hover,div[data-baseweb="popover"] [aria-selected="true"]{background:#2A2D31!important}

/* Results (white) */
.st-key-results{background:#fff;padding:5.5rem 4vw 6rem;min-height:36vh}
.rhead{font-size:clamp(1.8rem,3vw,2.8rem);font-weight:300;letter-spacing:-.03em;margin-bottom:3rem}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:3rem;margin-bottom:5rem}
.stat{border-top:1px solid #0A0A0B;padding-top:1.5rem}
.stat .n{font-size:clamp(3rem,6.2vw,6.2rem);font-weight:300;letter-spacing:-.05em;line-height:1}
.stat .n.t{font-size:clamp(2rem,3.6vw,3.6rem);line-height:1.15;letter-spacing:-.04em;padding:.7rem 0}
.stat .l{color:#6B6F76;font-size:.85rem;margin-top:1rem}
table.spec{width:100%;border-collapse:collapse}
table.spec th{color:#6B6F76;font-size:.78rem;font-weight:400;text-align:left;padding:0 1rem 1rem 0;border-bottom:1px solid #0A0A0B}
table.spec td{padding:1.3rem 1rem 1.3rem 0;border-bottom:1px solid #E3E4E6;font-size:.95rem;color:#3A3D42;transition:background .25s}
table.spec td.lead{font-size:1.3rem;font-weight:400;letter-spacing:-.02em;color:#0A0A0B}
table.spec tbody tr:hover td{background:#F6F6F7}
table.spec .r,table.spec td.mpg{text-align:right;width:24%}
.mpg .v{font-size:2rem;font-weight:300;letter-spacing:-.03em;color:#0A0A0B}
.bar{height:1px;background:#E3E4E6;margin-top:.6rem}
.bar i{display:block;height:1px;background:#0A0A0B;transition:height .25s}
tr:hover .bar i{height:3px}
.na{color:#767A82}
.note{color:#6B6F76;font-size:.8rem;line-height:1.7;margin-top:1.6rem;max-width:44rem}
.empty{border-top:1px solid #0A0A0B;padding-top:2rem}
.empty .t{font-size:clamp(1.8rem,3vw,2.8rem);font-weight:300;letter-spacing:-.03em;color:#7A7E85}
.empty.warn .t{color:#0A0A0B}
.empty .s{color:#6B6F76;margin-top:1rem;font-size:.95rem;max-width:34rem}
[data-testid="stSpinner"]{color:#6B6F76;font-size:.9rem}
#vg-tooltip-element{background:#0A0A0B!important;color:#fff!important;border:0!important;border-radius:0!important;font-family:'Inter',sans-serif!important;padding:.8rem 1rem!important;box-shadow:none!important}
#vg-tooltip-element td.key{color:#B8BBC0!important}

/* ===== Detail layer: page intros, results, loaders, charts, home details ===== */
.lab{color:#B87A4B;font-size:.74rem;letter-spacing:.16em;text-transform:uppercase;margin-bottom:1.4rem;animation:fadeup .9s .05s both}
.hero p{animation:fadeup 1s .6s both}
.hero h1 .ln.out>span{color:transparent;-webkit-text-stroke:1.2px #fff}
html.mq-js:not(.mq-reduce) .hero>div{transform:translateY(calc(var(--py,0) * .12px))}
.st-key-tools [data-testid="stFormSubmitButton"]>button:hover,.st-key-tools .stButton>button:hover{transform:translateY(-2px)}
.st-key-tools [data-testid="stFormSubmitButton"]>button,.st-key-tools .stButton>button{transition:background .3s,color .3s,transform .3s}
.st-key-results [data-baseweb="select"]>div{border-radius:0!important;border-color:#B8BBC0!important}
.st-key-results [data-baseweb="tag"]{background:#0A0A0B!important;border-radius:0!important}
.st-key-results [data-baseweb="tag"] span,.st-key-results [data-baseweb="tag"] svg{color:#fff!important;fill:#fff!important}
.ea{width:5.5rem;height:3rem;display:block;margin-bottom:1.4rem}.ea circle,.ea path{vector-effect:non-scaling-stroke}
.ld{display:flex;align-items:center;gap:1.4rem;padding:3rem 0;border-top:1px solid #0A0A0B;animation:fadeup .5s both}
.ld svg{width:3.4rem;height:3.4rem;fill:none;stroke:#0A0A0B;stroke-width:1}
.ld .sp{stroke-dasharray:10 8;transform-origin:30px 30px;animation:spin 2.4s linear infinite}
.ld .lt{font-size:1.1rem;font-weight:300}
.ld .ll{flex:1;max-width:14rem;height:1px;background:#E3E4E6;overflow:hidden}
.ld .ll i{display:block;width:40%;height:1px;background:#B87A4B;animation:slide 1.4s ease-in-out infinite}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes slide{from{transform:translateX(-100%)}to{transform:translateX(260%)}}
.cap{color:#6B6F76;font-size:.8rem;margin:3rem 0 1rem}

/* Vehicle Search: specification rows */
.vr{display:grid;grid-template-columns:.35fr 2.4fr 1.3fr 1.2fr 1.5fr;gap:1.5rem;align-items:center;padding:1.6rem 0;border-bottom:1px solid #E3E4E6;position:relative;transition:padding .45s cubic-bezier(.2,.7,.2,1)}
.vr::after{content:"";position:absolute;left:0;bottom:-1px;height:1px;width:100%;background:#0A0A0B;transform:scaleX(0);transform-origin:left;transition:transform .6s cubic-bezier(.2,.7,.2,1)}
.vr:hover::after{transform:scaleX(1)}.vr:hover{padding-left:.6rem}
.vr .ix{color:#6B6F76;font-size:.8rem}
.vr .nm{font-size:1.6rem;font-weight:300;letter-spacing:-.03em;line-height:1.1}
.vr .sub{color:#6B6F76;font-size:.85rem;margin-top:.4rem}
.lb{color:#6B6F76;font-size:.72rem;margin-bottom:.5rem}
.vr .v{font-size:1.5rem;font-weight:300;letter-spacing:-.02em;font-variant-numeric:tabular-nums}.vr .big{font-size:2.4rem}
.vr .u{color:#6B6F76;font-size:.85rem;margin-left:.3rem}
.meter{height:1px;background:#E3E4E6;margin-top:.7rem}
.meter i{display:block;height:1px;background:#0A0A0B;transform-origin:left;transition:transform 1.3s cubic-bezier(.2,.7,.2,1) .15s}
html.mq-js .rv:not(.in) .meter i,html.mq-js .rv:not(.in) .fill{transform:scaleX(0)}
.pips{display:flex;flex-wrap:wrap;gap:.3rem}
.pip{width:.45rem;height:.45rem;border:1px solid #0A0A0B;border-radius:50%;display:block;transition:background .3s}
.vr:hover .pip{background:#0A0A0B}
.cn{color:#6B6F76;font-size:.8rem;margin-top:.5rem}

/* Fuel Economy Filters: gauges + animated bars */
.feat{display:grid;grid-template-columns:1.5fr 1fr;gap:5rem;margin-bottom:4rem}
.fcol{display:grid;gap:3rem;align-content:start}
.fh{border-top:1px solid #0A0A0B;padding-top:1.5rem}
.fh .k{color:#6B6F76;font-size:.78rem}
.fh .nm{font-size:clamp(2rem,4vw,4rem);font-weight:300;letter-spacing:-.045em;line-height:1.05;margin:.8rem 0 .5rem}
.fh .sub{color:#6B6F76;font-size:.95rem}
.fs .nm{font-size:1.7rem}
.gwrap{position:relative;max-width:360px;margin-top:2rem}.fs .gwrap{max-width:200px;margin-top:1rem}
.gg{width:100%;display:block}.gg path{fill:none;stroke-linecap:round;stroke-width:1.6}
.gg .tr{stroke:#E3E4E6}.gg .v{stroke:#0A0A0B;stroke-dasharray:1;transition:stroke-dashoffset 1.8s cubic-bezier(.2,.7,.2,1)}
html.mq-js .rv:not(.in) .gg .v{stroke-dashoffset:1!important}
.gnum{position:absolute;left:0;right:0;bottom:4%;text-align:center}
.gnum .n{font-size:3.4rem;font-weight:300;letter-spacing:-.04em;line-height:1}.fs .gnum .n{font-size:1.9rem}
.gnum .l{color:#6B6F76;font-size:.78rem;margin-top:.3rem}
.br{position:relative;display:grid;grid-template-columns:minmax(9rem,16rem) 1fr 5rem;gap:1.5rem;align-items:center;padding:.85rem 0;border-bottom:1px solid #E3E4E6;transition:background .3s}
.br:hover{background:#F6F6F7}
.bl{font-size:.95rem}.bl small{display:block;color:#6B6F76;font-size:.75rem;margin-top:.15rem}
.bt{height:8px;background:#F0F1F2}.fill{display:block;height:8px;transform-origin:left;transition:transform 1.3s cubic-bezier(.2,.7,.2,1)}
.bv{text-align:right;font-size:1.1rem;font-weight:300}
.tip{position:absolute;left:50%;top:-.2rem;transform:translate(-50%,-100%) translateY(6px);background:#0A0A0B;color:#fff;font-size:.78rem;line-height:1.6;padding:.6rem .8rem;opacity:0;pointer-events:none;transition:opacity .25s,transform .25s;z-index:5;white-space:nowrap}
.br:hover .tip{opacity:1;transform:translate(-50%,-100%)}
.tip b{color:#B8BBC0;font-weight:400;margin-right:.5rem}

/* Manufacturer Comparison: side-by-side panels */
.cmp{display:grid;gap:3rem;margin:2.5rem 0 4rem}
.cp{border-top:3px solid #0A0A0B;padding-top:1.4rem}
.cp .k{color:#6B6F76;font-size:.78rem}.cp .nm{font-size:1.5rem;letter-spacing:-.02em;margin:.4rem 0 1.4rem}
.cp .n{font-size:clamp(2.6rem,5vw,4.6rem);font-weight:300;letter-spacing:-.05em;line-height:1;font-variant-numeric:tabular-nums}
.cp .l{color:#6B6F76;font-size:.8rem;margin:.5rem 0 1rem}.cp .dl{font-size:.9rem;margin:1rem 0 .4rem}
.cp .meter{height:2px}.cp .meter i{height:2px}

/* Home details */
.idx{display:flex;align-items:center;gap:1.2rem;color:#8D9096;font-size:.76rem;letter-spacing:.14em;text-transform:uppercase;margin-bottom:2.4rem}
.idx span:first-child{color:#B87A4B}
.dv{flex:1;height:1px;background:#3A3D42;transform-origin:left;transition:transform 1.4s cubic-bezier(.2,.7,.2,1)}
html.mq-js .dv:not(.in){transform:scaleX(0)}
.mk{display:block;overflow:hidden;padding-bottom:.12em}
.mk>span{display:block;transition:transform 1.1s cubic-bezier(.2,.7,.2,1) var(--d,0s)}
html.mq-js .msk:not(.in) .mk>span{transform:translateY(105%)}
.bignum{font-size:clamp(7rem,16vw,15rem);font-weight:200;line-height:.8;color:transparent;-webkit-text-stroke:1px #34373C;letter-spacing:-.06em;margin-bottom:2rem}
html.mq-js:not(.mq-reduce) .bignum{transform:translateY(calc(var(--py,0) * -.02px))}
.pipe{position:relative;display:grid;grid-template-columns:repeat(4,1fr);gap:2rem;padding-top:2.4rem;margin:3rem 0 9rem}
.pipe .pl{position:absolute;left:0;right:0;top:0;height:1px;background:#3A3D42;transform-origin:left;transition:transform 1.6s cubic-bezier(.2,.7,.2,1)}
html.mq-js .pipe:not(.in) .pl{transform:scaleX(0)}
.pipe .st{position:relative}
.pipe .st::before{content:"";position:absolute;left:0;top:-2.4rem;width:7px;height:7px;margin-top:-3px;background:#B87A4B}
.pipe .st span{color:#8D9096;font-size:.78rem}
.pipe h3{font-size:1.15rem;font-weight:400;color:#fff;margin:.6rem 0 .6rem;padding:0}
.pipe p{color:#B8BBC0;font-size:.92rem;line-height:1.7;margin:0}
.cue{position:absolute;left:4vw;top:calc(100vh - 6.5rem);display:flex;align-items:center;gap:1rem;color:#8D9096;font-size:.72rem;letter-spacing:.16em;text-transform:uppercase}
.cue i{width:3rem;height:1px;background:#8D9096;transform-origin:left;animation:cue 2.2s ease-in-out infinite}
@keyframes cue{50%{transform:scaleX(.3)}}
@keyframes fadein{from{opacity:0}}
@keyframes flow{to{stroke-dashoffset:-56}}
.grid{animation:fadein 1.6s both}
.flow path{stroke-dasharray:5 9;animation:flow 5s linear infinite}
html.mq-js .cons{opacity:calc(1 - var(--sp,0) * .65)}
.bp1{transition:opacity .5s}
html.mq-intro.mq-js .bp1{opacity:max(.5,clamp(0,calc((var(--sp,0) - .08) * 3),1))}
html.mq-reduce *,html.mq-reduce *::before,html.mq-reduce *::after{transition-duration:.001ms!important;animation-duration:.001ms!important;animation-iteration-count:1!important}
@media (max-width:900px){.vr{grid-template-columns:1fr 1fr}.feat,.pipe{grid-template-columns:1fr}.br{grid-template-columns:1fr 3rem}.bt{grid-column:1/-1}.cue{display:none}}

/* Footer + responsive */
.foot{background:#0A0A0B;color:#8D9096;padding:2.5rem 4vw;display:flex;justify-content:space-between;font-size:.78rem;border-top:1px solid #1E2024}
.foot b{color:#fff;font-weight:500;letter-spacing:.45em}
@media (max-width:900px){.stats{grid-template-columns:1fr}.hero{min-height:70vh}.wm{font-size:.9rem}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# DATABASE ACCESS (unchanged: same connection, same secrets, parameterized SQL)
# ---------------------------------------------------------------------------
@st.cache_resource
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        port=3306,
        user="vehicle_user",
        password=st.secrets["mysql_password"],
        database="vehicle_comparison_db"
    )


def run_query(query, params=None):
    conn = get_connection()
    try:
        conn.ping(reconnect=True, attempts=3, delay=1)
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, params or ())
            return pd.DataFrame(cursor.fetchall())
        finally:
            cursor.close()
    except mysql.connector.Error:
        st.cache_resource.clear()
        raise


def safe_query(query, params=None):
    """Show a clean error instead of a traceback if MySQL fails."""
    try:
        return run_query(query, params)
    except mysql.connector.Error as err:
        st.error(f"Database error: {err}")
        return None


# ---------------------------------------------------------------------------
# UI COMPONENTS (presentation only; no database logic)
# ---------------------------------------------------------------------------
PAGES = {  # nav label -> (photo key, headline, one-line description)
    "Vehicle Search": ("search", "Every model.<br>Measured.",
                       "Browse the EPA catalogue by manufacturer and model year."),
    "Fuel Economy Filters": ("filters", "Narrow<br>the field.",
                             "Fuel type, drivetrain and model year, read directly from the database."),
    "Manufacturer Comparison": ("compare", "Efficiency,<br>ranked.",
                                "Manufacturers ordered by average combined fuel economy."),
}


KICKERS = {"Vehicle Search": "Specification configurator", "Fuel Economy Filters": "Efficiency index",
           "Manufacturer Comparison": "Fleet analytics"}


def hero(page):
    """Photo hero (static/hero_<page>.jpg, else hero.jpg) with a masked line-by-line headline."""
    key, headline, text = PAGES[page]
    style = ""
    for name in [f"hero_{key}.{e}" for e in ("jpg", "jpeg", "png", "webp")] + ["hero.jpg"]:
        if (Path(__file__).parent / "static" / name).exists():
            style = f' style="background-image:url(/app/static/{name})"'
            break
    lines = headline.split("<br>")
    h1 = "".join(f'<span class="ln{" out" if j else ""}"><span style="--d:{.15 + .17 * j:.2f}s">{t}</span></span>'
                 for j, t in enumerate(lines))
    st.markdown(f'<div class="hero"{style}><div><div class="lab">{KICKERS[page]}</div><h1>{h1}</h1><p>{text}</p></div></div>',
                unsafe_allow_html=True)


def heading(text):
    st.markdown(f'<div class="rhead">{html.escape(text)}</div>', unsafe_allow_html=True)


def esc(v):
    return html.escape(str(v))


def loader(label):
    """Custom loading state. Returns a placeholder; call .empty() on it once the query returns."""
    ph = st.empty()
    ph.markdown('<div class="ld"><svg viewBox="0 0 60 60" aria-hidden="true"><circle cx="30" cy="30" r="26"/>'
                '<circle class="sp" cx="30" cy="30" r="18"/><circle cx="30" cy="30" r="4"/></svg>'
                f'<div class="lt">{esc(label)}</div><div class="ll"><i></i></div></div>', unsafe_allow_html=True)
    return ph


def empty(title, text, warn=False):
    art = ('<svg class="ea" viewBox="0 0 120 60" aria-hidden="true"><g class="dr" fill="none" stroke="#9A9EA5" stroke-width="1">'
           + C(60, 30, 26) + C(60, 30, 18) + C(60, 30, 4) + P("M10 30H110M60 2V58") + P("M10 54H110M10 50V58M110 50V58") + '</g></svg>')
    st.markdown(f'<div class="empty{" warn" if warn else ""}">{art}<div class="t">{esc(title)}</div>'
                f'<div class="s">{esc(text)}</div></div>', unsafe_allow_html=True)


def stats(items):
    """Oversized figures computed from the query results."""
    body = "".join(f'<div class="stat rv"><div class="n{" t" if isinstance(n, str) and len(n) > 7 else ""}">'
                   f'{html.escape(str(n))}</div><div class="l">{html.escape(l)}</div></div>' for n, l in items)
    st.markdown(f'<div class="stats">{body}</div>', unsafe_allow_html=True)


def note(text):
    st.markdown(f'<div class="note">{text}</div>', unsafe_allow_html=True)


def cell(v):
    missing = v is None or (not isinstance(v, str) and pd.isna(v))
    return '<span class="na">—</span>' if missing else html.escape(str(v))


def spec_sheet(view, mpg, mpg_head, lead=0, fmt="{:g}"):
    """Technical-data table. The last column pairs each MPG value with a hairline bar scaled to the best row."""
    top = mpg.max() if mpg.notna().any() else 1
    head = "".join(f"<th>{html.escape(c)}</th>" for c in view.columns)
    head += f'<th class="r">{html.escape(mpg_head)}</th>'
    rows = ""
    for i in range(len(view)):
        tds = "".join(f'<td class="{"lead" if j == lead else ""}">{cell(v)}</td>'
                      for j, v in enumerate(view.iloc[i]))
        m = mpg.iloc[i]
        if pd.notna(m):
            last = (f'<div class="v">{fmt.format(m)}</div>'
                    f'<div class="bar"><i style="width:{m / top * 100:.1f}%"></i></div>')
        else:
            last = '<span class="na">—</span>'
        rows += f'<tr>{tds}<td class="mpg">{last}</td></tr>'
    st.markdown(f'<table class="spec"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>',
                unsafe_allow_html=True)


def mpg_stats(df, unit):
    mpg = pd.to_numeric(df["combined_mpg"], errors="coerce")
    has = mpg.notna().any()
    return mpg, [(len(df), "Vehicles listed"),
                 (f"{mpg.max():.0f}" if has else "—", f"Best combined {unit}"),
                 (f"{mpg.mean():.1f}" if has else "—", f"Average {unit}")]


def engine_label(r):
    """Engine text; None (shown as a dash) when the engine row is missing, e.g. electric vehicles."""
    parts = []
    if pd.notna(r["displacement_liters"]):
        parts.append(f"{float(r['displacement_liters']):.1f} L")
    if pd.notna(r["cylinders"]):
        parts.append(f"{int(r['cylinders'])} cyl")
    return " · ".join(parts) or None


# ---------------------------------------------------------------------------
# RESULT RENDERERS (presentation only: every value comes from the query results)
# ---------------------------------------------------------------------------
def bars_html(items):
    """Animated horizontal bar chart with hover tooltips. items: dicts with label, sub, value, pct, color, tip."""
    rows = ""
    for i, it in enumerate(items):
        tip = "".join(f"<b>{esc(k)}</b>{esc(v)}<br>" for k, v in it["tip"])
        rows += (f'<div class="br"><div class="bl">{esc(it["label"])}<small>{esc(it["sub"])}</small></div>'
                 f'<div class="bt"><i class="fill" style="width:{it["pct"]:.1f}%;background:{it["color"]};'
                 f'transition-delay:{min(i * .04, .8):.2f}s"></i></div><div class="bv">{esc(it["value"])}</div>'
                 f'<span class="tip">{tip}</span></div>')
    return f'<div class="chart rv">{rows}</div>'


def render_search(df, label):
    mpg = pd.to_numeric(df["combined_mpg"], errors="coerce")
    disp = pd.to_numeric(df["displacement_liters"], errors="coerce")
    cyl = pd.to_numeric(df["cylinders"], errors="coerce")
    has = mpg.notna().any()
    top = mpg.max() if has else 1
    dmax = disp.max() if disp.notna().any() else 1
    heading(label)
    stats([(len(df), "Vehicles listed"), (f"{mpg.max():.0f}" if has else "—", "Best combined MPG / MPGe"),
           (f"{mpg.mean():.1f}" if has else "—", "Average MPG / MPGe")])
    rows = ""
    for i in range(len(df)):
        r, m, dv, cy = df.iloc[i], mpg.iloc[i], disp.iloc[i], cyl.iloc[i]
        eng = (f'<span class="v">{dv:.1f}</span><span class="u">L</span><div class="meter"><i style="width:{dv / dmax * 100:.0f}%"></i></div>'
               if pd.notna(dv) else '<span class="na">—</span>')
        cy_html = ('<div class="pips">' + '<i class="pip"></i>' * int(cy) + f'</div><div class="cn">{int(cy)} cylinders</div>'
                   if pd.notna(cy) else '<span class="na">—</span>')
        mp = (f'<span class="v big">{m:g}</span><div class="meter"><i style="width:{m / top * 100:.0f}%"></i></div>'
              if pd.notna(m) else '<span class="na">—</span>')
        rows += (f'<div class="vr rv" style="--d:{min(i * .05, .5):.2f}s"><div class="ix">{i + 1:02d}</div>'
                 f'<div><div class="nm">{esc(r["model_name"])}</div><div class="sub">{esc(r["manufacturer_name"])} · {cell(r["model_year"])} · {cell(r["drive_type"])}</div></div>'
                 f'<div><div class="lb">Engine displacement</div>{eng}</div><div><div class="lb">Cylinders</div>{cy_html}</div>'
                 f'<div><div class="lb">Combined MPG / MPGe</div>{mp}</div></div>')
    st.markdown(rows, unsafe_allow_html=True)
    note("Engine data is unavailable for some vehicles and does not apply to electric vehicles. Meters are scaled to the largest value shown.")
    table = pd.DataFrame({"Model": df["model_name"], "Manufacturer": df["manufacturer_name"], "Year": df["model_year"],
                          "Drivetrain": df["drive_type"], "Cylinders": cyl.astype("Int64"),
                          "Engine size (L)": disp, "Combined MPG / MPGe": mpg})
    with st.expander("View as data table"):
        st.dataframe(table, hide_index=True, use_container_width=True)


def gauge(pct, m):
    return ('<div class="gwrap"><svg class="gg" viewBox="0 0 200 110" aria-hidden="true">'
            '<path class="tr" pathLength="1" d="M15 100A85 85 0 0 1 185 100"/>'
            f'<path class="v" pathLength="1" d="M15 100A85 85 0 0 1 185 100" stroke-dashoffset="{1 - pct:.3f}"/></svg>'
            f'<div class="gnum"><div class="n">{m:g}</div><div class="l">Combined MPG</div></div></div>')


def render_filters(df, label):
    mpg = pd.to_numeric(df["combined_mpg"], errors="coerce")
    has = mpg.notna().any()
    top = mpg.max() if has else 1
    heading(label)
    stats([(len(df), "Vehicles listed"), (f"{mpg.max():.0f}" if has else "—", "Best combined MPG"),
           (f"{mpg.mean():.1f}" if has else "—", "Average MPG")])

    def card(i, cls):
        r, m = df.iloc[i], mpg.iloc[i]
        k = "Most efficient" if i == 0 else f"No. {i + 1:02d}"
        g = gauge(m / top, m) if pd.notna(m) else ""
        return (f'<div class="fh {cls} rv" style="--d:{i * .15:.2f}s"><div class="k">{k}</div><div class="nm">{esc(r["model_name"])}</div>'
                f'<div class="sub">{cell(r["model_year"])} · {cell(r["fuel_type"])} · {cell(r["drive_type"])}</div>{g}</div>')

    side = "".join(card(i, "fs") for i in range(1, min(3, len(df))))
    st.markdown(f'<div class="feat">{card(0, "")}<div class="fcol">{side}</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="cap">All results by combined MPG. Gauges and bars are scaled to the most efficient vehicle shown.</div>',
                unsafe_allow_html=True)
    items = []
    for i in range(len(df)):
        r, m = df.iloc[i], mpg.iloc[i]
        items.append({"label": r["model_name"], "sub": f'{r["model_year"]} · {r["drive_type"]}',
                      "value": f"{m:g}" if pd.notna(m) else "—", "pct": (m / top * 100) if pd.notna(m) else 0,
                      "color": "#0A0A0B" if i == 0 else "#B8BBC0",
                      "tip": [("Model", r["model_name"]), ("Year", r["model_year"]), ("Fuel type", r["fuel_type"]),
                              ("Drivetrain", r["drive_type"]), ("Combined MPG", f"{m:g}" if pd.notna(m) else "—")]})
    st.markdown(bars_html(items), unsafe_allow_html=True)
    table = pd.DataFrame({"Model": df["model_name"], "Year": df["model_year"], "Fuel type": df["fuel_type"],
                          "Drivetrain": df["drive_type"], "Combined MPG": mpg})
    with st.expander("View as data table"):
        st.dataframe(table, hide_index=True, use_container_width=True)


COMPARE_COLORS = ["#B87A4B", "#0A0A0B", "#5B7FA8", "#7C8B6A"]  # one colour per selected manufacturer


def render_compare(df):
    top = df.iloc[0]
    heading("Average combined fuel economy")
    stats([(len(df), "Manufacturers ranked"), (top["manufacturer_name"], "Most efficient"),
           (f"{top['avg_combined_mpg']:.1f}", "Top average MPG / MPGe")])
    chosen = st.multiselect("Compare manufacturers side by side", list(df["manufacturer_name"]), max_selections=4,
                            placeholder="Choose two to four manufacturers", key="cmp_pick")
    cmap = {n: COMPARE_COLORS[i] for i, n in enumerate(chosen)}
    if len(chosen) < 2:
        empty("Choose manufacturers", "Select two to four to compare them side by side. The full ranking follows.")
    else:
        sel = df[df["manufacturer_name"].isin(chosen)].set_index("manufacturer_name").loc[chosen]
        best, leader = sel["avg_combined_mpg"].max(), sel["avg_combined_mpg"].idxmax()
        panels = ""
        for i, (n, r) in enumerate(sel.iterrows()):
            v = r["avg_combined_mpg"]
            diff = "Highest of this selection" if best - v < 1e-9 else f"{best - v:.1f} MPG below {esc(leader)}"
            panels += (f'<div class="cp rv" style="border-top-color:{cmap[n]};--d:{i * .12:.2f}s">'
                       f'<div class="k">Rank {int(r["rank"]):02d} of {len(df)}</div><div class="nm">{esc(n)}</div>'
                       f'<div class="n">{v:.1f}</div><div class="l">Average MPG / MPGe</div>'
                       f'<div class="meter"><i style="width:{v / best * 100:.0f}%;background:{cmap[n]}"></i></div>'
                       f'<div class="dl">{diff}</div><div class="l">{int(r["total_vehicles"]):,} vehicle records</div></div>')
        st.markdown(f'<div class="cmp" style="grid-template-columns:repeat({len(chosen)},1fr)">{panels}</div>', unsafe_allow_html=True)
    st.markdown('<div class="cap">Ranked by average combined fuel economy. Selected manufacturers are highlighted.</div>', unsafe_allow_html=True)
    maxv = df["avg_combined_mpg"].max()
    items = []
    for _, r in df.iterrows():
        n, v = r["manufacturer_name"], r["avg_combined_mpg"]
        color = cmap.get(n, "#D6D8DB") if chosen else ("#0A0A0B" if r["rank"] == 1 else "#B8BBC0")
        items.append({"label": n, "sub": f'{int(r["total_vehicles"]):,} records', "value": f"{v:.1f}", "pct": v / maxv * 100,
                      "color": color, "tip": [("Rank", f'{int(r["rank"]):02d}'), ("Manufacturer", n),
                                              ("Avg MPG / MPGe", f"{v:.2f}"), ("Vehicle records", f'{int(r["total_vehicles"]):,}')]})
    st.markdown(bars_html(items), unsafe_allow_html=True)
    table = pd.DataFrame({"Rank": df["rank"], "Manufacturer": df["manufacturer_name"],
                          "Vehicle records": df["total_vehicles"], "Average MPG / MPGe": df["avg_combined_mpg"]})
    with st.expander("View as data table"):
        st.dataframe(table, hide_index=True, use_container_width=True)
    note("EPA combined ratings include MPGe for electric vehicles. Averages are calculated across vehicle records, not sales.")


# ---------------------------------------------------------------------------
# PAGE 1: VEHICLE SEARCH
# ---------------------------------------------------------------------------
def page_search():
    with st.container(key="tools"):
        with st.form("search_form"):
            c1, c2, c3 = st.columns([2.4, 1, 1.1], gap="large", vertical_alignment="bottom")
            manufacturer = c1.text_input("Manufacturer", value="", placeholder="Enter a manufacturer")
            year = c2.number_input("Model year", min_value=1984, max_value=2027, value=None, placeholder="Enter a year")
            submitted = c3.form_submit_button("Search  →")

    with st.container(key="results"):
        problem = None
        if submitted and (not manufacturer.strip() or year is None):
            problem = "Please enter both a manufacturer and a model year."
        elif submitted:
            query = """
                SELECT
                    m.manufacturer_name,
                    mo.model_name,
                    v.model_year,
                    v.drive_type,
                    e.cylinders,
                    e.displacement_liters,
                    v.combined_mpg
                FROM Vehicle v
                JOIN Model mo ON v.model_id = mo.model_id
                JOIN Manufacturer m
                    ON mo.manufacturer_id = m.manufacturer_id
                LEFT JOIN Engine e
                    ON v.vehicle_id = e.vehicle_id
                WHERE m.manufacturer_name = %s
                  AND v.model_year = %s
                ORDER BY v.combined_mpg DESC
                LIMIT 20
            """
            ph = loader("Retrieving records")
            df = safe_query(query, (manufacturer.strip(), int(year)))
            ph.empty()
            if df is not None:
                st.session_state["search"] = {"df": df, "label": f"{manufacturer.strip()} · {int(year)}"}

        res = st.session_state["search"]
        if problem:
            empty("Incomplete search", problem, warn=True)
        elif res is None:
            empty("Nothing to show yet", "Enter a manufacturer and model year to begin.")
        elif res["df"].empty:
            empty("No matching vehicles", f"The database has no records for {res['label']}. Check the spelling or try another year.", warn=True)
        else:
            df = res["df"]
            render_search(df, res["label"])


# ---------------------------------------------------------------------------
# PAGE 2: FUEL ECONOMY FILTERS
# ---------------------------------------------------------------------------
def page_filters():
    with st.container(key="tools"):
        with st.form("filter_form"):
            c1, c2 = st.columns([1, 1.6], gap="large")
            fuel = c1.radio("Fuel type", ["Regular", "Premium", "Diesel"], horizontal=True, index=None)
            drive = c2.radio("Drivetrain", ["Front-Wheel Drive", "Rear-Wheel Drive",
                                            "All-Wheel Drive", "4-Wheel Drive"], horizontal=True, index=None)
            st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)
            c3, c4 = st.columns([2.4, 1], gap="large", vertical_alignment="center")
            start_year, end_year = c3.slider("Model year range", 1984, 2027, (1984, 2027))
            applied = c4.form_submit_button("Show results  →")

    with st.container(key="results"):
        problem = None
        if applied and (fuel is None or drive is None):
            problem = "Please choose a fuel type and a drivetrain."
        elif applied:
            query = """
                SELECT
                    mo.model_name,
                    v.model_year,
                    v.fuel_type,
                    v.drive_type,
                    v.combined_mpg
                FROM Vehicle v
                JOIN Model mo ON v.model_id = mo.model_id
                WHERE v.fuel_type = %s
                  AND v.drive_type = %s
                  AND v.model_year BETWEEN %s AND %s
                ORDER BY v.combined_mpg DESC
                LIMIT 20
            """
            ph = loader("Filtering the dataset")
            df = safe_query(query, (fuel, drive, start_year, end_year))
            ph.empty()
            if df is not None:
                st.session_state["filters"] = {"df": df, "label": f"{fuel} · {drive} · {start_year}–{end_year}"}

        res = st.session_state["filters"]
        if problem:
            empty("Incomplete selection", problem, warn=True)
        elif res is None:
            empty("Nothing to show yet", "Choose a fuel type, a drivetrain and a year range to begin.")
        elif res["df"].empty:
            empty("No matching vehicles", "Try a wider year range or a different drivetrain.", warn=True)
        else:
            df = res["df"]
            render_filters(df, res["label"])


# ---------------------------------------------------------------------------
# PAGE 3: MANUFACTURER COMPARISON
# ---------------------------------------------------------------------------
def build_chart(df):
    """Ranked horizontal bars: leader in black, the rest silver, tooltip with rank and record count."""
    base = alt.Chart(df).encode(
        y=alt.Y("manufacturer_name:N", sort="-x", title=None),
        x=alt.X("avg_combined_mpg:Q", title=None))
    bars = base.mark_bar(size=9).encode(
        color=alt.condition(alt.datum.rank == 1, alt.value(BLACK), alt.value(SILVER)),
        tooltip=[alt.Tooltip("rank:O", title="Rank"),
                 alt.Tooltip("manufacturer_name:N", title="Manufacturer"),
                 alt.Tooltip("avg_combined_mpg:Q", title="Avg MPG / MPGe", format=".2f"),
                 alt.Tooltip("total_vehicles:Q", title="Vehicle records", format=",")])
    labels = base.mark_text(align="left", dx=8, color=BLACK, fontSize=12).encode(
        text=alt.Text("avg_combined_mpg:Q", format=".1f"))
    return ((bars + labels).properties(height=max(340, 32 * len(df)))
            .configure(background="transparent", font="Inter")
            .configure_view(stroke=None)
            .configure_axisY(domain=False, ticks=False, labelColor=BLACK, labelFontSize=13, labelLimit=260, labelPadding=14)
            .configure_axisX(domain=False, ticks=False, gridColor=HAIR, labelColor=MUTED, labelFontSize=11))


def page_compare():
    query = """
        SELECT
            m.manufacturer_name,
            COUNT(*) AS total_vehicles,
            ROUND(AVG(v.combined_mpg), 2)
                AS avg_combined_mpg
        FROM Vehicle v
        JOIN Model mo ON v.model_id = mo.model_id
        JOIN Manufacturer m
            ON mo.manufacturer_id = m.manufacturer_id
        WHERE v.combined_mpg IS NOT NULL
        GROUP BY m.manufacturer_id, m.manufacturer_name
        HAVING COUNT(*) >= 50
        ORDER BY avg_combined_mpg DESC
        LIMIT 20
    """
    with st.container(key="tools"):
        c1, c2 = st.columns([2.4, 1.1], gap="large", vertical_alignment="center")
        c1.markdown('<div class="blurb">Includes manufacturers with at least 50 vehicle records. '
                    'Electric vehicles are counted as MPGe.</div>', unsafe_allow_html=True)
        run = c2.button("Run comparison  →")

    with st.container(key="results"):
        if run:
            ph = loader("Aggregating records")
            df = safe_query(query)
            ph.empty()
            if df is not None:
                st.session_state["compare"] = df

        df = st.session_state["compare"]
        if df is None:
            empty("Nothing to show yet", "Run the comparison to rank manufacturers by fuel economy.")
        elif df.empty:
            empty("No manufacturers found", "No manufacturer meets the minimum record count.", warn=True)
        else:
            df = df.copy()
            df["avg_combined_mpg"] = pd.to_numeric(df["avg_combined_mpg"])  # MySQL Decimal -> float
            df = df.sort_values("avg_combined_mpg", ascending=False).reset_index(drop=True)
            df.insert(0, "rank", df.index + 1)
            render_compare(df)


# ---------------------------------------------------------------------------
# HOME PAGE (no photographs: animated SVG line drawing + scroll-driven story)
# ---------------------------------------------------------------------------
# Dataset figures supplied by the project author; verify against your own database if they change.
DATASET_STATS = [("50,647", "Vehicle configurations"), ("145", "Manufacturers"),
                 ("5,762", "Models"), ("1984–2027", "Model years")]
FEATURES = [("01", "Vehicle Search", "The most efficient vehicles for a manufacturer and model year, with drivetrain and engine details."),
            ("02", "Fuel Economy Filters", "Narrow by fuel type, drivetrain and model-year range."),
            ("03", "Manufacturer Comparison", "Manufacturers ranked by average combined fuel economy across every vehicle record.")]
COPPER = "#B87A4B"


def P(d):
    return f'<path pathLength="1" d="{d}"/>'


def C(cx, cy, r):
    return f'<circle pathLength="1" cx="{cx}" cy="{cy}" r="{r}"/>'


def dim(x1, x2, y):
    """Horizontal dimension line with end ticks and arrowheads (no numeric values: schematic only)."""
    return (f"M{x1} {y}H{x2}M{x1} {y - 6}V{y + 6}M{x2} {y - 6}V{y + 6}"
            f"M{x1} {y}l7 -3M{x1} {y}l7 3M{x2} {y}l-7 -3M{x2} {y}l-7 3")


def car_svg():
    """Technical drawing of a grand-tourer profile: long bonnet, cab-rearward glasshouse, short ducktail deck,
    side strake behind the front wheel, large wheels. An artistic interpretation, schematic and not to scale.
    Phases: construction -> body -> wheels (on load); detail, guides, dimensions and labels fade in with scroll."""
    import math
    AY, RX, FX = 216, 241, 662                       # axle height, rear/front axle x
    body = ("M108 148C180 142 252 104 330 88C380 77 420 74 455 76C500 78 535 100 560 120"
            "C640 128 730 140 775 156C795 164 806 182 804 204L802 228C800 240 796 246 788 248"
            "L713.9 248A61 61 0 1 0 610.1 248L292.9 248A61 61 0 1 0 189.1 248L112 248"
            "C100 248 94 240 95 228L97 196C98 176 102 160 108 148Z")
    g = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'

    def G(cls, stroke, w, op, content, d=None):
        style = f' style="--d:{d}s"' if d is not None else ""
        return (f'<g class="{cls}" {g} stroke="{stroke}" stroke-width="{w}" stroke-opacity="{op}"{style}>{content}</g>')

    grid = "".join(f"M{x} 0V360" for x in range(0, 901, 50)) + "".join(f"M0 {y}H900" for y in range(0, 361, 50))
    major = "".join(f"M{x} 0V360" for x in range(0, 901, 200)) + "".join(f"M0 {y}H900" for y in range(0, 361, 200))
    cons = "".join(P(d) for d in (f"M20 {AY}H880", "M20 76H880", "M60 190L430 70", "M470 58L720 224", "M520 116L880 172",
                                   f"M{RX} 120V330M{FX} 120V330", "M440 90V280", "M440 60V270"))
    cons += "".join(C(cx, AY, r) for cx in (RX, FX) for r in (72, 61))
    echo = P(body)
    wheels = "".join(C(cx, AY, r) for cx in (RX, FX) for r in (54, 49))
    fine = ""
    for cx in (RX, FX):
        fine += "".join(C(cx, AY, r) for r in (46, 41, 36, 11, 3))
        for k in range(10):  # ten spokes
            t = math.radians(k * 36 - 90)
            fine += P(f"M{cx + 12 * math.cos(t):.1f} {AY + 12 * math.sin(t):.1f}L{cx + 41 * math.cos(t):.1f} {AY + 41 * math.sin(t):.1f}")
        for k in range(5):  # lug nuts
            t = math.radians(k * 72 - 90)
            fine += C(f"{cx + 7 * math.cos(t):.1f}", f"{AY + 7 * math.sin(t):.1f}", 1.3)
        fine += P(f"M{cx + 22} {AY - 26}A34 34 0 0 1 {cx + 34} {AY - 4}")  # brake caliper
    for d in ("M300 116C336 92 392 84 442 86C490 88 524 104 548 124Z",             # glasshouse
              "M332 120L338 238H512L532 128", "M430 138H462",                      # door, flush handle
              "M300 242H600", "M110 152C150 150 190 142 224 128",                   # sill, ducktail lip
              "M118 176C300 158 470 156 690 164",                                   # shoulder line
              "M566 150C586 166 600 182 606 198", "M556 156C576 172 590 188 596 204",   # side strake
              "M738 160C760 164 784 176 796 192", "M742 172C760 176 778 186 790 198",  # headlight
              "M792 206C798 214 800 224 798 234", "M720 252H800",                   # grille edge, splitter
              "M100 170L118 164", "M112 250V262M124 250V264M136 250V262",           # tail lamp, diffuser fins
              "M540 128L564 122L570 132Z"):                                         # mirror
        fine += P(d)
    dims = "".join(P(d) for d in (dim(95, RX, 300), dim(RX, FX, 300), dim(FX, 804, 300), dim(95, 804, 322),
                                  "M846 76V270M840 76H852M840 270H852M846 76l-3 7M846 76l3 7M846 270l-3 -7M846 270l3 -7"))
    refs = "".join(C(x, y, 3) + P(f"M{x - 7} {y}H{x + 7}M{x} {y - 7}V{y + 7}") for x, y in ((RX, AY), (FX, AY), (440, 75)))
    lab = f'fill="{COPPER}" stroke="none" font-family="Inter,sans-serif" font-size="9" letter-spacing="2"'
    texts = ('<text x="40" y="69">ROOFLINE</text><text x="830" y="286" text-anchor="end">GROUND PLANE</text>'
             '<text x="168" y="315" text-anchor="middle">REAR OVERHANG</text><text x="451" y="315" text-anchor="middle">WHEELBASE</text>'
             '<text x="733" y="315" text-anchor="middle">FRONT OVERHANG</text><text x="450" y="338" text-anchor="middle">OVERALL LENGTH</text>'
             '<text transform="translate(866 173) rotate(-90)" text-anchor="middle">OVERALL HEIGHT</text>'
             '<text x="440" y="284" text-anchor="middle">SECTION A–A</text><text x="30" y="26">AIRFLOW</text>'
             '<text x="241" y="140" text-anchor="middle">REF A</text><text x="662" y="148" text-anchor="middle">REF B</text>'
             '<text x="447" y="68">REF C</text>'
             '<text x="890" y="354" text-anchor="end" fill-opacity=".7">MARQUE  /  SIDE ELEVATION  /  SCHEMATIC, NOT TO SCALE</text>')
    flow = "".join(f'<path d="{d}"/>' for d in ("M20 52C230 52 330 22 480 44C610 64 730 86 880 94",
                                                  "M20 34C240 34 380 8 520 28C650 48 760 64 880 70"))
    return ('<svg viewBox="0 0 900 360" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Grand tourer side elevation, technical drawing">'
            f'<g class="grid" {g} stroke="#fff" stroke-opacity=".06" stroke-width=".5"><path d="{grid}"/></g>'
            f'<g class="grid" {g} stroke="#fff" stroke-opacity=".1" stroke-width=".6"><path d="{major}"/></g>'
            f'<path class="grid" {g} stroke="#fff" stroke-opacity=".5" stroke-width=".8" d="M10 24V10H24M876 10H890V24M10 336V350H24M890 336V350H876"/>'
            + G("dr cons", "#7D838C", .6, .6, cons, 0)
            + G("dr cons", "#F2F3F5", .6, .35, f'<g transform="translate(-3 -2)">{echo}</g><g transform="translate(2.5 1.5)">{echo}</g>', .5)
            + G("dr", "#F2F3F5", 1.5, 1, P(body), 1.0)
            + G("dr", "#F2F3F5", 1.2, 1, wheels, 2.0)
            + G("dr bp1", "#C9CCD1", .7, .9, fine, 3.0)
            + '<path d="M20 270H880" stroke="#5E6269" stroke-width=".8"/>'
            + G("bp2 flow", COPPER, .6, .7, flow)
            + G("bp2", COPPER, .7, .8, f'<path d="M{RX} 120V320M{FX} 120V320M40 76H880M440 96V262"/>' + refs)
            + G("bpd", COPPER, .9, 1, dims)
            + f'<g class="bp3" {lab}>{texts}</g></svg>')


# Motion script. Streamlit strips <script> from markdown, so a zero-height component injects this into the
# parent page. It is purely additive: if it cannot run, every section simply stays visible.
MQ_JS = r"""
(function(){
var d=document,R=d.documentElement,W=window;
var reduce=W.matchMedia&&W.matchMedia('(prefers-reduced-motion: reduce)').matches;
R.classList.add('mq-js'); if(reduce)R.classList.add('mq-reduce');
setTimeout(function(){R.classList.add('mq-intro');},3300);
function cl(x){return Math.max(0,Math.min(1,x));}
function sc(){return d.querySelector('[data-testid="stMain"]')||d.scrollingElement||R;}
/* Numbers are never animated or rewritten: every figure on the page is the real value from Python. */
function reveal(){var h=W.innerHeight;
 d.querySelectorAll('.rv:not(.in),.msk:not(.in),.dv:not(.in)').forEach(function(el){if(el.getBoundingClientRect().top<h*.92)el.classList.add('in');});}
function scan(){
 d.querySelectorAll('.st-key-features [data-testid="stHorizontalBlock"],.credit').forEach(function(el){el.classList.add('rv');});
 reveal();}
var raf=0;
function update(){raf=0;var s=sc(),st=s?s.scrollTop:0,h=W.innerHeight,mx=s?s.scrollHeight-s.clientHeight:0;
 R.style.setProperty('--py',st.toFixed(0));
 R.style.setProperty('--sp',(reduce?1:cl(st/(.65*h))).toFixed(3));
 R.style.setProperty('--ex',cl((st-.75*h)/(.45*h)).toFixed(3));
 R.style.setProperty('--pg',(mx>0?cl(st/mx):0).toFixed(3));
 R.classList.toggle('mq-scrolled',st>40);reveal();}
d.addEventListener('scroll',function(){if(!raf)raf=requestAnimationFrame(update);},{passive:true,capture:true});
W.addEventListener('resize',update);
var tm;new MutationObserver(function(){clearTimeout(tm);tm=setTimeout(function(){scan();update();},60);}).observe(d.body,{childList:true,subtree:true,attributes:true,attributeFilter:['class']});
scan();update();
})();
"""


def motion_component(page):
    """Zero-height iframe: injects MQ_JS once into the parent page and resets scroll when the page changes."""
    html_doc = ("<script>(function(){try{var p=window.parent,d=p.document,PAGE=" + json.dumps(page) + ";"
                "var m=d.querySelector('[data-testid=\"stMain\"]');"
                "if(p.__mqPage!==undefined&&p.__mqPage!==PAGE&&m){m.scrollTo({top:0,behavior:'instant'});}"
                "p.__mqPage=PAGE;"
                "if(!d.getElementById('mq-motion4')){var s=d.createElement('script');s.id='mq-motion4';"
                "s.textContent=" + json.dumps(MQ_JS) + ";d.head.appendChild(s);}"
                "}catch(e){}})();</script>")
    components.html(html_doc, height=0)


PIPE = [("01", "Criteria", "Manufacturer, model year, fuel type or drivetrain, as chosen by the user."),
        ("02", "Parameterized SQL", "Values are bound to placeholders, never written into the query text."),
        ("03", "MySQL", "The Vehicle, Model, Manufacturer and Engine tables are joined and filtered."),
        ("04", "Specification sheet", "Results are labeled MPG or MPGe. Missing engine data stays blank.")]


def idx(n, label):
    return f'<div class="idx rv"><span>{n}</span><i class="dv"></i><span>{label}</span></div>'


def masked(tag, lines, cls=""):
    inner = "".join(f'<span class="mk"><span style="--d:{i * .12:.2f}s">{t}</span></span>' for i, t in enumerate(lines))
    return f'<{tag} class="msk {cls}">{inner}</{tag}>'


def page_home():
    st.markdown(f'<div class="stage" aria-hidden="true">{car_svg()}</div>', unsafe_allow_html=True)

    with st.container(key="homehero"):
        st.markdown('<div class="hh"><div class="lab">Independent research</div>'
                    '<h1><span class="ln"><span style="--d:.15s">Automotive</span></span>'
                    '<span class="ln"><span style="--d:.3s">intelligence.</span></span>'
                    '<span class="ln"><span style="--d:.45s">Driven by data.</span></span></h1>'
                    '<p>MARQUE is a reference for official EPA fuel economy data. Look up a vehicle, filter by fuel and drivetrain, or compare manufacturers on a single measure.</p></div>', unsafe_allow_html=True)
        st.button("Explore the data  →", key="cta", on_click=go, args=("Vehicle Search",))
        st.markdown('<div class="cue"><i></i>Scroll</div>'
                    '<div class="story rv"><div class="k">The record</div>'
                    '<h2>Four decades of EPA test results, held in a single relational database.</h2></div>',
                    unsafe_allow_html=True)

    with st.container(key="home"):
        st.markdown(idx("01", "Dataset"), unsafe_allow_html=True)
        body = "".join(f'<div class="stat rv" style="--d:{i * .12:.2f}s"><div class="n">{n}</div><div class="l">{l}</div></div>'
                       for i, (n, l) in enumerate(DATASET_STATS))
        st.markdown(f'<div class="stats four">{body}</div>', unsafe_allow_html=True)

        st.markdown(idx("02", "Purpose"), unsafe_allow_html=True)
        st.markdown(
            '<div class="ed"><div>'
            + masked("h2", ["For those who want", "the figures, not", "the marketing."]) + '</div><div>'
            '<div class="it rv" style="--d:.1s"><h3>What MARQUE does</h3><p>Turns the official EPA fuel economy dataset into a record you can search and compare by vehicle, drivetrain or manufacturer.</p></div>'
            '<div class="it rv" style="--d:.22s"><h3>Who it is for</h3><p>Students, analysts, journalists and prospective buyers: anyone who would rather cite a source than a claim.</p></div>'
            '<div class="it rv" style="--d:.34s"><h3>How you benefit</h3><p>Every figure comes straight from the database and is labeled in MPG or MPGe. Where a specification is missing, it is left blank rather than estimated.</p></div></div></div>', unsafe_allow_html=True)

        st.markdown(idx("03", "Method"), unsafe_allow_html=True)
        st.markdown(masked("div", ["From question to specification."], "sec"), unsafe_allow_html=True)
        steps = "".join(f'<div class="st"><span>{n}</span><h3>{t}</h3><p>{d}</p></div>' for n, t, d in PIPE)
        st.markdown(f'<div class="pipe rv"><div class="pl"></div>{steps}</div>', unsafe_allow_html=True)

        st.markdown(idx("04", "Explore"), unsafe_allow_html=True)
        st.markdown(masked("div", ["Three ways in."], "sec"), unsafe_allow_html=True)
        with st.container(key="features"):
            for i, (num, target, desc) in enumerate(FEATURES):
                # Each row is indented further than the last (asymmetric staircase); the title itself is the link.
                cols = st.columns([0.01 + 1.2 * i, .5, 4.2, 3], vertical_alignment="center")
                cols[1].markdown(f'<div class="fn">{num}</div>', unsafe_allow_html=True)
                cols[2].button(target, key=f"feat_{i}", on_click=go, args=(target,))
                cols[3].markdown(f'<div class="fd">{desc}</div>', unsafe_allow_html=True)
            st.markdown('<div class="hr"></div>', unsafe_allow_html=True)
        st.markdown('<div class="credit">Source: fuel economy data published by the U.S. Environmental Protection Agency (EPA) and the U.S. Department of Energy (DOE) at <a href="https://www.fueleconomy.gov/feg/download.shtml" target="_blank">fueleconomy.gov</a>. MARQUE is an independent academic project, unaffiliated with and not endorsed by the EPA, the DOE or any manufacturer.</div>',
                    unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# APP SHELL: nav (over hero) -> hero -> tools band -> results -> footer
# ---------------------------------------------------------------------------
for key in ("search", "filters", "compare"):  # results persist across reruns and page changes
    st.session_state.setdefault(key, None)

st.session_state.setdefault("page", "Home")
NAV = ["Home", "Vehicle Search", "Fuel Economy Filters", "Manufacturer Comparison"]


def go(target):
    """Navigation callback: changes page without reloading, so results stay in session_state."""
    st.session_state["page"] = target


page = st.session_state["page"]
with st.container(key="nav"):
    st.markdown('<div class="wm">MARQUE</div>', unsafe_allow_html=True)
    cols = st.columns([1.1, 1.7, 2.4, 2.4, 2.6], vertical_alignment="center")
    for col, name in zip([cols[0], cols[1], cols[3], cols[4]], NAV):
        col.button(name, key=f"nav_{name}", type="primary" if page == name else "secondary",
                   on_click=go, args=(name,))

if page == "Home":
    page_home()
else:
    hero(page)
    {"Vehicle Search": page_search,
     "Fuel Economy Filters": page_filters,
     "Manufacturer Comparison": page_compare}[page]()

motion_component(page)
st.markdown('<div class="foot"><b>MARQUE</b><span>Data: U.S. EPA and Department of Energy · fueleconomy.gov</span></div>',
            unsafe_allow_html=True)
