#!/usr/bin/env python3
"""
《口袋公路》纯代码 Three.js 3D 微缩自驾视频生成器与出片工具 CLI (pocket-highway-3d-video)
Pure Python 3 stdlib · Zero third-party dependencies · Supports --json everywhere.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

SCENE_PRESETS: list[dict[str, Any]] = [
    {
        "id": "maple-forest",
        "name": "枫林小径",
        "slot_default": "00:00–00:10",
        "sky_fog": "#DFC191",
        "fog_density": 0.026,
        "road_color": "#B57C47",
        "ground_color": "#9E7847",
        "sun_color": "#FFD494",
        "sun_intensity": 1.35,
        "ambient_color": "#B38A62",
        "particle_type": "autumn_leaves",
        "particle_color": "#D94E28",
        "props": ["低多边形红橙枫树", "木栅栏", "红顶白点蘑菇", "暖黄窗格尖顶木屋"],
    },
    {
        "id": "snow-cabin",
        "name": "初雪木屋",
        "slot_default": "00:10–00:20",
        "sky_fog": "#DCE3F2",
        "fog_density": 0.024,
        "road_color": "#C7D2E6",
        "ground_color": "#E8EEF8",
        "sun_color": "#EEF4FF",
        "sun_intensity": 1.45,
        "ambient_color": "#8E9EC2",
        "particle_type": "snowflakes",
        "particle_color": "#FFFFFF",
        "props": ["积雪尖顶木屋（暖黄发光窗+柴火堆）", "覆雪松树", "十字木路牌", "红果细枝"],
    },
    {
        "id": "windmill-meadow",
        "name": "风车花田",
        "slot_default": "00:20–00:30",
        "sky_fog": "#EAE7BF",
        "fog_density": 0.022,
        "road_color": "#C7A371",
        "ground_color": "#85A85C",
        "sun_color": "#FFF3C4",
        "sun_intensity": 1.5,
        "ambient_color": "#9AB07A",
        "particle_type": "flower_petals",
        "particle_color": "#F79AC0",
        "props": ["远景旋转木风车", "紫/粉/黄高矮野花带", "低多边形绿灌木", "田园木栅栏"],
    },
    {
        "id": "jiangnan-rain",
        "name": "雨后江南",
        "slot_default": "拓展站 #04",
        "sky_fog": "#BFD0D4",
        "fog_density": 0.030,
        "road_color": "#6F787A",
        "ground_color": "#5C786C",
        "sun_color": "#D5E8EC",
        "sun_intensity": 1.05,
        "ambient_color": "#789299",
        "particle_type": "fine_rain",
        "particle_color": "#E0F2F7",
        "props": ["白墙黛瓦马头墙", "石拱小桥", "垂柳", "屋檐暖红灯笼"],
    },
    {
        "id": "iceland-sunset",
        "name": "冰岛日落公路",
        "slot_default": "拓展站 #05",
        "sky_fog": "#E8A682",
        "fog_density": 0.021,
        "road_color": "#464952",
        "ground_color": "#6F7A59",
        "sun_color": "#FF9457",
        "sun_intensity": 1.6,
        "ambient_color": "#8F6B7A",
        "particle_type": "golden_dust",
        "particle_color": "#FFD79A",
        "props": ["黑砂火山岩", "绿苔丘陵", "孤立红顶小白教堂", "公路里程桩"],
    },
]

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width,initial-scale=1.0" />
<title>口袋公路 · 3D 微缩自驾片场（Three.js + 确定性逐帧引擎）</title>
<style>
  :root { --bg: #F6F3EA; --ink: #1F352B; --muted: #6C766E; --accent: #C94A29; --card: #FFFFFF; }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: "PingFang SC","Inter",system-ui,sans-serif; background: var(--bg); color: var(--ink); display: flex; justify-content: center; padding: 18px; }
  .app { width: 100%; max-width: 760px; }
  .header { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 12px; }
  .header h1 { margin: 0; font-size: 26px; letter-spacing: 1px; }
  .header span { font-size: 13px; color: var(--accent); font-weight: 700; }
  .main { display: grid; grid-template-columns: 1fr 168px; gap: 14px; align-items: start; }
  .stage-wrap { position: relative; aspect-ratio: 9/16; max-height: 76vh; width: 100%; border-radius: 18px; overflow: hidden; box-shadow: 0 14px 36px rgba(31,53,43,.14); background: #222; }
  #stage { width: 100%; height: 100%; display: block; }
  /* Tilt-shift miniature soft blur top/bottom */
  .tilt-mask { pointer-events: none; position: absolute; inset: 0;
    background: linear-gradient(to bottom, rgba(255,248,236,.18) 0%, transparent 18%, transparent 82%, rgba(20,16,12,.22) 100%); }
  .hud-bottom { position: absolute; left: 12px; right: 12px; bottom: 12px; display: flex; align-items: center; gap: 10px; background: rgba(20,24,22,.46); backdrop-filter: blur(8px); padding: 8px 12px; border-radius: 999px; color: #fff; font-size: 12px; }
  .hud-bottom button { background: none; border: none; color: #fff; cursor: pointer; font-weight: 700; font-size: 14px; }
  .hud-bottom input[type=range] { flex: 1; accent-color: #fff; }
  .sidebar { display: flex; flex-direction: column; gap: 10px; }
  .row-toggle { display: flex; justify-content: space-between; align-items: center; font-size: 13px; font-weight: 600; padding: 6px 2px; }
  .scene-btn { border: 2px solid transparent; border-radius: 12px; background: var(--card); padding: 10px; text-align: left; cursor: pointer; transition: .18s; box-shadow: 0 4px 12px rgba(0,0,0,.05); }
  .scene-btn.active { border-color: var(--accent); background: #FFF8F4; }
  .scene-btn strong { display: block; font-size: 14px; margin-bottom: 4px; }
  .scene-btn small { color: var(--muted); font-size: 11px; }
  .swatch { display: flex; gap: 4px; margin-top: 6px; }
  .swatch i { width: 16px; height: 8px; border-radius: 3px; display: inline-block; }
  .controls { margin-top: 14px; display: grid; grid-template-columns: 1fr 1fr; gap: 14px; background: var(--card); padding: 14px 16px; border-radius: 14px; box-shadow: 0 4px 16px rgba(0,0,0,.04); }
  .ctrl label { display: flex; justify-content: space-between; font-size: 13px; font-weight: 600; margin-bottom: 6px; }
  .ctrl input { width: 100%; accent-color: var(--ink); }
  .actions { margin-top: 12px; display: grid; grid-template-columns: 2fr 1fr; gap: 10px; }
  .btn-primary { background: var(--ink); color: #fff; border: none; border-radius: 12px; padding: 13px; font-size: 14px; font-weight: 700; cursor: pointer; }
  .btn-secondary { background: var(--card); color: var(--ink); border: 1.5px solid #D3DBD4; border-radius: 12px; padding: 13px; font-size: 14px; font-weight: 600; cursor: pointer; }
  body.capture-mode { padding: 0; background: #000; }
  body.capture-mode .header, body.capture-mode .sidebar, body.capture-mode .controls, body.capture-mode .actions, body.capture-mode .hud-bottom { display: none !important; }
  body.capture-mode .app, body.capture-mode .main { max-width: none; display: block; margin: 0; padding: 0; }
  body.capture-mode .stage-wrap { width: 100vw; height: 100vh; max-height: none; border-radius: 0; aspect-ratio: auto; }
</style>
</head>
<body>
<div class="app">
  <div class="header">
    <h1>口袋公路 <small style="font-size:13px;color:#6C766E;font-weight:500;">灵感 +1</small></h1>
    <span>Three.js 零模型 3D 出片</span>
  </div>
  <div class="main">
    <div class="stage-wrap">
      <canvas id="stage"></canvas>
      <div class="tilt-mask"></div>
      <div class="hud-bottom">
        <button id="playBtn">⏸</button>
        <input id="timeSlider" type="range" min="0" max="30" step="0.04" value="0" />
        <span id="timeLabel">00:00 / 00:30</span>
      </div>
    </div>
    <div class="sidebar">
      <div class="row-toggle"><span>三站连播 (10s/站)</span><input id="autoSwitch" type="checkbox" checked /></div>
      <div id="sceneList"></div>
    </div>
  </div>
  <div class="controls">
    <div class="ctrl"><label><span>光照强度</span><span id="lightVal">100%</span></label><input id="lightSlider" type="range" min="40" max="150" value="100" /></div>
    <div class="ctrl"><label><span>跟拍距离</span><span id="distVal">100%</span></label><input id="distSlider" type="range" min="70" max="140" value="100" /></div>
  </div>
  <div class="actions">
    <button class="btn-primary" id="hintExport">导出 30 秒短片（Playwright + FFmpeg 720 帧）</button>
    <button class="btn-secondary" id="snapBtn">保存画面 PNG</button>
  </div>
</div>

<script type="module">
import * as THREE from 'https://unpkg.com/three@0.169.0/build/three.module.js';

const DURATION = 30.0;
const PRESETS = __PRESETS_JSON__;
const params = new URLSearchParams(location.search);
let captureMode = params.get('capture') === '1';
if (captureMode) document.body.classList.add('capture-mode');

// Deterministic PRNG (Mulberry32) so Playwright frames are 100% reproducible
function mulberry32(a) {
  return function() {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

const canvas = document.getElementById('stage');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(36, 9 / 16, 0.1, 140);

const hemiLight = new THREE.HemisphereLight(0xfff5e4, 0x6c6558, 0.85);
scene.add(hemiLight);
const sunLight = new THREE.DirectionalLight(0xffd494, 1.4);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.near = 1;
sunLight.shadow.camera.far = 70;
const sc = 22;
sunLight.shadow.camera.left = -sc; sunLight.shadow.camera.right = sc;
sunLight.shadow.camera.top = sc; sunLight.shadow.camera.bottom = -sc;
scene.add(sunLight);
scene.add(sunLight.target);

// 1. Mathematical closed winding road curve
const curvePts = [];
const RADIUS = 36;
for (let i = 0; i < 24; i++) {
  const ang = (i / 24) * Math.PI * 2;
  const r = RADIUS + Math.sin(ang * 3) * 4.5 + Math.cos(ang * 2) * 2.5;
  curvePts.push(new THREE.Vector3(Math.cos(ang) * r, 0, Math.sin(ang) * r));
}
const roadCurve = new THREE.CatmullRomCurve3(curvePts, true, 'catmullrom', 0.5);

// Ground + Ribbon road
const groundMat = new THREE.MeshStandardMaterial({ color: 0x9e7847, roughness: 0.95 });
const ground = new THREE.Mesh(new THREE.CircleGeometry(130, 64), groundMat);
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
scene.add(ground);

const roadMat = new THREE.MeshStandardMaterial({ color: 0xb57c47, roughness: 0.92 });
const roadSegs = 240, roadHalfW = 2.15;
const roadPos = [], roadIdx = [];
for (let i = 0; i <= roadSegs; i++) {
  const u = (i % roadSegs) / roadSegs;
  const p = roadCurve.getPointAt(u);
  const tang = roadCurve.getTangentAt(u).normalize();
  const side = new THREE.Vector3(-tang.z, 0, tang.x);
  const l = p.clone().addScaledVector(side, -roadHalfW);
  const r = p.clone().addScaledVector(side, roadHalfW);
  roadPos.push(l.x, 0.03, l.z, r.x, 0.03, r.z);
  if (i < roadSegs) {
    const a = i * 2, b = a + 1, c = a + 2, d = a + 3;
    roadIdx.push(a, c, b, b, c, d);
  }
}
const roadGeo = new THREE.BufferGeometry();
roadGeo.setAttribute('position', new THREE.Float32BufferAttribute(roadPos, 3));
roadGeo.setIndex(roadIdx);
roadGeo.computeVertexNormals();
const roadMesh = new THREE.Mesh(roadGeo, roadMat);
roadMesh.receiveShadow = true;
scene.add(roadMesh);

// 2. Procedural Miniature Vintage Camper Van (with roof suitcase + dual leather straps!)
const carGroup = new THREE.Group();
const bodyLower = new THREE.Mesh(new THREE.BoxGeometry(1.45, 0.62, 2.55), new THREE.MeshStandardMaterial({ color: 0xc94a29, roughness: 0.68 }));
bodyLower.position.y = 0.56; bodyLower.castShadow = true; carGroup.add(bodyLower);
const bodyUpper = new THREE.Mesh(new THREE.BoxGeometry(1.38, 0.55, 2.38), new THREE.MeshStandardMaterial({ color: 0xf2e9d8, roughness: 0.72 }));
bodyUpper.position.y = 1.12; bodyUpper.castShadow = true; carGroup.add(bodyUpper);
const glassRear = new THREE.Mesh(new THREE.BoxGeometry(1.12, 0.34, 0.06), new THREE.MeshStandardMaterial({ color: 0x2c3a47, roughness: 0.25, metalness: 0.3 }));
glassRear.position.set(0, 1.12, -1.2); carGroup.add(glassRear);
const bumper = new THREE.Mesh(new THREE.BoxGeometry(1.52, 0.14, 0.18), new THREE.MeshStandardMaterial({ color: 0xd9dde0, metalness: 0.5, roughness: 0.4 }));
bumper.position.set(0, 0.32, -1.32); carGroup.add(bumper);
const plate = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.14, 0.04), new THREE.MeshStandardMaterial({ color: 0xe6be53, roughness: 0.5 }));
plate.position.set(0, 0.47, -1.29); carGroup.add(plate);
[-0.54, 0.54].forEach(x => {
  const tl = new THREE.Mesh(new THREE.SphereGeometry(0.085, 10, 10), new THREE.MeshStandardMaterial({ color: 0xff3b2f, emissive: 0xff2a1f, emissiveIntensity: 1.4 }));
  tl.position.set(x, 0.52, -1.29); carGroup.add(tl);
});
// Roof rack + turquoise suitcase + rolled blanket + DUAL LEATHER STRAPS
const rack = new THREE.Mesh(new THREE.BoxGeometry(1.18, 0.06, 1.55), new THREE.MeshStandardMaterial({ color: 0x4b4238, roughness: 0.6 }));
rack.position.set(0, 1.43, -0.05); carGroup.add(rack);
const suitcase = new THREE.Mesh(new THREE.BoxGeometry(0.92, 0.28, 0.72), new THREE.MeshStandardMaterial({ color: 0x2f8f83, roughness: 0.65 }));
suitcase.position.set(0, 1.59, -0.22); suitcase.castShadow = true; carGroup.add(suitcase);
const blanket = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.88, 12), new THREE.MeshStandardMaterial({ color: 0xd99b4e, roughness: 0.85 }));
blanket.rotation.z = Math.PI / 2; blanket.position.set(0, 1.57, 0.36); blanket.castShadow = true; carGroup.add(blanket);
[-0.24, 0.24].forEach(x => {
  const strap = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.31, 0.76), new THREE.MeshStandardMaterial({ color: 0x5c3a21, roughness: 0.75 }));
  strap.position.set(x, 1.595, -0.22); carGroup.add(strap);
});
const wheels = [];
[[-0.72, -0.82], [0.72, -0.82], [-0.72, 0.82], [0.72, 0.82]].forEach(([x, z]) => {
  const w = new THREE.Mesh(new THREE.CylinderGeometry(0.27, 0.27, 0.2, 14), new THREE.MeshStandardMaterial({ color: 0x242426, roughness: 0.85 }));
  w.rotation.z = Math.PI / 2; w.position.set(x, 0.27, z); w.castShadow = true;
  carGroup.add(w); wheels.push(w);
});
scene.add(carGroup);

// 3. Roadside procedural props per theme group
const themeGroups = { 'maple-forest': new THREE.Group(), 'snow-cabin': new THREE.Group(), 'windmill-meadow': new THREE.Group() };
Object.values(themeGroups).forEach(g => scene.add(g));
const windmills = [];

function makeCabin(snowRoof) {
  const g = new THREE.Group();
  const base = new THREE.Mesh(new THREE.BoxGeometry(2.8, 1.8, 3.2), new THREE.MeshStandardMaterial({ color: 0x6f4a32, roughness: 0.9 }));
  base.position.y = 0.9; base.castShadow = true; base.receiveShadow = true; g.add(base);
  const roof = new THREE.Mesh(new THREE.ConeGeometry(2.6, 2.3, 4), new THREE.MeshStandardMaterial({ color: snowRoof ? 0xf2f6fc : 0x543423, roughness: 0.88 }));
  roof.position.y = 2.8; roof.rotation.y = Math.PI / 4; roof.castShadow = true; g.add(roof);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.7), new THREE.MeshStandardMaterial({ color: 0xffe082, emissive: 0xffca4b, emissiveIntensity: 1.6 }));
  win.position.set(0, 1.15, 1.62); g.add(win);
  return g;
}

function makeWindmill() {
  const g = new THREE.Group();
  const tower = new THREE.Mesh(new THREE.CylinderGeometry(0.7, 1.35, 6.2, 8), new THREE.MeshStandardMaterial({ color: 0xd4be9b, roughness: 0.9 }));
  tower.position.y = 3.1; tower.castShadow = true; g.add(tower);
  const cap = new THREE.Mesh(new THREE.ConeGeometry(0.95, 1.2, 8), new THREE.MeshStandardMaterial({ color: 0x7a4f34, roughness: 0.85 }));
  cap.position.y = 6.7; g.add(cap);
  const hub = new THREE.Group(); hub.position.set(0, 5.6, 0.88);
  for (let i = 0; i < 4; i++) {
    const blade = new THREE.Mesh(new THREE.BoxGeometry(0.45, 3.2, 0.08), new THREE.MeshStandardMaterial({ color: 0x9b744e, roughness: 0.85 }));
    blade.position.y = 1.6;
    const arm = new THREE.Group(); arm.rotation.z = (i * Math.PI) / 2; arm.add(blade); hub.add(arm);
  }
  g.add(hub); windmills.push(hub);
  return g;
}

const rng = mulberry32(20270102);
for (let i = 0; i < 96; i++) {
  const u = i / 96;
  const p = roadCurve.getPointAt(u);
  const tang = roadCurve.getTangentAt(u).normalize();
  const side = new THREE.Vector3(-tang.z, 0, tang.x);
  const dir = (i % 2 === 0 ? 1 : -1);
  const dist = roadHalfW + 1.8 + rng() * 6.5;
  const pos = p.clone().addScaledVector(side, dir * dist);

  // Maple tree
  const mt = new THREE.Group();
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.24, 1.7, 6), new THREE.MeshStandardMaterial({ color: 0x5c3c28, roughness: 0.9 }));
  trunk.position.y = 0.85; trunk.castShadow = true; mt.add(trunk);
  const leafColor = [0xc94a29, 0xd97a2b, 0x9e3222, 0x6f7f38][i % 4];
  const crown = new THREE.Mesh(new THREE.DodecahedronGeometry(1.25 + rng() * 0.55, 0), new THREE.MeshStandardMaterial({ color: leafColor, roughness: 0.85 }));
  crown.position.y = 2.3; crown.castShadow = true; mt.add(crown);
  mt.position.copy(pos); themeGroups['maple-forest'].add(mt);

  // Snow pine
  const sp = new THREE.Group();
  const st = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.22, 1.2, 6), new THREE.MeshStandardMaterial({ color: 0x4b392c }));
  st.position.y = 0.6; sp.add(st);
  const cone = new THREE.Mesh(new THREE.ConeGeometry(1.15, 3.2 + rng() * 1.4, 7), new THREE.MeshStandardMaterial({ color: i % 3 === 0 ? 0xeef3fa : 0x5d7280, roughness: 0.9 }));
  cone.position.y = 2.6; cone.castShadow = true; sp.add(cone);
  sp.position.copy(pos); themeGroups['snow-cabin'].add(sp);

  // Flowers / bushes for windmill meadow
  const fl = new THREE.Mesh(new THREE.DodecahedronGeometry(0.32 + rng() * 0.25, 0), new THREE.MeshStandardMaterial({ color: [0x9c6ade, 0xf279a6, 0xf5c842, 0x62a84f][i % 4], roughness: 0.85 }));
  fl.position.set(pos.x, 0.32, pos.z); fl.castShadow = true; themeGroups['windmill-meadow'].add(fl);

  if (i % 16 === 4) {
    const c1 = makeCabin(false); c1.position.copy(p.clone().addScaledVector(side, dir * (roadHalfW + 4.8))); c1.lookAt(p); themeGroups['maple-forest'].add(c1);
    const c2 = makeCabin(true); c2.position.copy(p.clone().addScaledVector(side, dir * (roadHalfW + 4.8))); c2.lookAt(p); themeGroups['snow-cabin'].add(c2);
    const wm = makeWindmill(); wm.position.copy(p.clone().addScaledVector(side, dir * (roadHalfW + 7.5))); wm.lookAt(p); themeGroups['windmill-meadow'].add(wm);
  }
}

// Falling ambient particles
const PCOUNT = 260;
const pBase = new Float32Array(PCOUNT * 3);
for (let i = 0; i < PCOUNT; i++) {
  pBase[i * 3] = (rng() - 0.5) * 28;
  pBase[i * 3 + 1] = rng() * 14;
  pBase[i * 3 + 2] = (rng() - 0.5) * 28;
}
const pGeo = new THREE.BufferGeometry();
pGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pBase), 3));
const pMat = new THREE.PointsMaterial({ color: 0xd94e28, size: 0.16, transparent: true, opacity: 0.88 });
const particles = new THREE.Points(pGeo, pMat);
scene.add(particles);

// State & UI
let activeThemeIdx = 0;
let autoSwitch = true;
let lightScale = 1.0;
let distScale = 1.0;
let playing = !captureMode;
let simTime = 0;

function applyTheme(idx) {
  activeThemeIdx = idx % 3;
  const p = PRESETS[activeThemeIdx];
  scene.background = new THREE.Color(p.sky_fog);
  scene.fog = new THREE.FogExp2(p.sky_fog, p.fog_density);
  roadMat.color.set(p.road_color);
  groundMat.color.set(p.ground_color);
  sunLight.color.set(p.sun_color);
  sunLight.intensity = p.sun_intensity * lightScale;
  hemiLight.groundColor.set(p.ambient_color);
  pMat.color.set(p.particle_color);
  Object.entries(themeGroups).forEach(([k, g]) => { g.visible = (k === p.id); });
  document.querySelectorAll('.scene-btn').forEach((b, i) => b.classList.toggle('active', i === activeThemeIdx));
}

function updateWorldAtTime(t) {
  const clamped = ((t % DURATION) + DURATION) % DURATION;
  if (autoSwitch) {
    const idx = Math.min(2, Math.floor(clamped / 10.0));
    if (idx !== activeThemeIdx) applyTheme(idx);
  }
  const u = (clamped / DURATION) % 1.0;
  const pos = roadCurve.getPointAt(u);
  const next = roadCurve.getPointAt((u + 0.004) % 1.0);
  const tang = next.clone().sub(pos).normalize();

  carGroup.position.set(pos.x, Math.abs(Math.sin(clamped * 14)) * 0.025, pos.z);
  carGroup.lookAt(pos.x + tang.x, carGroup.position.y, pos.z + tang.z);
  wheels.forEach(w => { w.rotation.x = clamped * 10; });
  windmills.forEach(h => { h.rotation.z = -clamped * 0.9; });

  // Follow-camera (miniature high-angle chase)
  const camOffset = tang.clone().multiplyScalar(-8.2 * distScale).add(new THREE.Vector3(0, 6.1 * distScale, 0));
  camera.position.copy(pos).add(camOffset);
  camera.lookAt(pos.clone().addScaledVector(tang, 3.2));

  sunLight.position.set(pos.x + 14, 18, pos.z + 10);
  sunLight.target.position.copy(pos);

  // Deterministic particles orbiting car
  const arr = pGeo.attributes.position.array;
  for (let i = 0; i < PCOUNT; i++) {
    arr[i * 3] = pos.x + pBase[i * 3] + Math.sin(clamped * 1.4 + i) * 0.6;
    arr[i * 3 + 1] = ((pBase[i * 3 + 1] - clamped * 1.35) % 14 + 14) % 14;
    arr[i * 3 + 2] = pos.z + pBase[i * 3 + 2] + Math.cos(clamped * 1.1 + i) * 0.6;
  }
  pGeo.attributes.position.needsUpdate = true;

  if (!captureMode) {
    document.getElementById('timeSlider').value = clamped.toFixed(2);
    document.getElementById('timeLabel').textContent = `00:${String(Math.floor(clamped)).padStart(2,'0')} / 00:30`;
  }
}

function resize() {
  const rect = canvas.parentElement.getBoundingClientRect();
  const w = Math.max(1, Math.floor(rect.width)), h = Math.max(1, Math.floor(rect.height));
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);

// Build sidebar scene buttons (first 3 core stops)
const listEl = document.getElementById('sceneList');
PRESETS.slice(0, 3).forEach((p, idx) => {
  const btn = document.createElement('button');
  btn.className = 'scene-btn' + (idx === 0 ? ' active' : '');
  btn.innerHTML = `<strong>${p.name}</strong><small>${p.slot_default}</small><div class="swatch"><i style="background:${p.sky_fog}"></i><i style="background:${p.road_color}"></i><i style="background:${p.particle_color}"></i></div>`;
  btn.onclick = () => { autoSwitch = false; document.getElementById('autoSwitch').checked = false; applyTheme(idx); updateWorldAtTime(simTime); renderer.render(scene, camera); };
  listEl.appendChild(btn);
});

document.getElementById('autoSwitch').onchange = e => { autoSwitch = e.target.checked; };
document.getElementById('lightSlider').oninput = e => { lightScale = Number(e.target.value) / 100; document.getElementById('lightVal').textContent = e.target.value + '%'; sunLight.intensity = PRESETS[activeThemeIdx].sun_intensity * lightScale; };
document.getElementById('distSlider').oninput = e => { distScale = Number(e.target.value) / 100; document.getElementById('distVal').textContent = e.target.value + '%'; };
document.getElementById('playBtn').onclick = () => { playing = !playing; document.getElementById('playBtn').textContent = playing ? '⏸' : '▶'; };
document.getElementById('timeSlider').oninput = e => { simTime = Number(e.target.value); updateWorldAtTime(simTime); renderer.render(scene, camera); };
document.getElementById('snapBtn').onclick = () => {
  renderer.render(scene, camera);
  const a = document.createElement('a'); a.download = `pocket_highway_${PRESETS[activeThemeIdx].id}.png`; a.href = canvas.toDataURL('image/png'); a.click();
};
document.getElementById('hintExport').onclick = () => {
  alert('请使用技能包 scripts/pocket_highway_cli.py render-kit 生成 Playwright 720 帧 + FFmpeg 无损导出脚本！');
};

// Deterministic Playwright hook
window.__renderAtFrame = (frameIndex, totalFrames) => {
  captureMode = true;
  playing = false;
  autoSwitch = true;
  const t = (frameIndex / totalFrames) * DURATION;
  updateWorldAtTime(t);
  renderer.render(scene, camera);
  return { frame: frameIndex, t, scene: PRESETS[activeThemeIdx].id };
};

resize();
applyTheme(0);
updateWorldAtTime(0);
renderer.render(scene, camera);

let lastTs = performance.now();
function loop(now) {
  const dt = Math.min(0.1, (now - lastTs) / 1000);
  lastTs = now;
  if (playing && !captureMode) {
    simTime = (simTime + dt) % DURATION;
    updateWorldAtTime(simTime);
    renderer.render(scene, camera);
  }
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

SERIES_IDEAS = [
    ("枫林小径", "maple-forest", "满地红叶与暖灯木屋，适合下班后第一口松弛感"),
    ("初雪木屋", "snow-cabin", "北海道蓝影初雪与壁炉暖窗，听着车轮碾雪发呆 30 秒"),
    ("风车花田", "windmill-meadow", "春风、转动的荷兰木风车与漫山紫粉野花"),
    ("雨后江南", "jiangnan-rain", "青石板、马头墙、细雨灯笼与水洼倒影"),
    ("冰岛日落公路", "iceland-sunset", "黑沙滩火山岩与极低角度的橘粉夕阳"),
    ("樱花铁道口", "custom-sakura", "粉色花瓣雨、叮当道口栏杆与复古绿皮电车"),
    ("青海盐湖星空", "custom-saltlake", "天空之镜倒映银河与微缩露营车的双尾灯"),
]


def _emit(data: Any, as_json: bool, formatter) -> None:
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(formatter(data))


def cmd_presets(args: argparse.Namespace) -> None:
    payload = {"count": len(SCENE_PRESETS), "presets": SCENE_PRESETS}

    def fmt(d: dict[str, Any]) -> str:
        lines = [f"=== 口袋公路参数化微缩场景配方（共 {d['count']} 套）===\n"]
        for p in d["presets"]:
            lines.append(f"[{p['id']}] {p['name']}（{p['slot_default']}）")
            lines.append(f"  色板：天空/雾={p['sky_fog']} | 路面={p['road_color']} | 主光={p['sun_color']} | 粒子={p['particle_color']} ({p['particle_type']})")
            lines.append(f"  沿途资产：{' / '.join(p['props'])}\n")
        return "\n".join(lines).rstrip()

    _emit(payload, args.json, fmt)


def cmd_build_html(args: argparse.Namespace) -> None:
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    html = HTML_TEMPLATE.replace("__PRESETS_JSON__", json.dumps(SCENE_PRESETS, ensure_ascii=False))
    out_path.write_text(html, encoding="utf-8")
    size_kb = round(out_path.stat().st_size / 1024.0, 2)
    payload = {
        "output_html": str(out_path),
        "size_kb": size_kb,
        "scenes_bundled": [p["id"] for p in SCENE_PRESETS[:3]],
        "capture_hook": "window.__renderAtFrame(frameIndex, totalFrames)",
        "capture_url_param": "?capture=1",
    }
    _emit(
        payload,
        args.json,
        lambda d: (
            f"已生成单文件交互式《口袋公路》3D 网页：{d['output_html']}（{d['size_kb']} KB）\n"
            f"  内置三站连播：{', '.join(d['scenes_bundled'])}\n"
            f"  确定性逐帧钩子：{d['capture_hook']}（加 {d['capture_url_param']} 进入无 HUD 纯画面模式）"
        ),
    )


def cmd_render_kit(args: argparse.Namespace) -> None:
    total_frames = args.fps * args.duration
    html_url = Path(args.html).resolve().as_uri() + "?capture=1"
    playwright_mjs = f"""import {{ chromium }} from 'playwright';
