// V2.tsx - CSE Operations Room, DESIGN V2 (redesign-v2 branch, sample for owner approval, 16 Dec 2026)
// Opening: night 3D Earth (NASA Black Marble + Blue Marble, public domain) with typed green title, then a fly-in to Sri Lanka.
// Body: big Sri Lanka (about 45% of frame height, shifted up), framed photo panels (Ken Burns), light rounded cards, small captions.
import React, { useLayoutEffect, useMemo, useRef, useState } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate, Easing, Img, staticFile, delayRender, continueRender, random } from "remotion";
import * as THREE from "three";
import LKA from "./lka.json";

const W = 1080, H = 1920;
const cl = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
const ease = Easing.bezier(0.45, 0, 0.2, 1);
const UP = "#2ED32E", DOWN = "#E0353C", FLAT = "#8d96a6", TG = "#39FF6A", CY = "#3EE6FF";
const tcol = (d: number) => (d > 0 ? UP : d < 0 ? DOWN : FLAT);
const sgn = (x: number) => (Math.round(x * 100) > 0 ? 1 : Math.round(x * 100) < 0 ? -1 : 0);
const LK: number[][] = (LKA as any).features[0].geometry.coordinates[0];
const LAT_N = 9.829576, LAT_S = 5.923733, LON_W = 79.696788, LON_E = 81.89031;
const ISL_LAT = (LAT_N + LAT_S) / 2, ISL_LON = (LON_W + LON_E) / 2;
const COLOMBO = [79.8612, 6.9271];
const D2R = Math.PI / 180;
const sph = (lat: number, lon: number, r = 1) => new THREE.Vector3(r * Math.cos(lat * D2R) * Math.cos(lon * D2R), r * Math.sin(lat * D2R), -r * Math.cos(lat * D2R) * Math.sin(lon * D2R));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

// ---------------- camera poses ----------------
type Pose = { cLat: number; cLon: number; h: number; lLat: number; lLon: number; fov: number; oy?: number };
const FOV = 30;
const WIDE: Pose = { cLat: -14, cLon: 80.5, h: 0.9, lLat: 12, lLon: 80.5, fov: FOV, oy: 360 };
const makeCam = (p: Pose) => {
  const cam = new THREE.PerspectiveCamera(p.fov, W / H, 0.01, 50);
  const pos = sph(p.cLat, p.cLon, 1 + p.h); cam.position.copy(pos);
  cam.up.copy(sph(p.cLat + 90 > 90 ? 90 : p.cLat + 90, p.cLon).normalize()); // local north
  cam.up.set(0, 1, 0);
  cam.lookAt(sph(p.lLat, p.lLon, 1));
  if (p.oy) cam.setViewOffset(W, H, 0, -p.oy, W, H);
  cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  return cam;
};
const proj = (cam: THREE.PerspectiveCamera, lat: number, lon: number) => {
  const v = sph(lat, lon, 1.0005).project(cam); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H, v.z] as const;
};
// final top-down pose: island height = MAP_FRAC*H, island centre at y = MAP_CY
const solveFinal = (frac: number, cy: number): Pose => {
  const want = frac * H; let lo = 0.05, hi = 2.0, p: Pose = { cLat: ISL_LAT, cLon: ISL_LON, h: 0.3, lLat: ISL_LAT, lLon: ISL_LON, fov: FOV };
  for (let it = 0; it < 40; it++) {
    const hmid = (lo + hi) / 2; const dlat = (cy - H / 2) / want * (LAT_N - LAT_S);
    p = { cLat: ISL_LAT + dlat, cLon: ISL_LON, h: hmid, lLat: ISL_LAT + dlat, lLon: ISL_LON, fov: FOV };
    const cam = makeCam(p); const a = proj(cam, LAT_N, ISL_LON), b = proj(cam, LAT_S, ISL_LON);
    if (b[1] - a[1] > want) lo = hmid; else hi = hmid;
  }
  return p;
};
const mixPose = (a: Pose, b: Pose, k: number): Pose => ({ cLat: lerp(a.cLat, b.cLat, k), cLon: lerp(a.cLon, b.cLon, k), h: Math.exp(lerp(Math.log(a.h), Math.log(b.h), k)), lLat: lerp(a.lLat, b.lLat, k), lLon: lerp(a.lLon, b.lLon, k), fov: lerp(a.fov, b.fov, k), oy: lerp(a.oy || 0, b.oy || 0, k) });

// ---------------- three.js globe ----------------
const VS = "varying vec2 vUv; varying vec3 vN; varying vec3 vV; void main(){ vUv=uv; vec4 mv=modelViewMatrix*vec4(position,1.0); vN=normalize(normalMatrix*normal); vV=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }";
const FS = "uniform sampler2D dayT; uniform sampler2D nightT; uniform float dayMix; uniform float nightGain; varying vec2 vUv; varying vec3 vN; varying vec3 vV;" +
  "void main(){ vec3 d=texture2D(dayT,vUv).rgb; vec3 n=texture2D(nightT,vUv).rgb; float l=dot(d,vec3(0.3,0.59,0.11));" +
  "vec3 terr=mix(vec3(l)*vec3(0.55,0.68,0.95)*1.6, d, 0.25)*dayMix; vec3 lights=pow(n,vec3(1.25))*nightGain*vec3(1.08,0.95,0.78);" +
  "float f=pow(1.0-max(dot(vN,vV),0.0),2.6); vec3 col=terr+lights+vec3(0.18,0.45,1.0)*f*0.85; gl_FragColor=vec4(col,1.0);}";
