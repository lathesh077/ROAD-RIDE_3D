import json

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Turbo Track 3D",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
#MainMenu, footer { visibility: hidden; }
.stApp { background: radial-gradient(circle at 50% 0%, #17233a 0%, #0a101c 60%); color: #f1ede4; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1.2rem; max-width: 1280px; }
h1 { color: #ffb020; text-align: center; font-weight: 800; letter-spacing: 2px; margin-bottom: 0; }
.subtitle { text-align: center; color: #9fb0c6; margin: 4px 0 14px 0; }
.tip { text-align: center; color: #9fb0c6; font-size: 0.9rem; margin-top: 8px; }
</style>
""",
    unsafe_allow_html=True,
)

st.markdown("# 🏎️ Turbo Track 3D")
st.markdown(
    '<p class="subtitle">3D car racing simulator · College project</p>',
    unsafe_allow_html=True,
)

DIFFICULTY = {
    "Easy": {"traffic": 7, "speed": 0.85, "damage": 0.7},
    "Normal": {"traffic": 10, "speed": 1.0, "damage": 1.0},
    "Hard": {"traffic": 14, "speed": 1.15, "damage": 1.3},
}

choice = st.radio(
    "Difficulty (changing this restarts the game)",
    list(DIFFICULTY.keys()),
    index=1,
    horizontal=True,
)

GAME_HTML = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@500;600;700&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<style>
:root {
    --amber: #ffb020;
    --teal: #2fd3c0;
    --chalk: #f1ede4;
    --glass: rgba(10, 16, 28, 0.74);
    --line: rgba(255, 176, 32, 0.45);
    --mute: #9fb0c6;
}
* { box-sizing: border-box; }
html, body {
    margin: 0; height: 100%; overflow: hidden;
    background: #0a101c; color: var(--chalk);
    font-family: "Chakra Petch", "Segoe UI", Arial, sans-serif;
}
#game {
    position: relative; width: 100%; height: 680px; overflow: hidden;
    border-radius: 16px; border: 2px solid #26354d;
    box-shadow: 0 0 34px rgba(255, 176, 32, 0.14);
    background: #0a101c; outline: none; user-select: none;
}
#game canvas.main { display: block; }
.hidden { display: none !important; }

.panel {
    background: var(--glass); border: 1px solid var(--line);
    border-radius: 10px; padding: 7px 12px; backdrop-filter: blur(6px);
}
.panel small { display: block; font-size: 11px; color: var(--mute); letter-spacing: 1px; }
.panel b { font-size: 20px; font-weight: 700; }
.bar { width: 150px; height: 9px; background: #17233a; border-radius: 6px; overflow: hidden; margin-top: 5px; }
.bar i { display: block; height: 100%; width: 100%; }
#healthFill { background: linear-gradient(90deg, #ff4d3d, #ffb020); }
#nitroFill { background: linear-gradient(90deg, #1aa6ff, #2fd3c0); }

#hud {
    position: absolute; top: 12px; left: 12px; right: 12px; z-index: 3;
    display: flex; justify-content: space-between; align-items: flex-start;
    gap: 8px; pointer-events: none;
}
.col { display: flex; flex-direction: column; gap: 8px; }
.col.right { align-items: flex-end; }
#lapPanel { text-align: center; display: flex; gap: 18px; }
#minimap { width: 130px; height: 130px; background: var(--glass); border: 1px solid var(--line); border-radius: 10px; }

#dash { position: absolute; left: 0; right: 0; bottom: 8px; display: flex; justify-content: center; pointer-events: none; z-index: 3; }
.gauge { position: relative; width: 230px; height: 128px; }
.gauge svg { width: 100%; height: 100%; }
#speedNum { position: absolute; left: 0; right: 0; bottom: 20px; text-align: center; font-size: 38px; font-weight: 700; line-height: 1; }
#speedUnit { position: absolute; left: 0; right: 0; bottom: 4px; text-align: center; font-size: 12px; color: var(--mute); letter-spacing: 2px; }

#toast {
    position: absolute; top: 22%; left: 0; right: 0; text-align: center; z-index: 4;
    font-size: clamp(22px, 4vw, 38px); font-weight: 700; color: var(--amber);
    text-shadow: 0 2px 14px rgba(0,0,0,.7); pointer-events: none; opacity: 0;
}
#toast.show { animation: toast 1.4s ease-out forwards; }
@keyframes toast {
    0% { opacity: 0; transform: translateY(14px) scale(.9); }
    12% { opacity: 1; transform: translateY(0) scale(1); }
    75% { opacity: 1; }
    100% { opacity: 0; transform: translateY(-10px); }
}
#countdown {
    position: absolute; top: 28%; left: 0; right: 0; text-align: center; z-index: 4;
    font-size: clamp(70px, 14vw, 130px); font-weight: 700; color: var(--chalk);
    text-shadow: 0 4px 24px rgba(0,0,0,.8); pointer-events: none;
}
#countdown.pop { animation: pop .8s ease-out; }
@keyframes pop { from { transform: scale(1.6); opacity: .2; } to { transform: scale(1); opacity: 1; } }

#controls {
    position: absolute; bottom: 12px; left: 12px; right: 12px; z-index: 4;
    display: none; justify-content: space-between; align-items: flex-end; pointer-events: none;
}
@media (pointer: coarse) { #controls { display: flex; } #dash { bottom: 82px; } }
.cgroup { display: flex; gap: 8px; pointer-events: auto; }
.cgroup button { min-width: 58px; min-height: 54px; margin: 0; opacity: .9; touch-action: none; }

button {
    font-family: inherit; font-weight: 700; font-size: 15px; cursor: pointer;
    border: 1px solid var(--line); border-radius: 10px; padding: 12px 22px;
    background: #1b2840; color: var(--chalk);
}
button:active { transform: scale(.95); }
button.primary { background: var(--amber); color: #1a1202; border-color: var(--amber); font-size: 17px; padding: 13px 30px; }
#nitroBtn { background: #1a6fb8; }

.screen { position: absolute; inset: 0; z-index: 6; display: flex; flex-direction: column; padding: 18px; }
#menu {
    justify-content: space-between;
    background: linear-gradient(180deg, rgba(6,10,20,.6), rgba(6,10,20,0) 32%, rgba(6,10,20,0) 52%, rgba(6,10,20,.88));
}
.logo { text-align: center; font-size: clamp(28px, 5.4vw, 52px); font-weight: 700; letter-spacing: 3px; text-shadow: 0 0 26px rgba(255,176,32,.45); }
.logo span { color: var(--amber); }
.sub { text-align: center; color: var(--mute); font-size: 14px; margin-top: 2px; }
.menu-bottom { display: flex; align-items: center; justify-content: center; gap: 14px; }
.car-info {
    width: min(580px, 74%); text-align: center; padding: 14px 22px 12px;
    background: var(--glass); border: 1px solid var(--line); border-radius: 16px; backdrop-filter: blur(8px);
}
#carName { font-size: clamp(22px, 3.6vw, 32px); font-weight: 700; color: var(--amber); }
#carTag { color: #b9c6d8; font-size: 13px; margin: 0 0 10px; }
.stats { display: grid; grid-template-columns: 1fr 1fr; gap: 6px 22px; margin-bottom: 8px; text-align: left; }
.stat { font-size: 12px; color: var(--mute); }
.seg { display: flex; gap: 3px; margin-top: 3px; }
.seg i { flex: 1; height: 7px; border-radius: 3px; background: #1b2840; }
.seg i.on { background: linear-gradient(90deg, #ffb020, #ff7a2f); }
.dots { display: flex; justify-content: center; gap: 12px; margin: 8px 0 10px; }
.dot { width: 18px; height: 18px; border-radius: 50%; border: 2px solid #3a4a63; cursor: pointer; transition: transform .15s; }
.dot.sel { transform: scale(1.4); border-color: #fff; }
.arrow { width: 54px; height: 54px; border-radius: 50%; font-size: 20px; padding: 0; flex: none; }
.hint { font-size: 12px; color: #b9c6d8; margin-top: 8px; }
kbd { background: #14203a; border: 1px solid #3a4a63; border-radius: 5px; padding: 1px 6px; font-family: inherit; color: #fff; }
.blink { animation: blink 1.3s infinite; }
@keyframes blink { 50% { opacity: .45; } }

#result { justify-content: center; align-items: center; text-align: center; background: rgba(6,10,20,.82); }
#result h2 { font-size: clamp(30px, 6vw, 52px); margin: 0 0 8px; color: var(--amber); }
#resultBody { color: #d6deea; line-height: 1.8; margin-bottom: 16px; font-size: 16px; }
#resultBody b { color: #fff; }

@media (max-width: 560px) {
    #game { height: 640px; }
    .panel { padding: 5px 8px; } .panel b { font-size: 15px; }
    #minimap { width: 96px; height: 96px; }
    .bar { width: 100px; }
    .car-info { width: 100%; padding: 10px; }
    .arrow { width: 42px; height: 42px; }
    .menu-bottom { gap: 6px; }
}
</style>
</head>
<body>

<div id="game" tabindex="0">

    <div id="hud" class="hidden">
        <div class="col">
            <div class="panel"><small>Score</small><b id="score">0</b></div>
            <div class="panel"><small>Distance</small><b id="distance">0 m</b></div>
            <div class="panel"><small>Nitro</small><div class="bar"><i id="nitroFill"></i></div></div>
        </div>
        <div class="panel" id="lapPanel">
            <div><small>Lap</small><b id="lap">0</b></div>
            <div><small>Time</small><b id="lapTime">0:00.0</b></div>
            <div><small>Best</small><b id="bestLap">--</b></div>
        </div>
        <div class="col right">
            <canvas id="minimap" width="260" height="260"></canvas>
            <div class="panel"><small>Car health</small><div class="bar"><i id="healthFill"></i></div></div>
        </div>
    </div>

    <div id="dash" class="hidden">
        <div class="gauge">
            <svg viewBox="0 0 210 120">
                <path d="M 20 108 A 85 85 0 0 1 190 108" fill="none" stroke="#1b2840" stroke-width="12" stroke-linecap="round" pathLength="100"/>
                <path id="gaugeFill" d="M 20 108 A 85 85 0 0 1 190 108" fill="none" stroke="#ffb020" stroke-width="12" stroke-linecap="round" pathLength="100" stroke-dasharray="0 100"/>
            </svg>
            <div id="speedNum">0</div>
            <div id="speedUnit">km/h</div>
        </div>
    </div>

    <div id="toast"></div>
    <div id="countdown" class="hidden"></div>

    <div id="controls" class="hidden">
        <div class="cgroup">
            <button data-key="left">◀</button>
            <button data-key="right">▶</button>
        </div>
        <div class="cgroup">
            <button data-key="brake">Brake</button>
            <button data-key="accelerate">Go</button>
            <button id="nitroBtn" data-key="nitro">Nitro</button>
        </div>
    </div>

    <!-- HOME / GARAGE -->
    <div id="menu" class="screen">
        <div>
            <div class="logo">TURBO<span>TRACK</span> 3D</div>
            <div class="sub">Pick a car from the garage, then hit the track</div>
        </div>
        <div class="menu-bottom">
            <button class="arrow" id="prevCar" aria-label="Previous car">◀</button>
            <div class="car-info">
                <div id="carName"></div>
                <div id="carTag"></div>
                <div class="stats" id="carStats"></div>
                <div class="dots" id="carDots"></div>
                <button class="primary" id="startButton">Start race</button>
                <div class="hint blink">Press <kbd>Enter</kbd> to start · <kbd>←</kbd> <kbd>→</kbd> change car</div>
            </div>
            <button class="arrow" id="nextCar" aria-label="Next car">▶</button>
        </div>
    </div>

    <!-- PAUSE / GAME OVER -->
    <div id="result" class="screen hidden">
        <h2 id="resultTitle"></h2>
        <div id="resultBody"></div>
        <div>
            <button class="primary" id="resultPrimary"></button>
            <button id="resultMenu">Garage (M)</button>
        </div>
        <div class="hint">Press <kbd>Enter</kbd> to continue · <kbd>M</kbd> for the garage</div>
    </div>
</div>

<script>
(() => {
"use strict";

const CONFIG = __CONFIG__;
const $ = id => document.getElementById(id);
const container = $("game");

/* ------------------------------------------------------------------
   CAR DEFINITIONS
------------------------------------------------------------------ */
const CARS = [
    { name: "Viper RS",     tag: "Balanced sport coupe",         color: 0xd91f32, accent: 0xf5f5f5, body: "sport",  maxSpeed: 80, accel: 30, steer: 9,  nitroPower: 38, stats: [4,4,4,3] },
    { name: "Blue Phantom", tag: "Sharp handling, easy to drive", color: 0x1f6fe5, accent: 0x9fe8ff, body: "sedan",  maxSpeed: 74, accel: 28, steer: 12, nitroPower: 34, stats: [3,4,5,3] },
    { name: "Gold Rush",    tag: "Muscle car with raw power",     color: 0xf2b705, accent: 0x15171c, body: "muscle", maxSpeed: 82, accel: 34, steer: 8,  nitroPower: 36, stats: [4,5,3,3] },
    { name: "Green Mamba",  tag: "Nitro monster",                 color: 0x16c768, accent: 0x06210f, body: "super",  maxSpeed: 76, accel: 29, steer: 10, nitroPower: 56, stats: [3,4,4,5] },
    { name: "Night Hawk",   tag: "Top speed legend, hard to turn", color: 0x262a33, accent: 0xff2fd0, body: "hyper",  maxSpeed: 92, accel: 27, steer: 7,  nitroPower: 40, stats: [5,3,2,4] }
];
const STAT_NAMES = ["Speed", "Acceleration", "Handling", "Nitro"];

const BODY = {
    sedan:  { len: 4.6, wid: 2.1,  h: 0.75, cabL: 2.3, cabH: 0.8,  cabZ: -0.2, spoiler: false, stripe: false },
    sport:  { len: 4.4, wid: 2.2,  h: 0.65, cabL: 1.9, cabH: 0.7,  cabZ: -0.3, spoiler: true,  stripe: true  },
    muscle: { len: 4.8, wid: 2.3,  h: 0.85, cabL: 2.0, cabH: 0.75, cabZ: -0.5, spoiler: false, stripe: true  },
    super:  { len: 4.5, wid: 2.3,  h: 0.55, cabL: 1.7, cabH: 0.6,  cabZ: -0.2, spoiler: true,  stripe: false },
    hyper:  { len: 4.7, wid: 2.35, h: 0.5,  cabL: 1.6, cabH: 0.55, cabZ: -0.1, spoiler: true,  stripe: true  }
};

/* ------------------------------------------------------------------
   TRACK CONSTANTS
------------------------------------------------------------------ */
const ROAD_HALF = 12;       // asphalt half-width
const ROAD_Y = 0.05;
const LANES = [-8, 0, 8];   // traffic lanes
const OFFROAD = 11.8;       // slow down beyond this
const WALL = 18.8;          // barrier limit for the player
const GAS_LIMIT = 24;       // scenery limit

/* ------------------------------------------------------------------
   STATE
------------------------------------------------------------------ */
let state = "menu";         // menu | countdown | playing | paused | over
let sel = 0;
let renderer, scene, camera, show, showCam, showGroup, showCarMesh, showScale = 1;
let player = null;
const traffic = [];
const keys = { left: false, right: false, accelerate: false, brake: false, nitro: false };

let u = 0.97, lane = 0, speed = 0, nitro = 100, health = 100;
let score = 0, distance = 0, steerVis = 0;
let lap = 0, lapT = 0, bestLap = null, lapStarted = false;
let hitCd = 0, shake = 0, countdownT = 0, lastCount = -1, time = 0, boost = false;
let soundOn = true, resultAction = null;
const lookAtPos = new THREE.Vector3();

/* ------------------------------------------------------------------
   AUDIO
------------------------------------------------------------------ */
let audioCtx = null, engOsc = null, engGain = null;

function ensureAudio() {
    try {
        if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        if (audioCtx.state === "suspended") audioCtx.resume();
    } catch (e) {}
}
function beep(freq, dur, type = "square", vol = 0.08) {
    if (!soundOn) return;
    try {
        ensureAudio();
        const o = audioCtx.createOscillator(), g = audioCtx.createGain();
        o.type = type; o.frequency.value = freq;
        o.connect(g); g.connect(audioCtx.destination);
        g.gain.setValueAtTime(vol, audioCtx.currentTime);
        g.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + dur);
        o.start(); o.stop(audioCtx.currentTime + dur);
    } catch (e) {}
}
function startEngine() {
    try {
        ensureAudio();
        if (engOsc || !audioCtx) return;
        engOsc = audioCtx.createOscillator();
        engOsc.type = "sawtooth";
        const f = audioCtx.createBiquadFilter();
        f.type = "lowpass"; f.frequency.value = 550;
        engGain = audioCtx.createGain(); engGain.gain.value = 0;
        engOsc.connect(f); f.connect(engGain); engGain.connect(audioCtx.destination);
        engOsc.start();
    } catch (e) {}
}
function updateEngine() {
    if (!engOsc || !audioCtx) return;
    const on = soundOn && (state === "playing" || state === "countdown");
    const t = audioCtx.currentTime;
    engOsc.frequency.setTargetAtTime(50 + speed * 3.2 + (boost ? 25 : 0), t, 0.05);
    engGain.gain.setTargetAtTime(on ? 0.045 : 0, t, 0.12);
}

/* ------------------------------------------------------------------
   TEXTURE HELPERS
------------------------------------------------------------------ */
function canvasTex(w, h, draw) {
    const c = document.createElement("canvas");
    c.width = w; c.height = h;
    draw(c.getContext("2d"), w, h);
    const t = new THREE.CanvasTexture(c);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    return t;
}
let seed = 20240607;
const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };

/* ------------------------------------------------------------------
   CAR MODEL
------------------------------------------------------------------ */
function createCar(color, type, accent) {
    const s = BODY[type], g = new THREE.Group();
    const paint = new THREE.MeshLambertMaterial({ color });
    const acc = new THREE.MeshLambertMaterial({ color: accent });
    const dark = new THREE.MeshLambertMaterial({ color: 0x0d1117 });
    const rimMat = new THREE.MeshLambertMaterial({ color: 0xc8ccd4 });
    const glass = new THREE.MeshPhongMaterial({ color: 0x0a1826, shininess: 90, specular: 0x88bbee });
    const base = 0.42, top = base + s.h;
    const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
    const add = (geo, mat, x, y, z) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); g.add(m); return m; };

    add(box(s.wid, s.h, s.len), paint, 0, base + s.h / 2, 0);                              // body
    add(box(s.wid - 0.35, s.cabH, s.cabL), glass, 0, top + s.cabH / 2, s.cabZ);            // glass cabin
    add(box(s.wid - 0.4, 0.07, s.cabL - 0.55), paint, 0, top + s.cabH + 0.035, s.cabZ);    // roof
    add(box(s.wid + 0.1, 0.12, 0.35), dark, 0, base + 0.02, s.len / 2);                    // front splitter
    add(box(s.wid + 0.1, 0.16, 0.3), dark, 0, base + 0.04, -s.len / 2);                    // rear diffuser
    for (const sx of [-1, 1]) add(box(0.1, 0.18, s.len * 0.5), dark, sx * s.wid / 2, base + 0.04, 0); // skirts

    const head = new THREE.MeshBasicMaterial({ color: 0xfff6c8 });
    const tail = new THREE.MeshBasicMaterial({ color: 0x991111 });
    for (const sx of [-1, 1]) {
        add(box(0.5, 0.16, 0.06), head, sx * (s.wid / 2 - 0.4), base + s.h * 0.6, s.len / 2 + 0.01);
        add(box(0.6, 0.14, 0.06), tail, sx * (s.wid / 2 - 0.4), base + s.h * 0.65, -s.len / 2 - 0.01);
    }

    const wheels = [];
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
        const pivot = new THREE.Group();
        pivot.position.set(sx * (s.wid / 2 - 0.02), 0.46, sz * s.len * 0.31);
        const tire = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.46, 0.4, 16), dark);
        const rim = new THREE.Mesh(new THREE.CylinderGeometry(0.27, 0.27, 0.42, 8), rimMat);
        tire.rotation.z = rim.rotation.z = Math.PI / 2;
        pivot.add(tire, rim);
        g.add(pivot);
        wheels.push(pivot);
    }

    if (s.stripe) for (const sx of [-0.2, 0.2])
        add(box(0.24, 0.012, s.len * 0.99), acc, sx, top + 0.008, 0);

    if (s.spoiler) {
        for (const sx of [-0.7, 0.7]) add(box(0.08, 0.5, 0.12), dark, sx, top + 0.25, -s.len / 2 + 0.3);
        add(box(s.wid - 0.1, 0.07, 0.55), acc, 0, top + 0.52, -s.len / 2 + 0.25);
    }

    // soft shadow
    const shadow = new THREE.Mesh(
        new THREE.PlaneGeometry(s.wid + 0.8, s.len + 0.8),
        new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.35, depthWrite: false })
    );
    shadow.rotation.x = -Math.PI / 2; shadow.position.y = 0.02;
    g.add(shadow);

    // nitro flames
    const flames = new THREE.Group();
    for (const sx of [-0.5, 0.5]) {
        const f = new THREE.Mesh(
            new THREE.ConeGeometry(0.2, 1.6, 8),
            new THREE.MeshBasicMaterial({ color: 0x4fc3ff, transparent: true, opacity: 0.85 })
        );
        f.rotation.x = -Math.PI / 2;
        f.position.set(sx, 0.7, -s.len / 2 - 0.8);
        flames.add(f);
    }
    flames.visible = false;
    g.add(flames);

    g.userData = { wheels, tail, flames, len: s.len };
    return g;
}

/* ------------------------------------------------------------------
   TRACK GEOMETRY (closed spline, sampled once)
------------------------------------------------------------------ */
const CP = [
    [0,-220],[160,-230],[290,-140],[310,0],[240,110],[120,90],[40,150],
    [-60,230],[-200,240],[-300,150],[-310,0],[-240,-90],[-130,-60],[-90,-150]
].map(([x, z]) => new THREE.Vector3(x, 0, z));

const curve = new THREE.CatmullRomCurve3(CP, true, "centripetal");
curve.arcLengthDivisions = 2000;
const TRACK_LEN = curve.getLength();
const N = 800;
const S = [];
for (let i = 0; i < N; i++) {
    const p = curve.getPointAt(i / N), t = curve.getTangentAt(i / N);
    const l = Math.hypot(t.x, t.z) || 1;
    S.push({ x: p.x, z: p.z, tx: t.x / l, tz: t.z / l });
}
S.push(S[0]);

const P = { x: 0, z: 0, tx: 0, tz: 1, yaw: 0 };
function pose(uu, off) {
    uu = ((uu % 1) + 1) % 1;
    const f = uu * N;
    let i = Math.floor(f); if (i >= N) i = N - 1;
    const k = f - i, a = S[i], b = S[i + 1];
    let tx = a.tx + (b.tx - a.tx) * k, tz = a.tz + (b.tz - a.tz) * k;
    const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l;
    P.tx = tx; P.tz = tz; P.yaw = Math.atan2(tx, tz);
    P.x = a.x + (b.x - a.x) * k - tz * off;
    P.z = a.z + (b.z - a.z) * k + tx * off;
    return P;
}
function placeCar(car, uu, off) {
    pose(uu, off);
    car.position.set(P.x, ROAD_Y + 0.03, P.z);
    car.rotation.y = P.yaw;
}

function ribbon(a, b, y, mat, repeats) {
    const pos = [], nor = [], uv = [], idx = [];
    for (let i = 0; i <= N; i++) {
        const s = S[i], rx = -s.tz, rz = s.tx, v = i / N * repeats;
        pos.push(s.x + rx * a, y, s.z + rz * a, s.x + rx * b, y, s.z + rz * b);
        nor.push(0, 1, 0, 0, 1, 0);
        uv.push(0, v, 1, v);
        if (i < N) { const k = i * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3));
    geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    geo.setIndex(idx);
    const m = new THREE.Mesh(geo, mat);
    scene.add(m);
    return m;
}

function farFromTrack(x, z, d, pts) {
    const d2 = d * d;
    for (const p of pts) { const dx = p.x - x, dz = p.z - z; if (dx * dx + dz * dz < d2) return false; }
    return true;
}

function buildWorld() {
    // sky
    scene.background = canvasTex(8, 256, (x, w, h) => {
        const g = x.createLinearGradient(0, 0, 0, h);
        g.addColorStop(0, "#2d7fd0"); g.addColorStop(0.55, "#8cc9ee"); g.addColorStop(1, "#d9eefa");
        x.fillStyle = g; x.fillRect(0, 0, w, h);
    });
    scene.fog = new THREE.Fog(0xcfe8f7, 140, 900);

    scene.add(new THREE.HemisphereLight(0xffffff, 0x4a6b3a, 0.95));
    const sun = new THREE.DirectionalLight(0xfff1d0, 0.95);
    sun.position.set(-200, 300, -120);
    scene.add(sun);

    const sunBall = new THREE.Mesh(new THREE.SphereGeometry(45, 16, 16), new THREE.MeshBasicMaterial({ color: 0xfff3b8, fog: false }));
    sunBall.position.set(-600, 320, -900);
    scene.add(sunBall);

    for (let i = 0; i < 16; i++) {
        const c = new THREE.Group(), a = rnd() * Math.PI * 2, r = 600 + rnd() * 500;
        for (let k = 0; k < 4; k++) {
            const b = new THREE.Mesh(new THREE.SphereGeometry(30 + rnd() * 25, 8, 6),
                new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.9, fog: false }));
            b.position.set(k * 40 - 60, rnd() * 10, rnd() * 30);
            b.scale.set(1.5, 0.5, 1);
            c.add(b);
        }
        c.position.set(Math.cos(a) * r, 160 + rnd() * 90, Math.sin(a) * r);
        scene.add(c);
    }

    // grass
    const grassTex = canvasTex(128, 128, (x, w, h) => {
        x.fillStyle = "#2f7d3a"; x.fillRect(0, 0, w, h);
        for (let i = 0; i < 1400; i++) {
            x.fillStyle = `rgba(${20 + rnd()*30|0},${90 + rnd()*60|0},${30 + rnd()*30|0},0.55)`;
            x.fillRect(rnd() * w, rnd() * h, 2, 2);
        }
    });
    grassTex.repeat.set(220, 220);
    const grass = new THREE.Mesh(new THREE.PlaneGeometry(3400, 3400), new THREE.MeshLambertMaterial({ map: grassTex }));
    grass.rotation.x = -Math.PI / 2; grass.position.y = -0.1;
    scene.add(grass);

    // distant mountains
    for (let i = 0; i < 26; i++) {
        const a = i / 26 * Math.PI * 2 + rnd() * 0.2, r = 900 + rnd() * 120;
        const h = 120 + rnd() * 170;
        const m = new THREE.Mesh(new THREE.ConeGeometry(110 + rnd() * 80, h, 6),
            new THREE.MeshLambertMaterial({ color: i % 2 ? 0x5f7f9c : 0x6d8aa5 }));
        m.position.set(Math.cos(a) * r, h / 2 - 5, Math.sin(a) * r);
        scene.add(m);
    }

    // road surfaces
    const anis = renderer.capabilities.getMaxAnisotropy();
    const roadTex = canvasTex(256, 256, (x, w, h) => {
        x.fillStyle = "#2c313b"; x.fillRect(0, 0, w, h);
        for (let i = 0; i < 3500; i++) {
            const v = 35 + rnd() * 35 | 0;
            x.fillStyle = `rgba(${v},${v},${v + 6},0.55)`;
            x.fillRect(rnd() * w, rnd() * h, 2, 2);
        }
        x.fillStyle = "#f0f0f0";
        x.fillRect(8, 0, 5, h); x.fillRect(243, 0, 5, h);                 // edge lines
        x.fillStyle = "#e6e6e6";
        x.fillRect(83, 0, 4, 110); x.fillRect(169, 0, 4, 110);           // lane dashes
    });
    roadTex.repeat.set(1, 1); roadTex.wrapS = THREE.ClampToEdgeWrapping; roadTex.anisotropy = anis;
    const road = ribbon(-ROAD_HALF, ROAD_HALF, ROAD_Y, new THREE.MeshLambertMaterial({
        map: roadTex, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2
    }), TRACK_LEN / 24);

    const kerbTex = canvasTex(32, 64, (x, w, h) => {
        x.fillStyle = "#d8262c"; x.fillRect(0, 0, w, h / 2);
        x.fillStyle = "#f4f4f4"; x.fillRect(0, h / 2, w, h / 2);
    });
    kerbTex.anisotropy = anis; kerbTex.wrapS = THREE.ClampToEdgeWrapping;
    const kerbMat = new THREE.MeshLambertMaterial({ map: kerbTex, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
    ribbon(ROAD_HALF, ROAD_HALF + 2.6, ROAD_Y + 0.02, kerbMat, TRACK_LEN / 5.2);
    ribbon(-ROAD_HALF - 2.6, -ROAD_HALF, ROAD_Y + 0.02, kerbMat, TRACK_LEN / 5.2);

    const gravel = new THREE.MeshLambertMaterial({ color: 0x9c8a63, side: THREE.DoubleSide });
    ribbon(ROAD_HALF + 2.6, 22, 0.01, gravel, 1);
    ribbon(-22, -ROAD_HALF - 2.6, 0.01, gravel, 1);

    // barriers (instanced)
    const barrierCount = Math.floor(TRACK_LEN / 8);
    const whiteList = [], redList = [], dummy = new THREE.Object3D();
    for (let k = 0; k < barrierCount; k++) {
        for (const side of [-1, 1]) {
            pose(k / barrierCount, side * 22.8);
            dummy.position.set(P.x, 0.7, P.z);
            dummy.rotation.set(0, P.yaw, 0);
            dummy.updateMatrix();
            (k % 2 ? whiteList : redList).push(dummy.matrix.clone());
        }
    }
    [[whiteList, 0xf2f2f2], [redList, 0xd8262c]].forEach(([list, col]) => {
        const im = new THREE.InstancedMesh(new THREE.BoxGeometry(0.7, 1.4, 8.3), new THREE.MeshLambertMaterial({ color: col }), list.length);
        list.forEach((m, i) => im.setMatrixAt(i, m));
        im.instanceMatrix.needsUpdate = true;
        scene.add(im);
    });

    // trees (instanced)
    const pts = []; for (let i = 0; i < N; i += 5) pts.push(S[i]);
    const trees = [];
    for (let a = 0; a < 6000 && trees.length < 420; a++) {
        const x = (rnd() - 0.5) * 1000, z = (rnd() - 0.5) * 900;
        if (farFromTrack(x, z, 44, pts)) trees.push([x, z, 0.8 + rnd() * 0.9, rnd() * 6.28]);
    }
    const trunkG = new THREE.CylinderGeometry(0.45, 0.7, 3.2, 6); trunkG.translate(0, 1.6, 0);
    const leafG1 = new THREE.ConeGeometry(3, 5.5, 8); leafG1.translate(0, 5.2, 0);
    const leafG2 = new THREE.ConeGeometry(2.2, 4.5, 8); leafG2.translate(0, 8, 0);
    const trunkM = new THREE.InstancedMesh(trunkG, new THREE.MeshLambertMaterial({ color: 0x6b4426 }), trees.length);
    const leaf1 = new THREE.InstancedMesh(leafG1, new THREE.MeshLambertMaterial({ color: 0x1b6b30 }), trees.length);
    const leaf2 = new THREE.InstancedMesh(leafG2, new THREE.MeshLambertMaterial({ color: 0x23823b }), trees.length);
    trees.forEach(([x, z, sc, ry], i) => {
        dummy.position.set(x, 0, z); dummy.rotation.set(0, ry, 0); dummy.scale.set(sc, sc, sc); dummy.updateMatrix();
        trunkM.setMatrixAt(i, dummy.matrix); leaf1.setMatrixAt(i, dummy.matrix); leaf2.setMatrixAt(i, dummy.matrix);
    });
    [trunkM, leaf1, leaf2].forEach(m => { m.instanceMatrix.needsUpdate = true; scene.add(m); });

    // start / finish line
    pose(0, 0);
    const startYaw = P.yaw, sx = P.x, sz = P.z;
    const checker = canvasTex(128, 16, (x, w, h) => {
        for (let r = 0; r < 2; r++) for (let c = 0; c < 16; c++) {
            x.fillStyle = (r + c) % 2 ? "#111" : "#fff"; x.fillRect(c * 8, r * 8, 8, 8);
        }
    });
    checker.wrapS = checker.wrapT = THREE.ClampToEdgeWrapping;
    const line = new THREE.Mesh(new THREE.PlaneGeometry(24, 3), new THREE.MeshBasicMaterial({ map: checker, polygonOffset: true, polygonOffsetFactor: -5, polygonOffsetUnits: -5 }));
    line.rotation.order = "YXZ"; line.rotation.y = startYaw; line.rotation.x = -Math.PI / 2;
    line.position.set(sx, ROAD_Y + 0.04, sz);
    scene.add(line);

    const gantry = new THREE.Group();
    gantry.position.set(sx, 0, sz); gantry.rotation.y = startYaw;
    const steel = new THREE.MeshLambertMaterial({ color: 0x3a4152 });
    for (const px of [-15.5, 15.5]) { const p = new THREE.Mesh(new THREE.BoxGeometry(1.2, 10, 1.2), steel); p.position.set(px, 5, 0); gantry.add(p); }
    const bannerTex = canvasTex(512, 64, (x, w, h) => {
        x.fillStyle = "#12182a"; x.fillRect(0, 0, w, h);
        x.fillStyle = "#ffb020"; x.font = "700 40px Arial"; x.textAlign = "center"; x.textBaseline = "middle";
        x.fillText("START / FINISH", w / 2, h / 2 + 2);
        for (let i = 0; i < 32; i++) { x.fillStyle = i % 2 ? "#fff" : "#111"; x.fillRect(i * 16, 0, 16, 6); x.fillRect(i * 16, h - 6, 16, 6); }
    });
    bannerTex.wrapS = bannerTex.wrapT = THREE.ClampToEdgeWrapping;
    const beam = new THREE.Mesh(new THREE.BoxGeometry(32, 3, 1), new THREE.MeshBasicMaterial({ map: bannerTex }));
    beam.position.set(0, 10, 0); gantry.add(beam);
    scene.add(gantry);

    // grandstand next to the start line (left side of the road)
    const crowd = canvasTex(256, 64, (x, w, h) => {
        x.fillStyle = "#2a3040"; x.fillRect(0, 0, w, h);
        const cols = ["#e84a4a", "#f2c14e", "#4aa3e8", "#f4f4f4", "#5fd38a", "#c76be0"];
        for (let i = 0; i < 700; i++) { x.fillStyle = cols[rnd() * cols.length | 0]; x.fillRect(rnd() * w, rnd() * h, 3, 3); }
    });
    crowd.repeat.set(6, 1);
    const stand = new THREE.Group();
    stand.position.set(sx, 0, sz); stand.rotation.y = startYaw;
    for (let k = 0; k < 3; k++) {
        const st = new THREE.Mesh(new THREE.BoxGeometry(6, 2.5 + k * 2.5, 70), new THREE.MeshLambertMaterial({ map: crowd }));
        st.position.set(30 + k * 6, (2.5 + k * 2.5) / 2, 0);
        stand.add(st);
    }
    scene.add(stand);
}

/* ------------------------------------------------------------------
   MINIMAP
------------------------------------------------------------------ */
const mini = $("minimap"), mctx = mini.getContext("2d");
let mapBounds = null, mapBase = null;
function buildMinimap() {
    let minX = 1e9, maxX = -1e9, minZ = 1e9, maxZ = -1e9;
    S.forEach(p => { minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x); minZ = Math.min(minZ, p.z); maxZ = Math.max(maxZ, p.z); });
    const sc = (mini.width - 40) / Math.max(maxX - minX, maxZ - minZ);
    mapBounds = { minX, minZ, sc, ox: (mini.width - (maxX - minX) * sc) / 2, oz: (mini.height - (maxZ - minZ) * sc) / 2 };
    mapBase = document.createElement("canvas"); mapBase.width = mini.width; mapBase.height = mini.height;
    const c = mapBase.getContext("2d");
    c.lineJoin = "round"; c.lineCap = "round";
    const path = () => { c.beginPath(); S.forEach((p, i) => { const [x, y] = mm(p.x, p.z); i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.closePath(); };
    c.strokeStyle = "#0a101c"; c.lineWidth = 15; path(); c.stroke();
    c.strokeStyle = "#8c97aa"; c.lineWidth = 9; path(); c.stroke();
    const [fx, fy] = mm(S[0].x, S[0].z);
    c.fillStyle = "#fff"; c.fillRect(fx - 7, fy - 2, 14, 4);
}
function mm(x, z) { return [mapBounds.ox + (x - mapBounds.minX) * mapBounds.sc, mapBounds.oz + (z - mapBounds.minZ) * mapBounds.sc]; }
function drawMinimap() {
    mctx.clearRect(0, 0, mini.width, mini.height);
    mctx.drawImage(mapBase, 0, 0);
    for (const t of traffic) { const [x, y] = mm(t.car.position.x, t.car.position.z); mctx.fillStyle = "#ff6b5e"; mctx.beginPath(); mctx.arc(x, y, 6, 0, 7); mctx.fill(); }
    if (player) { const [x, y] = mm(player.position.x, player.position.z); mctx.fillStyle = "#ffb020"; mctx.strokeStyle = "#fff"; mctx.lineWidth = 3; mctx.beginPath(); mctx.arc(x, y, 9, 0, 7); mctx.fill(); mctx.stroke(); }
}

/* ------------------------------------------------------------------
   SHOWROOM (home page)
------------------------------------------------------------------ */
function buildShowroom() {
    show = new THREE.Scene();
    show.background = canvasTex(8, 256, (x, w, h) => {
        const g = x.createLinearGradient(0, 0, 0, h);
        g.addColorStop(0, "#05080f"); g.addColorStop(0.6, "#111b2e"); g.addColorStop(1, "#1d2c47");
        x.fillStyle = g; x.fillRect(0, 0, w, h);
    });
    show.fog = new THREE.Fog(0x111b2e, 20, 60);
    show.add(new THREE.HemisphereLight(0xcfe4ff, 0x1a2233, 1.0));
    const key = new THREE.DirectionalLight(0xffffff, 1.0); key.position.set(6, 9, 7); show.add(key);
    const rim = new THREE.DirectionalLight(0xffb020, 0.9); rim.position.set(-8, 4, -6); show.add(rim);

    const floor = new THREE.Mesh(new THREE.CircleGeometry(60, 48), new THREE.MeshLambertMaterial({ color: 0x0c1424 }));
    floor.rotation.x = -Math.PI / 2; floor.position.y = -0.3; show.add(floor);
    const grid = new THREE.GridHelper(120, 60, 0x2a3a58, 0x15203a); grid.position.y = -0.29; show.add(grid);
    const plat = new THREE.Mesh(new THREE.CylinderGeometry(4.6, 4.8, 0.3, 48), new THREE.MeshLambertMaterial({ color: 0x1a2438 }));
    plat.position.y = -0.15; show.add(plat);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(4.7, 0.07, 8, 72), new THREE.MeshBasicMaterial({ color: 0xffb020 }));
    ring.rotation.x = Math.PI / 2; ring.position.y = 0.02; show.add(ring);

    showGroup = new THREE.Group(); show.add(showGroup);
    showCam = new THREE.PerspectiveCamera(42, 1, 0.1, 200);
    setShowCar();
}
function setShowCar() {
    if (showCarMesh) showGroup.remove(showCarMesh);
    const c = CARS[sel];
    showCarMesh = createCar(c.color, c.body, c.accent);
    showCarMesh.userData.flames.visible = false;
    showScale = 0.01;
    showCarMesh.scale.setScalar(showScale);
    showGroup.add(showCarMesh);
}

/* ------------------------------------------------------------------
   TRAFFIC
------------------------------------------------------------------ */
const TRAFFIC_COLORS = [0x1768d4, 0xf2c52b, 0x22a05a, 0x9b42b8, 0xef7b21, 0xeeeeee, 0x35c7d1, 0xb23a48];
const LANE_SPEED = { "-8": 32, "0": 27, "8": 36 };

function buildTraffic() {
    for (let i = 0; i < CONFIG.traffic; i++) {
        const car = createCar(TRAFFIC_COLORS[i % TRAFFIC_COLORS.length], i % 2 ? "sedan" : "sport", 0xffffff);
        scene.add(car);
        traffic.push({ car, lane: 0, speed: 0, u: 0, ahead: true, near: false, phase: rnd() * 6 });
    }
}
function resetTraffic() {
    traffic.forEach((t, i) => {
        t.lane = LANES[i % 3];
        t.speed = LANE_SPEED[t.lane] * CONFIG.speed;
        t.u = (0.97 + 0.06 + i * (0.92 / traffic.length)) % 1;
        t.ahead = true; t.near = false;
        t.car.visible = true;
        placeCar(t.car, t.u, t.lane);
    });
}

/* ------------------------------------------------------------------
   UI HELPERS
------------------------------------------------------------------ */
function fmt(t) { return Math.floor(t / 60) + ":" + (t % 60).toFixed(1).padStart(4, "0"); }
function toast(text) {
    const el = $("toast");
    el.textContent = text; el.classList.remove("show"); void el.offsetWidth; el.classList.add("show");
}
function bestScore() { try { return +(localStorage.getItem("turbo_best") || 0); } catch (e) { return 0; } }
function saveBest(v) { try { localStorage.setItem("turbo_best", String(v)); } catch (e) {} }

function renderMenu() {
    const c = CARS[sel];
    $("carName").textContent = c.name;
    $("carTag").textContent = c.tag;
    $("carStats").innerHTML = STAT_NAMES.map((n, i) =>
        `<div class="stat">${n}<div class="seg">${[1,2,3,4,5].map(k => `<i class="${k <= c.stats[i] ? "on" : ""}"></i>`).join("")}</div></div>`
    ).join("");
    [...$("carDots").children].forEach((d, i) => d.classList.toggle("sel", i === sel));
}
function buildDots() {
    CARS.forEach((c, i) => {
        const d = document.createElement("div");
        d.className = "dot"; d.style.background = "#" + c.color.toString(16).padStart(6, "0");
        d.title = c.name;
        d.addEventListener("click", () => { sel = i; renderMenu(); setShowCar(); beep(520, 0.08, "triangle"); });
        $("carDots").appendChild(d);
    });
}
function selectCar(d) {
    sel = (sel + d + CARS.length) % CARS.length;
    renderMenu(); setShowCar(); beep(520 + sel * 60, 0.09, "triangle");
}
function showScreen(name) {
    $("menu").classList.toggle("hidden", name !== "menu");
    $("result").classList.toggle("hidden", name !== "result");
    const playing = name === "game" || name === "result";
    $("hud").classList.toggle("hidden", !playing);
    $("dash").classList.toggle("hidden", !playing);
    $("controls").classList.toggle("hidden", name !== "game");
}
function showResult(title, html, label, action) {
    $("resultTitle").textContent = title;
    $("resultBody").innerHTML = html;
    $("resultPrimary").textContent = label;
    resultAction = action;
    showScreen("result");
}

/* ------------------------------------------------------------------
   GAME FLOW
------------------------------------------------------------------ */
function startGame() {
    if (state !== "menu" && state !== "over") return;
    ensureAudio(); startEngine();
    if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
    container.focus();

    if (player) scene.remove(player);
    const c = CARS[sel];
    player = createCar(c.color, c.body, c.accent);
    scene.add(player);

    u = 0.97; lane = 0; speed = 0; nitro = 100; health = 100;
    score = 0; distance = 0; steerVis = 0; hitCd = 0; shake = 0;
    lap = 0; lapT = 0; bestLap = null; lapStarted = false; boost = false;
    Object.keys(keys).forEach(k => keys[k] = false);
    resetTraffic();
    placeCar(player, u, lane);
    camera.fov = 62; camera.updateProjectionMatrix();
    updateCamera(0, true);

    state = "countdown"; countdownT = 3.4; lastCount = -1;
    $("countdown").classList.remove("hidden");
    showScreen("game");
}
function pauseGame() {
    if (state !== "playing") return;
    state = "paused";
    showResult("Paused", "Take a breath.<br>Your race is waiting.", "Resume", resumeGame);
}
function resumeGame() {
    if (state !== "paused") return;
    state = "playing";
    container.focus();
    showScreen("game");
}
function toMenu() {
    if (state === "menu") return;
    state = "menu";
    if (player) { scene.remove(player); player = null; }
    $("countdown").classList.add("hidden");
    setShowCar();
    showScreen("menu");
}
function gameOver() {
    state = "over";
    beep(110, 0.6, "sawtooth", 0.12);
    const best = bestScore(), s = Math.floor(score);
    const isNew = s > best;
    if (isNew) saveBest(s);
    showResult(
        "Race over",
        `Score <b>${s}</b>${isNew ? " (new record!)" : ` · Record <b>${best}</b>`}<br>` +
        `Distance <b>${Math.floor(distance)} m</b> · Laps <b>${Math.max(0, lap - (lapStarted ? 0 : 0))}</b><br>` +
        `Best lap <b>${bestLap === null ? "--" : fmt(bestLap)}</b> · Car <b>${CARS[sel].name}</b>`,
        "Race again", startGame
    );
}
function crash(t) {
    hitCd = 1.3; shake = 1;
    health -= 22 * CONFIG.damage;
    speed *= 0.45;
    const dir = (lane - t.lane) >= 0 ? 1 : -1;
    lane += dir * 2.5;
    beep(90, 0.35, "sawtooth", 0.14);
    toast("Crash!");
    if (health <= 0) { health = 0; gameOver(); }
}

/* ------------------------------------------------------------------
   PHYSICS STEP
------------------------------------------------------------------ */
function step(dt) {
    const car = CARS[sel];
    boost = keys.nitro && nitro > 0 && speed > 5;

    if (keys.accelerate) speed += car.accel * dt; else speed -= 6 * dt;
    if (keys.brake) speed -= 55 * dt;
    if (boost) { speed += car.nitroPower * dt; nitro -= 22 * dt; } else nitro = Math.min(100, nitro + 6 * dt);
    nitro = Math.max(0, nitro);

    const cap = boost ? car.maxSpeed * 1.28 : car.maxSpeed;
    if (speed > cap) speed = Math.max(cap, speed - 50 * dt);

    // steering
    const dir = (keys.right ? 1 : 0) - (keys.left ? 1 : 0);
    const grip = 0.35 + 0.65 * Math.min(1, speed / 25);
    lane += dir * car.steer * grip * dt;
    steerVis += (dir - steerVis) * Math.min(1, 8 * dt);

    // off-road & walls
    if (Math.abs(lane) > OFFROAD) { speed -= 22 * dt; shake = Math.max(shake, 0.25); }
    if (Math.abs(lane) > WALL) {
        lane = Math.sign(lane) * WALL;
        if (hitCd <= 0 && speed > 10) {
            hitCd = 0.9; shake = 0.8; health -= 8 * CONFIG.damage; speed *= 0.6;
            beep(130, 0.2, "sawtooth", 0.1); toast("Wall hit!");
            if (health <= 0) { health = 0; gameOver(); return; }
        }
    }
    speed = Math.max(0, speed);

    // progress
    u += speed * dt / TRACK_LEN;
    if (u >= 1) {
        u -= 1;
        if (lapStarted) {
            score += 500;
            if (bestLap === null || lapT < bestLap) { bestLap = lapT; toast("Best lap " + fmt(lapT)); }
            else toast("Lap " + lap + " · " + fmt(lapT));
            beep(880, 0.15, "triangle");
        }
        lap++; lapStarted = true; lapT = 0;
    }
    if (lapStarted) lapT += dt;
    distance += speed * dt;
    score += speed * dt * (boost ? 1.0 : 0.5);

    hitCd = Math.max(0, hitCd - dt);
    shake = Math.max(0, shake - dt * 2.2);

    placeCar(player, u, lane);
    player.rotation.y += steerVis * 0.12;
    player.rotation.z = -steerVis * 0.025;
    player.visible = hitCd <= 0 || Math.floor(time * 14) % 2 === 0;
    player.userData.tail.color.setHex(keys.brake ? 0xff2a2a : 0x991111);
    const fl = player.userData.flames;
    fl.visible = boost;
    if (boost) fl.children.forEach(f => f.scale.set(1, 0.7 + Math.random() * 0.8, 1));

    // traffic
    for (const t of traffic) {
        t.u = (t.u + t.speed * dt / TRACK_LEN) % 1;
        const off = t.lane + Math.sin(time * 0.6 + t.phase) * 0.5;
        placeCar(t.car, t.u, off);

        let du = t.u - u; du -= Math.round(du);
        const dAlong = du * TRACK_LEN, dLat = off - lane;

        if (hitCd <= 0 && Math.abs(dAlong) < 4.7 && Math.abs(dLat) < 2.4) {
            crash(t);
            if (state === "over") return;
        } else if (!t.near && speed > 30 && Math.abs(dAlong) < 4.7 && Math.abs(dLat) >= 2.4 && Math.abs(dLat) < 3.6) {
            t.near = true; score += 50; toast("Close call +50"); beep(700, 0.07, "triangle");
        }
        if (Math.abs(dAlong) > 9) t.near = false;

        const nowAhead = du > 0;
        if (t.ahead && !nowAhead && Math.abs(du) < 0.05) { score += 25; }
        t.ahead = nowAhead;
    }
}

/* ------------------------------------------------------------------
   CAMERA
------------------------------------------------------------------ */
const desired = new THREE.Vector3();
function updateCamera(dt, snap) {
    const car = CARS[sel];
    pose(u, lane * 0.85);
    const back = 11 + speed * 0.03;
    desired.set(P.x - P.tx * back, 4.4 + speed * 0.012, P.z - P.tz * back);
    const lk = new THREE.Vector3(P.x + P.tx * 14, 1.6, P.z + P.tz * 14);
    if (snap) { camera.position.copy(desired); lookAtPos.copy(lk); }
    else {
        camera.position.lerp(desired, 1 - Math.exp(-7 * dt));
        lookAtPos.lerp(lk, 1 - Math.exp(-10 * dt));
    }
    if (shake > 0) camera.position.add(new THREE.Vector3((Math.random() - 0.5) * shake, (Math.random() - 0.5) * shake * 0.6, (Math.random() - 0.5) * shake));
    camera.lookAt(lookAtPos);
    const targetFov = 62 + Math.min(1, speed / car.maxSpeed) * 12 + (boost ? 10 : 0);
    camera.fov += (targetFov - camera.fov) * Math.min(1, 4 * dt);
    camera.updateProjectionMatrix();
}

/* ------------------------------------------------------------------
   HUD
------------------------------------------------------------------ */
function updateHud() {
    const kmh = speed * 3;
    $("speedNum").textContent = Math.floor(kmh);
    const g = $("gaugeFill");
    g.setAttribute("stroke-dasharray", Math.min(100, kmh / 330 * 100).toFixed(1) + " 100");
    g.setAttribute("stroke", boost ? "#2fd3c0" : "#ffb020");
    $("score").textContent = Math.floor(score);
    $("distance").textContent = Math.floor(distance) + " m";
    $("nitroFill").style.width = nitro + "%";
    $("healthFill").style.width = health + "%";
    $("lap").textContent = lap;
    $("lapTime").textContent = fmt(lapT);
    $("bestLap").textContent = bestLap === null ? "--" : fmt(bestLap);
    drawMinimap();
}

/* ------------------------------------------------------------------
   MAIN LOOP
------------------------------------------------------------------ */
let last = 0;
function animate(now = 0) {
    requestAnimationFrame(animate);
    const dt = Math.min((now - last) / 1000 || 0, 0.05);
    last = now; time += dt;

    if (state === "menu") {
        showGroup.rotation.y += dt * 0.5;
        showScale += (1.35 - showScale) * Math.min(1, 6 * dt);
        showCarMesh.scale.setScalar(showScale);
        showCarMesh.userData.wheels.forEach(w => w.rotation.x += dt * 2);
        const aspect = container.clientWidth / container.clientHeight;
        showCam.aspect = aspect; showCam.updateProjectionMatrix();
        const dist = aspect < 1 ? 17 : 12.5;
        showCam.position.set(0, 3.2, dist);
        showCam.lookAt(0, -0.2, 0);
        speed = 0; updateEngine();
        renderer.render(show, showCam);
        return;
    }

    if (state === "countdown") {
        countdownT -= dt;
        const n = Math.ceil(countdownT - 0.4);
        if (n !== lastCount) {
            lastCount = n;
            const el = $("countdown");
            el.textContent = n > 0 ? n : "GO!";
            el.classList.remove("pop"); void el.offsetWidth; el.classList.add("pop");
            beep(n > 0 ? 440 : 880, n > 0 ? 0.15 : 0.35, "square", 0.09);
        }
        if (countdownT <= 0.4 - 0.6 || countdownT <= -0.2) {
            // handled below
        }
        if (countdownT <= 0) { state = "playing"; setTimeout(() => $("countdown").classList.add("hidden"), 500); }
        updateCamera(dt, false);
    } else if (state === "playing") {
        step(dt);
        if (state === "playing") updateCamera(dt, false);
    }

    if (player) player.userData.wheels.forEach(w => w.rotation.x += speed * dt / 0.46);
    traffic.forEach(t => { if (state === "playing") t.car.userData.wheels.forEach(w => w.rotation.x += t.speed * dt / 0.46); });

    updateEngine();
    if (state !== "menu") updateHud();
    renderer.render(scene, camera);
}

/* ------------------------------------------------------------------
   INPUT
------------------------------------------------------------------ */
const KEYMAP = {
    ArrowLeft: "left", ArrowRight: "right", ArrowUp: "accelerate", ArrowDown: "brake",
    KeyA: "left", KeyD: "right", KeyW: "accelerate", KeyS: "brake",
    ShiftLeft: "nitro", ShiftRight: "nitro", Space: "nitro"
};
const isEnter = c => c === "Enter" || c === "NumpadEnter";

window.addEventListener("keydown", e => {
    const c = e.code;
    if (KEYMAP[c] || isEnter(c) || c === "Escape") e.preventDefault();
    if (c === "KeyN") { soundOn = !soundOn; toast(soundOn ? "Sound on" : "Sound off"); return; }
    if (e.repeat && isEnter(c)) return;

    if (state === "menu") {
        if (c === "ArrowLeft" || c === "KeyA") selectCar(-1);
        else if (c === "ArrowRight" || c === "KeyD") selectCar(1);
        else if (isEnter(c)) startGame();
        return;
    }
    if (state === "over") {
        if (isEnter(c)) startGame(); else if (c === "KeyM") toMenu();
        return;
    }
    if (state === "paused") {
        if (isEnter(c) || c === "Escape" || c === "KeyP") resumeGame(); else if (c === "KeyM") toMenu();
        return;
    }
    if (c === "Escape" || c === "KeyP") { pauseGame(); return; }
    if (KEYMAP[c]) keys[KEYMAP[c]] = true;
});
window.addEventListener("keyup", e => { if (KEYMAP[e.code]) keys[KEYMAP[e.code]] = false; });
window.addEventListener("blur", () => {
    Object.keys(keys).forEach(k => keys[k] = false);
    if (state === "playing") pauseGame();
});

document.querySelectorAll("[data-key]").forEach(b => {
    const k = b.dataset.key;
    b.addEventListener("pointerdown", e => { e.preventDefault(); keys[k] = true; b.setPointerCapture(e.pointerId); });
    ["pointerup", "pointercancel", "lostpointercapture"].forEach(ev => b.addEventListener(ev, () => keys[k] = false));
});

$("startButton").addEventListener("click", startGame);
$("prevCar").addEventListener("click", () => selectCar(-1));
$("nextCar").addEventListener("click", () => selectCar(1));
$("resultPrimary").addEventListener("click", () => resultAction && resultAction());
$("resultMenu").addEventListener("click", toMenu);

// make sure the iframe has keyboard focus (needed inside Streamlit)
container.addEventListener("pointerdown", () => { window.focus(); container.focus(); });
window.addEventListener("load", () => { window.focus(); container.focus(); });

/* ------------------------------------------------------------------
   BOOT
------------------------------------------------------------------ */
function resize() {
    if (!renderer) return;
    const w = container.clientWidth, h = container.clientHeight;
    camera.aspect = w / h; camera.updateProjectionMatrix();
    renderer.setSize(w, h);
}

function init() {
    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(62, container.clientWidth / container.clientHeight, 0.5, 2000);
    renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.domElement.className = "main";
    container.insertBefore(renderer.domElement, container.firstChild);

    buildWorld();
    buildTraffic();
    resetTraffic();
    buildMinimap();
    buildShowroom();
    buildDots();
    renderMenu();
    showScreen("menu");

    window.addEventListener("resize", resize);
    animate();
}

try { init(); }
catch (err) {
    console.error(err);
    document.querySelector(".sub").textContent = "Could not start the 3D engine. Check your internet connection (Three.js loads from a CDN) and that WebGL is enabled.";
}

})();
</script>
</body>
</html>
"""

components.html(
    GAME_HTML.replace("__CONFIG__", json.dumps(DIFFICULTY[choice])),
    height=700,
    scrolling=False,
)

st.markdown(
    '<p class="tip">Click inside the game once so it receives your keyboard. '
    "Moving the mouse away or switching tabs pauses the race automatically.</p>",
    unsafe_allow_html=True,
)

with st.expander("Controls"):
    st.markdown(
        """
| Action | Keys |
|---|---|
| Start race / race again | **Enter** |
| Change car (garage) | **← / →** or **A / D** |
| Accelerate / brake | **W / ↑** and **S / ↓** |
| Steer | **A / ←** and **D / →** |
| Nitro | **Shift** or **Space** |
| Pause / resume | **Esc** or **P** |
| Back to garage | **M** (when paused or after a crash) |
| Sound on/off | **N** |

On phones and tablets, on-screen touch buttons appear automatically.
"""
    )

st.markdown("---")
st.markdown(
    """
### About the project

**Turbo Track 3D** is a browser-based racing game built with Python, Streamlit and Three.js.

- Complete closed circuit with asphalt, lane markings, kerbs, gravel, barriers, start/finish gantry and grandstand
- Garage home page with 5 cars, each with its own stats
- Lap timer, best lap, minimap, speedometer, nitro and health
- Traffic, collisions, close-call and overtake bonuses
- Three difficulty levels, keyboard and touch controls, engine and effect sounds

**Developer:** Lathesh B S
"""
)
st.caption("Turbo Track 3D | College Mini Project")