import fs from 'node:fs';

const FRAMES_DIR = '{args.frames_dir}';
const TOTAL_FRAMES = {total_frames};
fs.mkdirSync(FRAMES_DIR, {{ recursive: true }});

const browser = await chromium.launch({{
  headless: true,
  args: ['--use-gl=angle', '--enable-webgl', '--ignore-gpu-blocklist'],
}});
const page = await browser.newPage({{
  viewport: {{ width: {args.width}, height: {args.height} }},
  deviceScaleFactor: 1,
}});
await page.goto('{html_url}', {{ waitUntil: 'networkidle' }});
await page.waitForFunction(() => typeof window.__renderAtFrame === 'function');

for (let i = 0; i < TOTAL_FRAMES; i++) {{
  await page.evaluate(([idx, total]) => window.__renderAtFrame(idx, total), [i, TOTAL_FRAMES]);
  const num = String(i + 1).padStart(4, '0');
  await page.screenshot({{ path: `${{FRAMES_DIR}}/frame_${{num}}.png`, type: 'png' }});
  if ((i + 1) % {args.fps * 5} === 0) console.log(`Rendered ${{i + 1}}/${{TOTAL_FRAMES}} frames`);
}}
await browser.close();
"""
    ffmpeg_cmd = (
        f"ffmpeg -y -framerate {args.fps} -i {args.frames_dir}/frame_%04d.png "
        f"-c:v libx264 -pix_fmt yuv420p -crf 18 -preset slow -movflags +faststart {args.out_mp4}"
    )
    payload = {
        "width": args.width,
        "height": args.height,
        "fps": args.fps,
        "duration_seconds": args.duration,
        "total_frames": total_frames,
        "playwright_script_mjs": playwright_mjs,
        "ffmpeg_command": ffmpeg_cmd,
    }
    if args.write_script:
        sp = Path(args.write_script).resolve()
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(playwright_mjs, encoding="utf-8")
        payload["written_script"] = str(sp)

    def fmt(d: dict[str, Any]) -> str:
        lines = [
            f"=== Playwright + FFmpeg 确定性出片套件（{d['width']}×{d['height']} · {d['fps']}fps · {d['duration_seconds']}s = {d['total_frames']} 帧）===\n",
            "【1. Playwright 逐帧渲染脚本 (render_frames.mjs)】",
            d["playwright_script_mjs"].rstrip(),
            "\n【2. FFmpeg 竖屏合成命令】",
            d["ffmpeg_command"],
        ]
        if d.get("written_script"):
            lines.append(f"\n已写入脚本：{d['written_script']}")
        return "\n".join(lines)

    _emit(payload, args.json, fmt)


def cmd_series_plan(args: argparse.Namespace) -> None:
    days = max(1, min(30, args.days))
    schedule = []
    for i in range(days):
        name, pid, desc = SERIES_IDEAS[i % len(SERIES_IDEAS)]
        schedule.append({
            "day": i + 1,
            "episode": f"口袋公路 EP.{i + 1:02d} · {name}",
            "preset_id": pid,
            "visual_hook": desc,
            "caption_template": f"今天第 {i + 1} 站：带打工人去【{name}】兜风 30 秒。全程代码渲染无 AI 视频抽卡，评论区点赞最高的地名，明天修路带你去！",
        })
    payload = {"days": days, "schedule": schedule}

    def fmt(d: dict[str, Any]) -> str:
        lines = [f"=== 治愈系起号矩阵排期（{d['days']} 天 · 同一辆车 × 每日一世界）===\n"]
        for it in d["schedule"]:
            lines.append(f"Day {it['day']:02d} | {it['episode']} ({it['preset_id']})")
            lines.append(f"  视觉看点：{it['visual_hook']}")
            lines.append(f"  互动文案：{it['caption_template']}\n")
        return "\n".join(lines).rstrip()

    _emit(payload, args.json, fmt)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pocket_highway_cli.py",
        description="《口袋公路》纯代码 Three.js 3D 自驾视频生成器与出片工具（纯 Python 3 标准库）",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_pre = sub.add_parser("presets", help="列出 5 套参数化微缩场景配方")
    p_pre.add_argument("--json", action="store_true")
    p_pre.set_defaults(func=cmd_presets)

    p_html = sub.add_parser("build-html", help="一键生成单文件可交互《口袋公路》Three.js 3D 网页")
    p_html.add_argument("--out", default="/tmp/pocket_highway.html", help="输出 HTML 路径")
    p_html.add_argument("--json", action="store_true")
    p_html.set_defaults(func=cmd_build_html)

    p_rk = sub.add_parser("render-kit", help="生成 Playwright 逐帧捕获脚本与 FFmpeg 合成命令")
    p_rk.add_argument("--html", default="/tmp/pocket_highway.html", help="输入 3D HTML 路径")
    p_rk.add_argument("--width", type=int, default=720)
    p_rk.add_argument("--height", type=int, default=1280)
    p_rk.add_argument("--fps", type=int, default=24)
    p_rk.add_argument("--duration", type=int, default=30)
    p_rk.add_argument("--frames-dir", default="frames")
    p_rk.add_argument("--out-mp4", default="pocket_highway_30s.mp4")
    p_rk.add_argument("--write-script", default="", help="可选：直接把 render_frames.mjs 写到指定路径")
    p_rk.add_argument("--json", action="store_true")
    p_rk.set_defaults(func=cmd_render_kit)

    p_sp = sub.add_parser("series-plan", help="生成“带打工人全世界兜风”治愈系日更起号排期")
    p_sp.add_argument("--days", type=int, default=7)
    p_sp.add_argument("--json", action="store_true")
    p_sp.set_defaults(func=cmd_series_plan)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