const AVS = "varying vec3 vN; varying vec3 vV; void main(){ vec4 mv=modelViewMatrix*vec4(position,1.0); vN=normalize(normalMatrix*normal); vV=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }";
const AFS = "varying vec3 vN; varying vec3 vV; void main(){ float d=dot(vN,vV); float f=pow(clamp(1.0+d*1.0,0.0,1.0),5.0); float g=smoothstep(0.0,0.35,-d+0.35); gl_FragColor=vec4(vec3(0.25,0.55,1.0)*f*1.4, f*0.9); }";

const useGlobe = () => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [st] = useState(() => ({ r: null as any, scene: null as any, mat: null as any, ready: false, released: false }));
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender("globe textures"));
  useLayoutEffect(() => {
    if (st.r) return;
    const renderer = new THREE.WebGLRenderer({ canvas: ref.current!, antialias: true, alpha: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(1); renderer.setSize(W, H, false); renderer.setClearColor(0x000000, 0);
    const scene = new THREE.Scene();
    const ld = new THREE.TextureLoader();
    const mat = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: { dayT: { value: null }, nightT: { value: null }, dayMix: { value: 0.32 }, nightGain: { value: 1.35 } } });
    const earth = new THREE.Mesh(new THREE.SphereGeometry(1, 256, 160), mat); scene.add(earth);
    const atm = new THREE.Mesh(new THREE.SphereGeometry(1.035, 128, 80), new THREE.ShaderMaterial({ vertexShader: AVS, fragmentShader: AFS, side: THREE.BackSide, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
    scene.add(atm);
    st.r = renderer; st.scene = scene; st.mat = mat;
    Promise.all([ld.loadAsync(staticFile("tex/earth_day_4k.jpg")), ld.loadAsync(staticFile("tex/earth_night_8k.jpg"))]).then(([d, n]) => {
      for (const t of [d, n]) { t.anisotropy = 8; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; }
      mat.uniforms.dayT.value = d; mat.uniforms.nightT.value = n; st.ready = true; setReady(true);
    }).catch((e) => { console.error(e); st.released = true; continueRender(handle); });
  }, []);
  return { ref, st, ready, handle };
};

const Stars: React.FC<{ op: number; drift: number }> = ({ op, drift }) => {
  const s = useMemo(() => Array.from({ length: 260 }, (_, i) => ({ x: random("sx" + i) * W, y: random("sy" + i) * H, r: 0.6 + random("sr" + i) * 1.6, a: 0.25 + random("sa" + i) * 0.7 })), []);
  return <svg width={W} height={H} style={{ position: "absolute", opacity: op, willChange: "transform, opacity", transform: "translateX(" + (-(drift % 200)).toFixed(1) + "px)" }}>{s.map((p, i) => <circle key={i} cx={p.x} cy={p.y} r={p.r} fill="#cfe3ff" opacity={p.a} />)}{s.map((p, i) => <circle key={"b" + i} cx={p.x + W} cy={p.y} r={p.r} fill="#cfe3ff" opacity={p.a} />)}</svg>;
};

// ---------------- 2D Sri Lanka close-up (NASA Blue Marble relief + Black Marble lights, styled) ----------------
const IMG_W = 2600, IMG_H = 3900, PXD = 260, IMG_LON0 = 76.0, IMG_LAT0 = 15.0, KX = Math.cos(7.9 * D2R);
type Place = { cx: number; cy: number; hpx: number };
const S0 = 0.45 * 1920 / ((LAT_N - LAT_S) * 260);
const toXY = (pl: Place, lon: number, lat: number) => { const s = pl.hpx / ((LAT_N - LAT_S) * PXD); return [pl.cx + (lon - ISL_LON) * PXD * s * KX, pl.cy - (lat - ISL_LAT) * PXD * s] as const; };
const islandPath = (pl: Place) => LK.map(([lo, la], i) => { const [x, y] = toXY(pl, lo, la); return (i ? "L" : "M") + x.toFixed(1) + "," + y.toFixed(1); }).join("") + "Z";
const ARC_TARGETS = [[-260, 260], [-200, -120], [1340, 120], [1300, 700], [-240, 900], [1330, 1500], [540, -260]];

const ArcCanvas: React.FC<{ cx: number; cy: number; arcs: string; arcT: number; t: number; op: number }> = ({ cx, cy, arcs, arcT, t, op }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => {
    const c = ref.current; if (!c) return; const g = c.getContext("2d")!; g.clearRect(0, 0, W, H);
    const col = arcs === "out" ? "224,53,60" : "46,211,46";
    ARC_TARGETS.forEach(([tx, ty], k) => {
      const mx = (cx + tx) / 2 + (ty - cy) * 0.25, my = (cy + ty) / 2 - Math.abs(tx - cx) * 0.25 - 80;
      const P = (u: number) => [(1 - u) ** 2 * cx + 2 * (1 - u) * u * mx + u * u * tx, (1 - u) ** 2 * cy + 2 * (1 - u) * u * my + u * u * ty];
      const draw = interpolate(arcT, [0.05 * k, 0.6 + 0.05 * k], [0, 1], cl); if (draw <= 0) return;
      const path = () => { g.beginPath(); const n = 48; for (let i = 0; i <= n; i++) { const u = draw * i / n; const [x, y] = P(arcs === "out" ? u : 1 - u); i ? g.lineTo(x, y) : g.moveTo(x, y); } };
      g.lineCap = "round";
      path(); g.strokeStyle = "rgba(" + col + ",0.16)"; g.lineWidth = 12; g.stroke();
      path(); g.strokeStyle = "rgba(" + col + ",0.95)"; g.lineWidth = 2.6; g.stroke();
      if (draw > 0.95) { const f = (t * 0.55 + k * 0.17) % 1; const [x, y] = P(arcs === "out" ? f : 1 - f); g.beginPath(); g.arc(x, y, 7, 0, 6.283); g.fillStyle = "rgba(255,255,255,0.9)"; g.fill(); }
    });
  });
  return <canvas ref={ref} width={W} height={H} style={{ position: "absolute", left: 0, top: 0, opacity: op }} />;
};
const IslandMap: React.FC<{ pl: Place; op: number; dim: number; arcs?: string; arcT: number; scan: number; t: number; mode: string }> = ({ pl, op, dim, arcs, arcT, scan, t, mode }) => {
  const s = pl.hpx / ((LAT_N - LAT_S) * PXD);
  const [ix, iy] = toXY(pl, IMG_LON0, IMG_LAT0);
  const d = islandPath(pl);
  const [cx, cy] = toXY(pl, COLOMBO[0], COLOMBO[1]);
  const ac = arcs === "out" ? DOWN : UP;
  return (
    <AbsoluteFill style={{ opacity: op }}>
      <Img src={staticFile("tex/lka_closeup.jpg")} style={{ position: "absolute", left: 0, top: 0, width: IMG_W * S0 * KX, height: IMG_H * S0, transformOrigin: "0 0", transform: "translate(" + ix.toFixed(2) + "px," + iy.toFixed(2) + "px) scale(" + (s / S0).toFixed(5) + ")", willChange: "transform" }} />
      {dim > 0.01 && <div style={{ position: "absolute", inset: 0, background: "#02060d", opacity: dim * 0.62 }} />}
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
        <defs>
          <filter id="glw" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9" /></filter>
          <filter id="glw2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" /></filter>
        </defs>
        <path d={d} fill="none" stroke={CY} strokeWidth={16} strokeLinejoin="round" opacity={0.08 * (1 - dim * 0.5)} /><path d={d} fill="none" stroke={CY} strokeWidth={8} strokeLinejoin="round" opacity={0.18 * (1 - dim * 0.5)} />
        <path d={d} fill="none" stroke={CY} strokeWidth={2.6} opacity={0.95 * (1 - dim * 0.4)} />
        {scan > 0 && [0, 1, 2].map((k) => { const ph = ((t * 0.6 + k / 3) % 1); return <circle key={k} cx={cx + 140} cy={cy - 120} r={60 + ph * 520} fill="none" stroke={CY} strokeWidth={2} opacity={scan * (1 - ph) * 0.6} />; })}
        <circle cx={cx} cy={cy} r={10 + 26 * ((t * 1.2) % 1)} fill="none" stroke={mode === "red" ? DOWN : UP} strokeWidth={3} opacity={1 - ((t * 1.2) % 1)} />
        <circle cx={cx} cy={cy} r={8} fill="#fff" />
      </svg>
      {arcs && <ArcCanvas cx={cx} cy={cy} arcs={arcs} arcT={arcT} t={t} op={op} />}
      <div style={{ position: "absolute", left: cx + 18, top: cy - 16, font: "600 24px 'Chakra Petch'", color: "#fff", letterSpacing: 3, textShadow: "0 2px 8px #000", background: "rgba(5,12,24,0.55)", padding: "2px 10px", borderRadius: 8 }}>COLOMBO</div>
    </AbsoluteFill>
  );
};

// ---------------- photo panel ----------------
const PhotoPanel: React.FC<{ src: string; k: number; op: number; inK: number; top: number; h: number; seed: string }> = ({ src, k, op, inK, top, h, seed }) => {
  const dir = random(seed) > 0.5 ? 1 : -1;
  const sc = 1.08 + 0.12 * k, tx = dir * 30 * (k - 0.5), ty = -20 * k;
  return (
    <div style={{ position: "absolute", left: 60, top, width: 960, height: h, borderRadius: 28, overflow: "hidden", opacity: op, transform: "scale(" + (0.94 + 0.06 * inK) + ")",
      boxShadow: "0 16px 40px rgba(0,0,0,0.6), 0 0 0 2px rgba(255,255,255,0.16)" }}>
      <Img src={staticFile(src)} style={{ position: "absolute", left: 0, top: 0, width: "100%", height: "100%", objectFit: "cover", willChange: "transform", transform: "translate(" + tx + "px," + ty + "px) scale(" + sc + ")" }} />
      <div style={{ position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(0,0,0,0.0) 55%, rgba(0,0,0,0.45) 100%)" }} />
      <div style={{ position: "absolute", right: 18, bottom: 14, font: "500 17px 'Chakra Petch'", color: "rgba(255,255,255,0.65)", letterSpacing: 2 }}>ILLUSTRATIVE IMAGE</div>
    </div>
  );
};

// ---------------- cards ----------------
const CardShell: React.FC<{ tone: number; top: number; op: number; inK: number; tag: string; page?: string; foot: any; children: any; bottom?: boolean }> = ({ tone, top, op, inK, tag, page, foot, children, bottom }) => {
  const bg = tone < 0 ? "linear-gradient(180deg, rgba(178,28,38,0.80), rgba(105,12,20,0.74))" : tone > 0 ? "linear-gradient(180deg, rgba(24,140,62,0.80), rgba(10,78,36,0.74))" : "linear-gradient(180deg, rgba(48,64,92,0.80), rgba(22,30,48,0.76))";
  const glow = tone < 0 ? "224,53,60" : tone > 0 ? "46,211,46" : "90,140,220";
  return (
    <div style={{ position: "absolute", left: 70, willChange: "transform, opacity", ...(bottom ? { bottom: H - top - (1 - inK) * 60 } : { top: top + (1 - inK) * 60 }), width: 940, opacity: op, borderRadius: 28, background: bg, padding: "22px 30px 18px",
      boxShadow: "0 14px 36px rgba(0,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.25), 0 0 0 1.5px rgba(255,255,255,0.16), 0 0 24px rgba(" + glow + ",0.3)" }}>
      <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
        <div style={{ font: "600 19px Orbitron", letterSpacing: 2.5, color: "#fff", background: "rgba(0,0,0,0.28)", borderRadius: 30, padding: "6px 14px" }}>● {tag}</div>
      </div>
      {children}
      <div style={{ display: "flex", justifyContent: "space-between", marginTop: 14, font: "500 18px 'Chakra Petch'", color: "rgba(255,255,255,0.62)", letterSpacing: 1.5 }}>
        <span>{foot.src} · {foot.when}</span><span>{page || ""}</span>
      </div>
    </div>
  );
};
const Title: React.FC<{ t: string; size?: number }> = ({ t, size = 44 }) => <div style={{ font: "700 " + size + "px 'Chakra Petch'", color: "#fff", marginTop: 14, lineHeight: 1.1 }}>{t}</div>;
const Spark: React.FC<{ pts: number[]; k: number; col: string }> = ({ pts, k, col }) => {
  if (!pts || pts.length < 2) return null;
  const mn = Math.min(...pts), mx = Math.max(...pts), w = 880, h = 120;
  const n = Math.max(2, Math.floor(pts.length * k));
  const d = pts.slice(0, n).map((v, i) => (i ? "L" : "M") + (i / (pts.length - 1) * w).toFixed(1) + "," + (h - (v - mn) / (mx - mn || 1) * h).toFixed(1)).join("");
  return <svg width={w} height={h + 8} style={{ marginTop: 10 }}><path d={d + "L" + ((n - 1) / (pts.length - 1) * w).toFixed(1) + "," + h + "L0," + h + "Z"} fill="rgba(255,255,255,0.10)" /><path d={d} fill="none" stroke="#fff" strokeWidth={3} /></svg>;
};
const Card: React.FC<{ c: any; top: number; op: number; inK: number; k: number; foot: any; bottom?: boolean }> = ({ c, top, op, inK, k, foot, bottom }) => {
  const g = interpolate(k, [0.05, 0.5], [0, 1], cl);
  let body: any = null;
  if (c.kind === "big") body = (<><Title t={c.title} /><div style={{ font: "800 84px 'JetBrains Mono'", color: "#fff", marginTop: 4, letterSpacing: -1 }}>{c.value}</div><div style={{ font: "500 24px 'Chakra Petch'", color: "rgba(255,255,255,0.8)" }}>{c.sub}</div></>);
  if (c.kind === "bars") { const mx = Math.max(...c.rows.map((r: any) => r.v)); body = (<><Title t={c.title} />{c.rows.map((r: any, i: number) => (
    <div key={i} style={{ display: "flex", alignItems: "center", gap: 16, marginTop: 14 }}>
      <div style={{ width: 150, font: "700 26px Orbitron", color: "#fff", letterSpacing: 2 }}>{r.label}</div>
      <div style={{ flex: 1, height: 30, background: "rgba(0,0,0,0.3)", borderRadius: 15 }}><div style={{ width: (100 * r.v / mx * interpolate(k, [0.05 + i * 0.12, 0.45 + i * 0.12], [0, 1], cl)) + "%", height: "100%", borderRadius: 15, background: r.tone < 0 ? "#ff5a62" : "#45f07a", boxShadow: "0 0 18px " + (r.tone < 0 ? "rgba(255,80,90,0.7)" : "rgba(70,240,120,0.7)") }} /></div>
      <div style={{ width: 250, textAlign: "right", font: "700 34px 'JetBrains Mono'", color: "#fff" }}>{r.text}</div></div>))}
    <div style={{ font: "700 30px 'JetBrains Mono'", color: "#fff", marginTop: 14 }}>{c.sub}</div></>); }
  if (c.kind === "kpi") body = (<><div style={{ display: "flex", alignItems: "baseline", justifyContent: "space-between" }}><Title t={c.title} size={46} /><div style={{ font: "700 34px 'JetBrains Mono'", color: "#fff" }}>{c.change}</div></div>
    <div style={{ font: "800 92px 'JetBrains Mono'", color: "#fff", letterSpacing: -2 }}>{c.value}</div>{c.chart && <Spark pts={c.chart} k={g} col="#fff" />}</>);
  if (c.kind === "list") body = (<><Title t={c.title} size={38} />{c.rows.map((r: any, i: number) => { const a = interpolate(k, [0.04 + i * 0.07, 0.25 + i * 0.07], [0, 1], cl); return (
    <div key={i} style={{ display: "flex", alignItems: "center", gap: 14, marginTop: 10, opacity: a, transform: "translateX(" + (1 - a) * 40 + "px)" }}>
      <div style={{ width: 120, font: "700 28px 'JetBrains Mono'", color: "#fff" }}>{r.t}</div>
      <div style={{ flex: 1 }}><div style={{ font: "500 20px 'Chakra Petch'", color: "rgba(255,255,255,0.78)", whiteSpace: "nowrap", overflow: "hidden" }}>{r.name}</div>
        <div style={{ height: 14, background: "rgba(0,0,0,0.3)", borderRadius: 7, marginTop: 4 }}><div style={{ width: Math.min(100, r.share * 3) * a + "%", height: "100%", background: CY, borderRadius: 7 }} /></div></div>
      <div style={{ width: 120, textAlign: "right", font: "700 28px 'JetBrains Mono'", color: "#fff" }}>{r.share.toFixed(1)}%</div>
      <div style={{ width: 130, textAlign: "right", font: "700 26px 'JetBrains Mono'", color: tcol(sgn(r.p)), background: "rgba(0,0,0,0.35)", borderRadius: 10, padding: "2px 8px" }}>{(r.p > 0 ? "+" : "") + r.p.toFixed(2)}%</div></div>); })}</>);
  if (c.kind === "breadth") { const tot = c.adv + c.dec + c.unch; body = (<><Title t={c.title} />{[["ADVANCED", c.adv, UP], ["DECLINED", c.dec, DOWN], ["UNCHANGED", c.unch, FLAT]].map(([l, v, col]: any, i) => (
    <div key={i} style={{ display: "flex", alignItems: "center", gap: 16, marginTop: 14 }}><div style={{ width: 230, font: "700 24px Orbitron", color: "#fff", letterSpacing: 2 }}>{l}</div>
      <div style={{ flex: 1, height: 30, background: "rgba(0,0,0,0.3)", borderRadius: 15 }}><div style={{ width: (100 * v / tot * 2.2 * interpolate(k, [0.05 + i * 0.1, 0.45 + i * 0.1], [0, 1], cl)) + "%", maxWidth: "100%", height: "100%", borderRadius: 15, background: col, boxShadow: "0 0 16px " + col }} /></div>
      <div style={{ width: 110, textAlign: "right", font: "800 44px 'JetBrains Mono'", color: "#fff" }}>{Math.round(v * interpolate(k, [0.05, 0.45], [0, 1], cl))}</div></div>))}</>); }
  if (c.kind === "summary") body = (<><Title t={c.title} />{c.rows.map((r: any, i: number) => { const a = interpolate(k, [0.05 + i * 0.12, 0.25 + i * 0.12], [0, 1], cl); return (
    <div key={i} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: 12, opacity: a, background: "rgba(0,0,0,0.28)", borderRadius: 14, padding: "8px 16px" }}>
      <div style={{ font: "600 28px 'Chakra Petch'", color: "#fff" }}>{r.t}</div><div style={{ font: "800 34px 'JetBrains Mono'", color: r.tone === 0 ? "#fff" : tcol(r.tone), textShadow: "0 0 1px #000" }}>{r.v}</div></div>); })}</>);
  if (c.kind === "sector") { const box = (lab: string, arr: any[], col: string, i: number) => (
    <div style={{ flex: 1, background: "rgba(0,0,0,0.30)", borderRadius: 16, padding: "10px 14px", opacity: interpolate(k, [0.15 + i * 0.1, 0.35 + i * 0.1], [0, 1], cl) }}>
      <div style={{ font: "600 17px Orbitron", color: "rgba(255,255,255,0.8)", letterSpacing: 2 }}>{lab}</div>
      {arr.length ? arr.map((m: any, j: number) => <div key={j} style={{ display: "flex", justifyContent: "space-between", font: "700 25px 'JetBrains Mono'", color: "#fff", marginTop: 6 }}><span>{m.t}</span><span style={{ color: col }}>{(m.p > 0 ? "+" : "") + m.p.toFixed(2)}%</span></div>)
        : <div style={{ font: "600 22px 'Chakra Petch'", color: "rgba(255,255,255,0.7)", marginTop: 8 }}>NONE TODAY</div>}
    </div>);
    body = (<><Title t={c.title} size={c.title.length > 26 ? 36 : 44} /><div style={{ font: "800 84px 'JetBrains Mono'", color: "#fff", letterSpacing: -1 }}>{c.value}</div>
      <div style={{ display: "flex", gap: 14, marginTop: 6 }}>{box("TOP GAINERS", c.mv.g, "#7dff9a", 0)}{box("TOP DECLINERS", c.mv.d, "#ff9aa0", 1)}</div></>); }
  return <CardShell tone={c.tone} top={top} op={op} inK={inK} tag={c.tag} page={c.page} foot={foot} bottom={bottom}>{body}</CardShell>;
};

