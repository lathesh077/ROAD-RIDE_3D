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
