import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Turbo Track 3D",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #07111f, #101e32);
    color: white;
}
header[data-testid="stHeader"] {
    background: transparent;
}
.block-container {
    padding-top: 1rem;
    max-width: 1400px;
}
h1 {
    color: #00d9ff;
    text-align: center;
    font-weight: 900;
}
.subtitle {
    text-align: center;
    color: #a8bdd2;
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("# 🏎️ TURBO TRACK 3D")
st.markdown(
    '<p class="subtitle">3D Car Racing Simulator | College Project</p>',
    unsafe_allow_html=True
)

st.markdown("""
**Controls:** Arrow keys / WASD to drive · Shift for Nitro ·
Touch controls available on screen.
""")

game_html = r"""
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>

<style>
* { box-sizing: border-box; }

body {
    margin: 0;
    overflow: hidden;
    background: #07111f;
    font-family: Arial, sans-serif;
    color: white;
}

#game {
    width: 100%;
    height: 690px;
    position: relative;
    overflow: hidden;
    border: 2px solid #00d9ff;
    border-radius: 14px;
    background: #101b2a;
}

canvas {
    display: block;
}

#hud {
    position: absolute;
    top: 12px;
    left: 12px;
    right: 12px;
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
    pointer-events: none;
}

.panel {
    background: rgba(3, 12, 25, 0.85);
    border: 1px solid #00d9ff;
    border-radius: 9px;
    padding: 10px 14px;
    font-size: 14px;
    font-weight: bold;
}

#speed { color: #00eaff; font-size: 22px; }
#score { color: #ffe34c; font-size: 19px; }
#nitro { color: #36ffb2; }

#overlay {
    position: absolute;
    inset: 0;
    background: rgba(3, 10, 23, 0.87);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-direction: column;
    text-align: center;
    padding: 15px;
    z-index: 5;
}

#overlay h1 {
    color: #00d9ff;
    font-size: clamp(28px, 6vw, 48px);
    margin: 10px;
}

#overlay p {
    color: #c4d7e8;
    line-height: 1.7;
}

button {
    border: none;
    border-radius: 9px;
    padding: 13px 22px;
    margin: 6px;
    background: #00c9ed;
    color: #041321;
    font-weight: bold;
    font-size: 15px;
    cursor: pointer;
    touch-action: none;
}

button:active {
    transform: scale(0.94);
    background: #ffffff;
}

#controls {
    position: absolute;
    bottom: 15px;
    left: 12px;
    right: 12px;
    display: flex;
    justify-content: space-between;
    align-items: end;
    pointer-events: none;
}

.control-group {
    display: flex;
    gap: 8px;
    pointer-events: auto;
}

.control-group button {
    min-width: 58px;
    min-height: 53px;
    opacity: 0.88;
    margin: 0;
}

#nitroButton {
    background: #00a8ff;
    color: white;
}

#message {
    color: #ff7373;
    font-weight: bold;
}

@media (max-width: 550px) {
    #game { height: 650px; }
    .panel { padding: 7px; font-size: 11px; }
    #speed { font-size: 17px; }
    button { padding: 11px; font-size: 12px; }
}
</style>
</head>

<body>

<div id="game">

    <div id="hud">
        <div class="panel">
            SPEED<br><span id="speed">0 KM/H</span>
        </div>
        <div class="panel">
            SCORE<br><span id="score">0</span>
        </div>
        <div class="panel">
            NITRO<br><span id="nitro">100%</span>
        </div>
        <div class="panel">
            DISTANCE<br><span id="distance">0 M</span>
        </div>
    </div>

    <div id="overlay">
        <h1>🏁 TURBO TRACK 3D</h1>
        <p>
            ULTIMATE RACING EXPERIENCE<br>
            <br>
            W / ↑ : ACCELERATE<br>
            S / ↓ : BRAKE<br>
            A / ← : LEFT<br>
            D / → : RIGHT<br>
            SHIFT : NITRO
        </p>
        <button id="startButton">START RACE</button>
        <p id="message"></p>
    </div>

    <div id="controls">
        <div class="control-group">
            <button data-key="left">◀</button>
            <button data-key="right">▶</button>
        </div>

        <div class="control-group">
            <button data-key="brake">BRAKE</button>
            <button data-key="accelerate">GO</button>
            <button id="nitroButton" data-key="nitro">NITRO</button>
        </div>
    </div>

</div>

<script>
(() => {

const container = document.getElementById("game");

const speedText = document.getElementById("speed");
const scoreText = document.getElementById("score");
const nitroText = document.getElementById("nitro");
const distanceText = document.getElementById("distance");
const overlay = document.getElementById("overlay");
const message = document.getElementById("message");

let scene, camera, renderer;
let player, traffic = [];
let running = false;
let gameStarted = false;

let speed = 0;
let score = 0;
let distance = 0;
let nitro = 100;
let angle = 0;
let lane = 0;

const A = 43;
const B = 28;

const keys = {
    left: false,
    right: false,
    accelerate: false,
    brake: false,
    nitro: false
};

let audioContext = null;
let lastCrash = 0;

function sound(frequency, duration) {
    try {
        if (!audioContext) {
            audioContext = new (
                window.AudioContext ||
                window.webkitAudioContext
            )();
        }

        if (audioContext.state === "suspended") {
            audioContext.resume();
        }

        const oscillator = audioContext.createOscillator();
        const gain = audioContext.createGain();

        oscillator.frequency.value = frequency;
        oscillator.connect(gain);
        gain.connect(audioContext.destination);

        gain.gain.setValueAtTime(
            0.12, audioContext.currentTime
        );

        gain.gain.exponentialRampToValueAtTime(
            0.001,
            audioContext.currentTime + duration
        );

        oscillator.start();
        oscillator.stop(audioContext.currentTime + duration);

    } catch (e) {}
}

// -----------------------------
// INITIALIZE THREE.JS
// -----------------------------

function init() {

    scene = new THREE.Scene();
    scene.background = new THREE.Color(0x86c9ee);
    scene.fog = new THREE.Fog(0x86c9ee, 85, 190);

    camera = new THREE.PerspectiveCamera(
        65,
        container.clientWidth / container.clientHeight,
        0.1,
        300
    );

    renderer = new THREE.WebGLRenderer({
        antialias: false,
        powerPreference: "low-power"
    });

    renderer.setPixelRatio(
        Math.min(window.devicePixelRatio || 1, 1.5)
    );

    renderer.setSize(
        container.clientWidth,
        container.clientHeight
    );

    container.insertBefore(
        renderer.domElement,
        container.firstChild
    );

    const ambient = new THREE.HemisphereLight(
        0xffffff, 0x40552a, 1.5
    );

    scene.add(ambient);

    const sunlight = new THREE.DirectionalLight(
        0xffffff, 1.2
    );

    sunlight.position.set(20, 45, 20);
    scene.add(sunlight);

    // Grass
    const grass = new THREE.Mesh(
        new THREE.PlaneGeometry(220, 180),
        new THREE.MeshLambertMaterial({
            color: 0x277b36
        })
    );

    grass.rotation.x = -Math.PI / 2;
    grass.position.y = -0.15;
    scene.add(grass);

    // Track
    const road = new THREE.Mesh(
        new THREE.TorusGeometry(A, 6, 6, 120),
        new THREE.MeshLambertMaterial({
            color: 0x292d35
        })
    );

    road.rotation.x = Math.PI / 2;
    road.scale.set(1, B / A, 1);
    scene.add(road);

    // Road center marking
    const marking = new THREE.Mesh(
        new THREE.TorusGeometry(A, 0.11, 3, 120),
        new THREE.MeshBasicMaterial({
            color: 0xffffff
        })
    );

    marking.rotation.x = Math.PI / 2;
    marking.scale.set(1, B / A, 1);
    marking.position.y = 6.12;
    scene.add(marking);

    // Track barriers
    for (let i = 0; i < 100; i++) {

        const t = i * Math.PI * 2 / 100;

        for (const side of [-1, 1]) {

            const x = (A + side * 7) * Math.cos(t);
            const z = (B + side * 7) * Math.sin(t);

            const barrier = new THREE.Mesh(
                new THREE.BoxGeometry(2.4, 0.9, 0.8),
                new THREE.MeshLambertMaterial({
                    color: i % 2 ? 0xffffff : 0xe33b32
                })
            );

            barrier.position.set(x, 6.4, z);
            barrier.rotation.y = Math.atan2(
                -A * Math.sin(t),
                B * Math.cos(t)
            );

            scene.add(barrier);
        }
    }

    // Decorative trees
    for (let i = 0; i < 36; i++) {

        const t = i * Math.PI * 2 / 36;

        const x = 60 * Math.cos(t);
        const z = 42 * Math.sin(t);

        const trunk = new THREE.Mesh(
            new THREE.CylinderGeometry(0.35, 0.5, 3, 6),
            new THREE.MeshLambertMaterial({
                color: 0x704326
            })
        );

        trunk.position.set(x, 1.5, z);
        scene.add(trunk);

        const leaves = new THREE.Mesh(
            new THREE.ConeGeometry(2.1, 4, 7),
            new THREE.MeshLambertMaterial({
                color: 0x126b2b
            })
        );

        leaves.position.set(x, 4.5, z);
        scene.add(leaves);
    }

    // Player car
    player = createCar(0xd91f32);
    scene.add(player);

    // Place the player car on the track before the first race starts
    placeCar(player, angle, lane);

    // Traffic
    const colors = [
        0x1768d4, 0xf2c52b,
        0x22a05a, 0x9b42b8,
        0xef7b21, 0xeeeeee
    ];

    for (let i = 0; i < 6; i++) {

        const car = createCar(colors[i]);

        car.userData.angle = 0.7 + i * 0.9;
        car.userData.lane =
            [-3, 0, 3][i % 3];

        car.userData.speed = 0.35 + Math.random() * 0.3;

        traffic.push(car);
        scene.add(car);
    }

    updateCamera();

    window.addEventListener("resize", resize);
    animate();
}

// -----------------------------
// CAR MODEL
// -----------------------------

function createCar(color) {

    const group = new THREE.Group();

    const body = new THREE.Mesh(
        new THREE.BoxGeometry(2.2, 0.8, 4),
        new THREE.MeshLambertMaterial({ color })
    );

    body.position.y = 0.75;
    group.add(body);

    const cabin = new THREE.Mesh(
        new THREE.BoxGeometry(1.55, 0.85, 1.9),
        new THREE.MeshLambertMaterial({
            color: 0x152e43
        })
    );

    cabin.position.set(0, 1.35, -0.15);
    group.add(cabin);

    const windshield = new THREE.Mesh(
        new THREE.BoxGeometry(1.4, 0.55, 0.08),
        new THREE.MeshBasicMaterial({
            color: 0x7dd9f7
        })
    );

    windshield.position.set(0, 1.4, 0.82);
    group.add(windshield);

    // Wheels
    for (const x of [-1.1, 1.1]) {
        for (const z of [-1.3, 1.3]) {

            const wheel = new THREE.Mesh(
                new THREE.BoxGeometry(0.38, 0.65, 0.85),
                new THREE.MeshLambertMaterial({
                    color: 0x151515
                })
            );

            wheel.position.set(x, 0.48, z);
            group.add(wheel);
        }
    }

    // Headlights
    for (const x of [-0.7, 0.7]) {

        const light = new THREE.Mesh(
            new THREE.BoxGeometry(0.45, 0.2, 0.08),
            new THREE.MeshBasicMaterial({
                color: 0xffffbb
            })
        );

        light.position.set(x, 0.9, 2.03);
        group.add(light);
    }

    return group;
}

// -----------------------------
// TRACK POSITION
// -----------------------------

function getPoint(t, offset) {

    const x = A * Math.cos(t);
    const z = B * Math.sin(t);

    let nx = Math.cos(t) / A;
    let nz = Math.sin(t) / B;

    const length = Math.sqrt(nx * nx + nz * nz);

    nx /= length;
    nz /= length;

    return {
        x: x + nx * offset,
        z: z + nz * offset,
        dx: -A * Math.sin(t),
        dz: B * Math.cos(t)
    };
}

function placeCar(car, t, offset) {

    const p = getPoint(t, offset);

    car.position.set(p.x, 5.85, p.z);

    car.rotation.y = Math.atan2(
        p.dx, p.dz
    );
}

// -----------------------------
// CAMERA
// -----------------------------

function updateCamera() {

    const p = getPoint(angle, lane);

    const tangentLength = Math.sqrt(
        p.dx * p.dx + p.dz * p.dz
    );

    const tx = p.dx / tangentLength;
    const tz = p.dz / tangentLength;

    camera.position.set(
        p.x - tx * 15,
        15,
        p.z - tz * 15
    );

    camera.lookAt(p.x, 6.85, p.z);
}

// -----------------------------
// GAME START
// -----------------------------

function startGame() {

    speed = 35;
    score = 0;
    distance = 0;
    nitro = 100;
    angle = 0;
    lane = 0;

    traffic.forEach((car, i) => {

        car.userData.angle = 0.7 + i * 0.9;
        car.userData.lane = [-3, 0, 3][i % 3];
    });

    Object.keys(keys).forEach(k => keys[k] = false);

    running = true;
    gameStarted = true;

    // Reset the player's position on the track
    placeCar(player, angle, lane);

    overlay.style.display = "none";

    sound(650, 0.2);
    updateCamera();
}

// -----------------------------
// GAME OVER
// -----------------------------

function gameOver() {

    if (!running) return;

    running = false;

    sound(110, 0.5);

    message.innerHTML =
        "FINAL SCORE: " + Math.floor(score) +
        "<br> DISTANCE: " + Math.floor(distance) + " M";

    overlay.querySelector("h1").innerText = "RACE OVER";

    overlay.querySelector("p").innerHTML =
        "Your race has ended!<br>Try again and beat your score.";

    document.getElementById("startButton").innerText =
        "RESTART RACE";

    overlay.style.display = "flex";
}

// -----------------------------
// GAME LOOP
// -----------------------------

let lastTime = 0;
let lastNitroSound = 0;

function animate(time = 0) {

    requestAnimationFrame(animate);

    const dt = Math.min(
        (time - lastTime) / 1000 || 0,
        0.05
    );

    lastTime = time;

    if (running) {

        // Steering
        if (keys.left) lane -= 7 * dt;
        if (keys.right) lane += 7 * dt;

        lane = Math.max(-5.1, Math.min(5.1, lane));

        // Acceleration
        if (keys.accelerate) {
            speed += 28 * dt;
        } else {
            speed -= 4 * dt;
        }

        // Braking
        if (keys.brake) speed -= 45 * dt;

        // Nitro
        const usingNitro = keys.nitro && nitro > 0;

        if (usingNitro) {

            speed += 42 * dt;
            nitro -= 25 * dt;

            if (time - lastNitroSound > 600) {
                sound(850, 0.12);
                lastNitroSound = time;
            }

        } else {

            nitro = Math.min(100, nitro + 7 * dt);
        }

        speed = Math.max(
            0,
            Math.min(usingNitro ? 115 : 75, speed)
        );

        // Movement
        angle += speed * dt * 0.0035;
        angle %= Math.PI * 2;

        distance += speed * dt * 0.45;
        score += speed * dt * 1.8;

        placeCar(player, angle, lane);

        // Traffic movement
        for (const car of traffic) {

            car.userData.angle +=
                car.userData.speed * dt * (speed / 55);

            car.userData.angle %= Math.PI * 2;

            placeCar(
                car,
                car.userData.angle,
                car.userData.lane
            );

            let difference = Math.abs(
                car.userData.angle - angle
            );

            difference = Math.min(
                difference,
                Math.PI * 2 - difference
            );

            const trackDistance = difference * 35;
            const laneDifference = Math.abs(
                car.userData.lane - lane
            );

            if (
                trackDistance < 3.8 &&
                laneDifference < 2.4
            ) {
                gameOver();
                break;
            }
        }

        updateCamera();

        // HUD
        speedText.innerText =
            Math.floor(speed * 2.2) + " KM/H";

        scoreText.innerText =
            Math.floor(score);

        nitroText.innerText =
            Math.floor(nitro) + "%";

        distanceText.innerText =
            Math.floor(distance) + " M";
    }

    renderer.render(scene, camera);
}

// -----------------------------
// KEYBOARD
// -----------------------------

window.addEventListener("keydown", e => {

    const map = {
        ArrowLeft: "left",
        ArrowRight: "right",
        ArrowUp: "accelerate",
        ArrowDown: "brake",
        KeyA: "left",
        KeyD: "right",
        KeyW: "accelerate",
        KeyS: "brake",
        ShiftLeft: "nitro",
        ShiftRight: "nitro"
    };

    const key = map[e.code];

    if (key) {
        e.preventDefault();
        keys[key] = true;
    }
});

window.addEventListener("keyup", e => {

    const map = {
        ArrowLeft: "left",
        ArrowRight: "right",
        ArrowUp: "accelerate",
        ArrowDown: "brake",
        KeyA: "left",
        KeyD: "right",
        KeyW: "accelerate",
        KeyS: "brake",
        ShiftLeft: "nitro",
        ShiftRight: "nitro"
    };

    if (map[e.code]) {
        keys[map[e.code]] = false;
    }
});

// -----------------------------
// TOUCH CONTROLS
// -----------------------------

document.querySelectorAll("[data-key]").forEach(button => {

    const key = button.dataset.key;

    button.addEventListener("pointerdown", e => {
        e.preventDefault();
        keys[key] = true;
        button.setPointerCapture(e.pointerId);
    });

    button.addEventListener("pointerup", () => {
        keys[key] = false;
    });

    button.addEventListener("pointercancel", () => {
        keys[key] = false;
    });

    button.addEventListener("lostpointercapture", () => {
        keys[key] = false;
    });
});

document.getElementById("startButton")
    .addEventListener("click", startGame);

// -----------------------------
// RESIZE
// -----------------------------

function resize() {

    if (!renderer) return;

    camera.aspect =
        container.clientWidth / container.clientHeight;

    camera.updateProjectionMatrix();

    renderer.setSize(
        container.clientWidth,
        container.clientHeight
    );
}

try {
    init();
} catch (error) {
    message.innerText =
        "Unable to load 3D game. Please check your browser and internet connection.";
    console.error(error);
}

})();
</script>

</body>
</html>
"""

components.html(
    game_html,
    height=710,
    scrolling=False
)

st.markdown("---")

st.markdown("""
### 🏁 About the Project

**Turbo Track 3D** is a browser-based car racing simulator
developed using Python, Streamlit and Three.js.

**Features**
- 3D racing environment
- Player and traffic cars
- Keyboard and touch controls
- Speedometer and score system
- Nitro boost
- Sound effects
- Collision detection
- Restart system

**Developer:** Luckish
""")

st.caption("Turbo Track 3D | College Mini Project")