// heat grid (Video 2)
const Grid: React.FC<{ tiles: any[]; k: number; op: number }> = ({ tiles, k, op }) => (
  <div style={{ position: "absolute", left: 42, top: 405, width: 996, display: "flex", flexWrap: "wrap", gap: 12, opacity: op }}>
    {tiles.map((s, i) => { const d = sgn(s.pct); const a = interpolate(k, [0.02 + i * 0.018, 0.12 + i * 0.018], [0, 1], cl); return (
      <div key={i} style={{ width: 240, height: 150, borderRadius: 18, padding: "12px 14px", boxSizing: "border-box", opacity: a, transform: "scale(" + (0.85 + 0.15 * a) + ")",
        background: d > 0 ? "linear-gradient(180deg, rgba(30,150,66,0.82), rgba(12,84,38,0.78))" : d < 0 ? "linear-gradient(180deg, rgba(184,32,42,0.84), rgba(108,14,22,0.78))" : "linear-gradient(180deg, rgba(110,120,136,0.78), rgba(60,66,78,0.76))",
        boxShadow: "0 10px 30px rgba(0,0,0,0.45), 0 0 0 1.5px rgba(255,255,255,0.16)" }}>
        <div style={{ font: "600 21px 'Chakra Petch'", color: "#fff", lineHeight: 1.1, height: 70, overflow: "hidden" }}>{s.name}</div>
        <div style={{ font: "800 38px 'JetBrains Mono'", color: "#fff", marginTop: 6 }}>{(s.pct > 0 ? "+" : "") + s.pct.toFixed(2)}%</div>
      </div>); })}
  </div>
);

// caption (small, 1-2 lines, typed, paged)
const pages = (cap: string) => {
  const words = cap.split(" "); const out: string[] = []; let cur = "";
  for (const w of words) { if ((cur + " " + w).trim().length > 64 && cur) { out.push(cur.trim()); cur = w; } else cur = (cur + " " + w).trim(); if (/[.?!]$/.test(w) && cur.length > 34) { out.push(cur.trim()); cur = ""; } }
  if (cur) out.push(cur.trim()); return out;
};
const Caption: React.FC<{ line: any; t: number; mode: string }> = ({ line, t, mode }) => {
  if (!line) return null;
  const P = pages(line.cap); const tot = P.reduce((a, p) => a + p.length, 0);
  const lt = t - line.start; const span = line.dur + 0.25; let acc = 0, idx = 0, pk = 0;
  for (let i = 0; i < P.length; i++) { const d = span * P[i].length / tot; if (lt < acc + d || i === P.length - 1) { idx = i; pk = (lt - acc) / d; break; } acc += d; }
  const txt = P[idx]; const n = Math.max(0, Math.min(txt.length, Math.floor(txt.length * pk / 0.55)));
  const op = interpolate(lt, [-0.1, 0.05, line.dur + 0.25, line.dur + 0.45], [0, 1, 1, 0], cl);
  const isOp = line.role === "OPERATOR";
  const lab = isOp ? TG : (mode === "red" ? "#ff4a50" : "#22d3ee");
  return (
    <div style={{ position: "absolute", top: 118, left: 0, width: W, display: "flex", flexDirection: "column", alignItems: "center", opacity: op }}>
      <div style={{ font: "700 22px Orbitron", letterSpacing: 6, color: lab, textShadow: "0 0 12px " + lab, marginBottom: 10 }}>{line.role}</div>
      <div style={{ maxWidth: 940, background: "rgba(4,8,16,0.58)", borderRadius: 18, padding: "14px 26px", font: "600 38px 'Chakra Petch'", color: "#fff", textAlign: "center", lineHeight: 1.22, letterSpacing: 0.5, boxShadow: "0 8px 30px rgba(0,0,0,0.4)" }}>
        {txt.slice(0, n)}<span style={{ opacity: 0 }}>{txt.slice(n)}</span>
      </div>
    </div>
  );
};

// ---------------- main ----------------
export const OpsV2: React.FC<any> = (P) => {
  const frame = useCurrentFrame(); const { fps } = useVideoConfig(); const t = frame / fps;
  const S = P.style; const mode = P.mode;
  const FINAL = useMemo(() => solveFinal(S.map_height_frac, S.map_center_y), []);
  const finalPl: Place = { cx: W / 2, cy: S.map_center_y, hpx: S.map_height_frac * H };
  const scenes = P.scenes as any[];
  const cur = scenes.find((s) => t >= s.start && t < s.end) || scenes[scenes.length - 1];
  const ci = scenes.indexOf(cur);
  const prev = ci > 0 ? scenes[ci - 1] : null;
  const XF = 0.32; const kin = interpolate(t, [cur.start, cur.start + XF], [0, 1], cl);
  const sk = (s: any) => interpolate(t, [s.start, s.end], [0, 1], cl);
  const globe = useGlobe();
  // ---- camera / hero timing ----
  const flyS = P.fly.start, flyE = P.fly.end;
  const outScene = scenes.find((s) => s.hero === "globe_out"); const outS = outScene ? outScene.start : P.total; const outE = outS + 1.6;
  let pose: Pose | null = null; let globeOp = 0, mapOp = 1;
  const SPIN = (tt: number) => 4 * tt;
  if (t < flyE + 0.05) {
    const k = ease(interpolate(t, [flyS, flyE], [0, 1], cl));
    const w = { ...WIDE, cLon: WIDE.cLon - 6 + SPIN(t) * 0.4, lLon: WIDE.lLon - 6 + SPIN(t) * 0.4 };
    pose = mixPose(w, FINAL, k); globeOp = 1; mapOp = interpolate(t, [flyS + 0.62 * (flyE - flyS), flyE], [0, 1], cl);
  } else if (t >= outS) {
    const k = ease(interpolate(t, [outS, outE], [0, 1], cl));
    const w = { ...WIDE, h: 1.25, oy: 300, cLon: WIDE.cLon + 2 + 1.2 * (t - outS), lLon: WIDE.lLon + 2 + 1.2 * (t - outS) };
    pose = mixPose(FINAL, w, k); globeOp = 1; mapOp = interpolate(t, [outS, outS + 0.38 * (outE - outS)], [1, 0], cl);
  }
  let pl = finalPl;
  let cam: THREE.PerspectiveCamera | null = null;
  if (pose) {
    cam = makeCam(pose);
    const a = proj(cam, LAT_N, ISL_LON), b = proj(cam, LAT_S, ISL_LON), c = proj(cam, ISL_LAT, ISL_LON);
    pl = { cx: c[0], cy: (a[1] + b[1]) / 2, hpx: b[1] - a[1] };
  } else {
    // gentle life on the map: slow breathe + a small punch at each scene change
    const punch = 1 + 0.025 * Math.exp(-(t - cur.start) * 5) ;
    const br = 1 + 0.018 * Math.sin(t * 0.35);
    pl = { cx: W / 2 + 6 * Math.sin(t * 0.21), cy: S.map_center_y + 5 * Math.sin(t * 0.17), hpx: S.map_height_frac * H * punch * br };
  }
  useLayoutEffect(() => {
    const g = globe.st; if (!g.r || !g.ready) return;
    if (cam && globeOp > 0) { g.r.render(g.scene, cam); } else { g.r.clear(); }
    if (!g.released) { g.released = true; continueRender(globe.handle); }
  });
  // ---- Sri Lanka outline on the globe ----
  let globeOutline = "";
  if (cam && globeOp > 0) {
    const camDir = cam.position.clone().normalize();
    globeOutline = LK.filter((_, i) => i % 2 === 0).map(([lo, la], i) => { const v = sph(la, lo); if (v.dot(camDir) < 0.1) return ""; const p = proj(cam!, la, lo); return (i ? "L" : "M") + p[0].toFixed(1) + "," + p[1].toFixed(1); }).join("") + "Z";
  }
  // ---- scene layers ----
  const dimOf = (s: any) => (s.hero === "photo" ? 0.85 : s.hero === "grid" ? 0.8 : s.dim || 0);
  const dim = prev ? lerp(dimOf(prev), dimOf(cur), kin) : dimOf(cur);
  const arcsS = cur.arcs || (prev && prev.arcs && kin < 1 ? prev.arcs : null);
  const arcScene = scenes.find((s) => s.arcs); const arcT = arcScene ? interpolate(t, [arcScene.start, arcScene.start + 1.6], [0, 1], cl) : 0;
  const layer = (s: any, op: number, inK: number) => {
    if (!s || op <= 0) return null;
    const k = sk(s); const out: any[] = [];
    if (s.hero === "photo" && s.img) out.push(<PhotoPanel key={"p" + s.start} src={s.img} k={k} op={op} inK={inK} top={S.photo_top} h={S.photo_h} seed={s.img} />);
    if (s.hero === "grid") out.push(<Grid key={"g" + s.start} tiles={s.tiles} k={k} op={op} />);
    if (s.hero === "grid") out.push(<CardShell key={"gc" + s.start} tone={0} top={1568} bottom op={op} inK={inK} tag="SECTOR BOARD // 20 SECTORS" foot={P.foot}>
      <div style={{ display: "flex", justifyContent: "space-around", marginTop: 14 }}>{[["UP", s.up, UP], ["DOWN", s.dn, DOWN], ["FLAT", s.fl, FLAT]].map(([l, v, c]: any) => <div key={l} style={{ textAlign: "center" }}><div style={{ font: "800 64px 'JetBrains Mono'", color: c, textShadow: "0 0 1px #000" }}>{v}</div><div style={{ font: "700 22px Orbitron", color: "#fff", letterSpacing: 3 }}>{l}</div></div>)}</div></CardShell>);
    if (s.card) out.push(<Card key={"c" + s.start} c={s.card} top={s.hero === "photo" ? S.card_top_photo : 1568} bottom={s.hero !== "photo"} op={op} inK={inK} k={k} foot={P.foot} />);
    return out;
  };
  const prevOp = prev ? 1 - kin : 0;
  // ---- title (opening) ----
  const titleOp = interpolate(t, [0.05, 0.2, flyS + 0.1, flyS + 0.55], [0, 1, 1, 0], cl);
  const chars = P.title.map((x: string) => x.length); const totc = chars.reduce((a: number, b: number) => a + b, 0);
  const typed = Math.floor(interpolate(t, [0.2, 1.7], [0, totc], cl));
  const curLine = (() => { let a = 0; for (let i = 0; i < chars.length; i++) { if (typed < a + chars[i]) return i; a += chars[i]; } return chars.length - 1; })();
  let rem = typed;
  const flash = interpolate(t, [flyE - 0.06, flyE + 0.02, flyE + 0.22], [0, 0.55, 0], cl);
  const lines = P.lines as any[];
  const curLineObj = lines.find((l) => t >= l.start - 0.1 && t < l.start + l.dur + 0.45);
  // ---- end card ----
  const endS = scenes[scenes.length - 1].start; const endK = interpolate(t, [endS, endS + 0.5], [0, 1], cl);
  const progress = t / P.total;
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 42%, #0b1a33 0%, #050b17 55%, #010205 100%)" }}>
      <Stars op={globeOp > 0 ? 1 : 0.45} drift={t * 6} />
      <canvas ref={globe.ref} width={W} height={H} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, opacity: globeOp }} />
      {cam && globeOp > 0 && <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, opacity: 1 - mapOp }}>
        <defs><filter id="og" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="6" /></filter></defs>
        <path d={globeOutline} fill="rgba(62,230,255,0.10)" stroke={CY} strokeWidth={9} strokeLinejoin="round" opacity={0.2} />
        <path d={globeOutline} fill="none" stroke={CY} strokeWidth={2.2} opacity={0.95} />
      </svg>}
      {mapOp > 0 && !(P.dbg && P.dbg.noMap) && <IslandMap pl={pl} op={mapOp} dim={pose ? 0 : dim} arcs={pose || (P.dbg && P.dbg.noArcs) ? undefined : arcsS} arcT={arcT} scan={cur.scan ? kin : 0} t={t} mode={mode} />}
      {!pose && !(P.dbg && P.dbg.noLayers) && <>{layer(prev, prevOp, 1)}{layer(cur, kin, kin)}</>}
      {/* opening title */}
      {titleOp > 0 && <div style={{ position: "absolute", left: 0, top: 470, width: W, textAlign: "center", opacity: titleOp }}>
        {P.title.map((x: string, i: number) => { const n = Math.max(0, Math.min(x.length, rem)); rem -= x.length; const big = i === 1;
          return <div key={i} style={{ font: (big ? "800 80px" : i === 0 ? "600 44px" : "700 58px") + " 'JetBrains Mono'", color: TG, letterSpacing: big ? 4 : 6, marginTop: i ? 26 : 0, textShadow: "0 0 18px rgba(57,255,106,0.75), 0 0 40px rgba(57,255,106,0.35)", height: big ? 96 : i === 0 ? 54 : 70 }}>
            {x.slice(0, n)}{i === curLine && Math.floor(t * 2.4) % 2 === 0 ? <span style={{ background: TG, color: TG, boxShadow: "0 0 16px " + TG }}>_</span> : null}</div>; })}
      </div>}
      {/* end card */}
      {cur.hero === "end" && <div style={{ position: "absolute", left: 0, top: 330, width: W, display: "flex", flexDirection: "column", alignItems: "center", opacity: endK, transform: "translateY(" + (1 - endK) * 30 + "px)" }}>
        <Img src={staticFile("brand/logo.jpg")} style={{ width: 250, height: 250, borderRadius: 125, boxShadow: "0 0 60px rgba(62,230,255,0.45), 0 0 0 3px rgba(62,230,255,0.6)" }} />
        <div style={{ font: "800 74px 'Chakra Petch'", color: "#fff", marginTop: 30, letterSpacing: 6 }}>CSE DAILY</div>
        <div style={{ font: "700 40px 'JetBrains Mono'", color: TG, letterSpacing: 6, textShadow: "0 0 16px rgba(57,255,106,0.7)" }}>OPERATIONS ROOM</div>
        <div style={{ marginTop: 40, font: "700 30px Orbitron", color: "#fff", letterSpacing: 3, padding: "16px 34px", borderRadius: 40, background: mode === "red" ? "rgba(178,28,38,0.8)" : "rgba(24,140,62,0.8)", boxShadow: "0 0 0 1.5px rgba(255,255,255,0.2)" }}>{P.end.next}</div>
        <div style={{ marginTop: 26, font: "600 26px 'Chakra Petch'", color: "rgba(255,255,255,0.85)", letterSpacing: 2 }}>{P.dshort} · MARKET CLOSE</div>
      </div>}
      {!(P.dbg && P.dbg.noCap) && <Caption line={curLineObj} t={t} mode={mode} />}
      {/* bottom brand row + disclaimer, progress line */}
      <div style={{ position: "absolute", left: 0, top: 1592, width: W, textAlign: "center", font: "600 21px 'Chakra Petch'", color: "rgba(255,255,255,0.72)", letterSpacing: 2.5 }}>
        <span style={{ color: "#fff", font: "700 22px Orbitron", letterSpacing: 4 }}>CSE DAILY</span>  ·  NOT FINANCIAL ADVICE  ·  DATA: CSE.LK
      </div>
      <div style={{ position: "absolute", left: 390, top: 1640, width: 300, height: 4, borderRadius: 2, background: "rgba(255,255,255,0.18)" }}><div style={{ width: progress * 100 + "%", height: "100%", borderRadius: 2, background: "#fff" }} /></div>
      <AbsoluteFill style={{ background: "#dff6ff", opacity: flash, mixBlendMode: "screen" }} />
      <AbsoluteFill style={{ background: "repeating-linear-gradient(180deg, rgba(255,255,255,0.025) 0px, rgba(255,255,255,0.025) 1px, transparent 1px, transparent 4px)", pointerEvents: "none", opacity: titleOp > 0 ? 1 : 0.5, willChange: "opacity" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, transparent 60%, rgba(0,0,0,0.55) 100%)", pointerEvents: "none", willChange: "opacity" }} />
    </AbsoluteFill>
  );
};
