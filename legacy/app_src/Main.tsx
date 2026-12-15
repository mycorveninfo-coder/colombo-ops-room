import React from "react";
import { AbsoluteFill, useCurrentFrame, interpolate, spring, Easing, random } from "remotion";
import T from "./timeline.json";
import LKA from "./lka.json";

const FPS = 30;
const C = { bg: "#000000", navy: "#03050c", grid: "#0f1117", green: "#2ED32E", red: "#E0353C", redCard: "#6b0d0f", redEdge: "#8a2a2e", redDeep: "#1a070b", slate: "#16181d", slateEdge: "#454e5d", steel: "#646e7e", blue: "#4472b3", ice: "#9ec3ff", text: "#E8EEF2", amber: "#f2b33d" };
const F = { cap: "Michroma, Orbitron, sans-serif", hud: "Orbitron, sans-serif", body: "'Chakra Petch', sans-serif", mono: "'JetBrains Mono', monospace" };
const D = T.data;
const L = T.lines;
const sceneOrder = ["hook", "foreign", "aspi", "turnover", "gainers", "losers", "active", "outro"];
const sceneStart: Record<string, number> = {};
for (const s of sceneOrder) { const l = L.find((x) => x.scene === s)!; sceneStart[s] = s === "hook" ? 0 : l.start - 0.3; }
const sceneEnd = (s: string) => { const i = sceneOrder.indexOf(s); return i < sceneOrder.length - 1 ? sceneStart[sceneOrder[i + 1]] : T.total; };
const cl = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
const fmt = (n: number, d = 2) => n.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });

// ---------- Sri Lanka map ----------
const ring: number[][] = (LKA as any).features[0].geometry.coordinates[0];
const proj = (lon: number, lat: number, W: number, H: number) => {
  const x0 = 79.5, x1 = 82.0, y0 = 5.8, y1 = 10.0;
  const k = Math.cos((8 * Math.PI) / 180);
  const sx = W / ((x1 - x0) * k), sy = H / (y1 - y0); const s = Math.min(sx, sy);
  return [(lon - x0) * k * s + (W - (x1 - x0) * k * s) / 2, (y1 - lat) * s + (H - (y1 - y0) * s) / 2];
};
const MapLK: React.FC<{ t: number; W: number; H: number; alert: number; arcs: number }> = ({ t, W, H, alert, arcs }) => {
  const d = ring.map(([lo, la], i) => { const [x, y] = proj(lo, la, W, H); return (i ? "L" : "M") + x.toFixed(1) + "," + y.toFixed(1); }).join(" ") + "Z";
  const [cx, cy] = proj(79.86, 6.93, W, H);
  const pulse = (t * 1.2) % 1;
  const sweep = (t * 70) % 360;
  const edge = alert > 0 ? C.red : C.blue;
  const targets = [[-60, cy - 300], [W + 80, cy - 500], [-80, cy + 250], [W + 60, cy + 120], [W * 0.3, -120]];
  return (
    <svg width={W} height={H} viewBox={"0 0 " + W + " " + H} style={{ overflow: "visible" }}>
      <defs>
        <radialGradient id="lkfill" cx="50%" cy="55%" r="60%"><stop offset="0" stopColor="#13213a" /><stop offset="1" stopColor="#070b14" /></radialGradient>
        <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
        <clipPath id="lkclip"><path d={d} /></clipPath>
      </defs>
      {/* radar rings */}
      {[0.25, 0.45, 0.65].map((r, i) => (<circle key={i} cx={cx} cy={cy} r={W * r} fill="none" stroke={C.blue} strokeOpacity={0.12} strokeDasharray="4 10" />))}
      <g transform={"rotate(" + sweep + " " + cx + " " + cy + ")"}><path d={"M" + cx + "," + cy + " L" + (cx + W * 0.65) + "," + cy + " A" + W * 0.65 + "," + W * 0.65 + " 0 0,0 " + (cx + W * 0.65 * Math.cos(0.5)) + "," + (cy - W * 0.65 * Math.sin(0.5)) + " Z"} fill={C.blue} opacity={0.07} /></g>
      <path d={d} fill="url(#lkfill)" stroke={edge} strokeWidth={4} filter="url(#glow)" />
      <g clipPath="url(#lkclip)" opacity={0.35}>{Array.from({ length: 40 }).map((_, i) => (<line key={i} x1={0} x2={W} y1={i * 22 + ((t * 30) % 22)} y2={i * 22 + ((t * 30) % 22)} stroke={C.ice} strokeOpacity={0.25} strokeWidth={1} />))}</g>
      {alert > 0 && <path d={d} fill={C.red} opacity={0.18 * alert * (0.6 + 0.4 * Math.sin(t * 9))} />}
      {/* outgoing capital arcs */}
      {targets.map(([tx, ty], i) => {
        const p = interpolate(arcs - i * 0.12, [0, 1], [0, 1], cl);
        if (p <= 0) return null;
        const mx = (cx + tx) / 2, my = Math.min(cy, ty) - 220;
        const len = 1600;
        return (<g key={i}><path d={"M" + cx + "," + cy + " Q" + mx + "," + my + " " + tx + "," + ty} fill="none" stroke={C.red} strokeWidth={3.5} strokeDasharray={len} strokeDashoffset={len * (1 - p)} filter="url(#glow)" opacity={0.9} /></g>);
      })}
      <circle cx={cx} cy={cy} r={10 + 60 * pulse} fill="none" stroke={C.red} strokeWidth={3} opacity={1 - pulse} />
      <circle cx={cx} cy={cy} r={9} fill={C.red} filter="url(#glow)" />
      <g transform={"translate(" + (cx + 22) + "," + (cy - 18) + ")"}>
        <rect x={0} y={-22} width={200} height={36} fill="#000" stroke={C.slateEdge} />
        <text x={12} y={4} fill={C.text} fontFamily={F.hud} fontSize={20} letterSpacing={3}>COLOMBO</text>
      </g>
    </svg>
  );
};

// ---------- HUD card ----------
const Card: React.FC<{ kind: "red" | "dark" | "green"; tag: string; title: string; sub?: string; t: number; delay?: number; width?: number; children?: React.ReactNode }> = ({ kind, tag, title, sub, t, delay = 0, width = 900, children }) => {
  const f = Math.max(0, (t - delay) * FPS);
  const sp = spring({ frame: f, fps: FPS, config: { damping: 16, stiffness: 140 } });
  const flick = f < 6 ? (Math.floor(f) % 2 ? 0.3 : 1) : 1;
  const bg = kind === "red" ? "linear-gradient(180deg,#7a1014 0%," + C.redCard + " 55%,#4a080a 100%)" : kind === "green" ? "linear-gradient(180deg,#0d2a12,#06170a)" : "linear-gradient(180deg,#1b1e25," + C.slate + ")";
  const edge = kind === "red" ? C.redEdge : kind === "green" ? "#2a7a33" : C.slateEdge;
  return (
    <div style={{ width, opacity: sp * flick, transform: "translateY(" + (1 - sp) * 60 + "px) scaleX(" + (0.85 + 0.15 * sp) + ")", background: bg, border: "2px solid " + edge, boxShadow: "0 0 40px " + (kind === "red" ? "rgba(224,53,60,0.35)" : kind === "green" ? "rgba(46,211,46,0.25)" : "rgba(68,114,179,0.25)"), padding: "18px 26px 16px", fontFamily: F.body, color: C.text, position: "relative" }}>
      <div style={{ fontFamily: F.hud, fontSize: 18, letterSpacing: 5, opacity: 0.85, display: "flex", alignItems: "center", gap: 10 }}><span style={{ width: 10, height: 10, borderRadius: 5, background: kind === "green" ? C.green : C.red, opacity: Math.sin(t * 10) > 0 ? 1 : 0.3 }} />{tag}</div>
      <div style={{ height: 2, background: "rgba(255,255,255,0.25)", margin: "12px 0" }} />
      <div style={{ fontFamily: F.cap, fontSize: 40, letterSpacing: 4, fontWeight: 700 }}>{title}</div>
      {sub && <div style={{ fontSize: 28, marginTop: 8, opacity: 0.95 }}>{sub}</div>}
      {children}
      <div style={{ display: "flex", justifyContent: "space-between", fontFamily: F.mono, fontSize: 15, opacity: 0.6, marginTop: 14, letterSpacing: 2 }}><span>CSE // OPS ROOM</span><span>{D.asOf}</span></div>
    </div>
  );
};

const Counter: React.FC<{ to: number; t: number; dur?: number; dec?: number; prefix?: string; suffix?: string; style?: React.CSSProperties }> = ({ to, t, dur = 1.2, dec = 0, prefix = "", suffix = "", style }) => {
  const p = interpolate(t, [0, dur], [0, 1], { ...cl, easing: Easing.out(Easing.cubic) });
  return <span style={style}>{prefix}{fmt(to * p, dec)}{suffix}</span>;
};

// ---------- scenes ----------
const Foreign: React.FC<{ t: number }> = ({ t }) => {
  const sell = D.fSell / 1e6, buy = D.fBuy / 1e6, net = buy - sell;
  const bw = (v: number, d: number) => interpolate(t - d, [0, 1], [0, v / sell], { ...cl, easing: Easing.out(Easing.cubic) }) * 640;
  return (
    <Card kind="red" tag="BREAKING // FOREIGN FLOW" title="CAPITAL OUTFLOW" sub="Foreign trading, Colombo Stock Exchange" t={t}>
      <div style={{ marginTop: 22, fontFamily: F.mono, fontSize: 28 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 16, marginBottom: 14 }}><span style={{ width: 120 }}>SOLD</span><div style={{ height: 34, width: bw(sell, 0.3), background: C.red, boxShadow: "0 0 18px " + C.red }} /><span>{fmt(sell * Math.min(1, Math.max(0, t - 0.3)), 0)}M</span></div>
        <div style={{ display: "flex", alignItems: "center", gap: 16 }}><span style={{ width: 120 }}>BOUGHT</span><div style={{ height: 34, width: bw(buy, 1.6), background: C.green, boxShadow: "0 0 18px " + C.green }} /><span>{fmt(buy * Math.min(1, Math.max(0, t - 1.6)), 0)}M</span></div>
        <div style={{ marginTop: 22, fontFamily: F.cap, fontSize: 52, color: "#fff", textShadow: "0 0 24px " + C.red, opacity: t > 3.4 ? 1 : 0 }}>NET <Counter to={net} t={t - 3.4} dec={1} prefix="LKR " suffix="M" /></div>
      </div>
    </Card>
  );
};

const Aspi: React.FC<{ t: number }> = ({ t }) => {
  const pts = D.chart as number[]; const W = 840, H = 330;
  const lo = Math.min(...pts, D.aspi.lo) - 5, hi = Math.max(...pts, D.aspi.hi) + 5;
  const prev = D.aspi.v - D.aspi.ch;
  const y = (v: number) => H - ((v - lo) / (hi - lo)) * H;
  const p = interpolate(t, [0.2, 3.2], [0, 1], { ...cl, easing: Easing.inOut(Easing.quad) });
  const n = Math.max(2, Math.floor(pts.length * p));
  const path = pts.slice(0, n).map((v, i) => (i ? "L" : "M") + ((i / (pts.length - 1)) * W).toFixed(1) + "," + y(v).toFixed(1)).join(" ");
  const lx = ((n - 1) / (pts.length - 1)) * W, ly = y(pts[n - 1]);
  const sl = t > 6.1;
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 24, alignItems: "center" }}>
      <Card kind="dark" tag="INTEL UPDATE // INDEX" title={"ASPI  " + fmt(D.aspi.v)} sub={"+" + fmt(D.aspi.ch) + " pts (+" + fmt(D.aspi.pct) + "%)  intraday 09:30-14:30"} t={t}>
        <svg width={W} height={H + 40} style={{ marginTop: 16, overflow: "visible" }}>
          {[0, 1, 2, 3].map((i) => (<line key={i} x1={0} x2={W} y1={(H / 3) * i} y2={(H / 3) * i} stroke="#ffffff" strokeOpacity={0.08} />))}
          <line x1={0} x2={W} y1={y(prev)} y2={y(prev)} stroke={C.amber} strokeDasharray="8 8" strokeOpacity={0.8} />
          <text x={W - 4} y={y(prev) + 26} textAnchor="end" fill={C.amber} fontFamily={F.mono} fontSize={18}>PREV {fmt(prev)}</text>
          <path d={path + " L" + lx + "," + H + " L0," + H + " Z"} fill="rgba(46,211,46,0.10)" />
          <path d={path} fill="none" stroke={C.green} strokeWidth={4} style={{ filter: "drop-shadow(0 0 8px #2ED32E)" }} />
          <circle cx={lx} cy={ly} r={9} fill="#fff" style={{ filter: "drop-shadow(0 0 10px #2ED32E)" }} />
          <text x={0} y={H + 32} fill={C.steel} fontFamily={F.mono} fontSize={18}>H {fmt(D.aspi.hi)}  L {fmt(D.aspi.lo)}</text>
        </svg>
      </Card>
      {sl && <Card kind="dark" tag="S&P SL20" title={fmt(D.snp.v)} sub={fmt(D.snp.ch) + " pts (" + fmt(D.snp.pct) + "%)  FLAT"} t={t - 6.1} width={900} />}
    </div>
  );
};

const Turnover: React.FC<{ t: number }> = ({ t }) => {
  const secs = D.sectors as { name: string; pct: number }[];
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 22, alignItems: "center" }}>
      <Card kind="dark" tag="MARKET ACTIVITY" title="TURNOVER" t={t}>
        <div style={{ fontFamily: F.cap, fontSize: 64, marginTop: 10, textShadow: "0 0 20px " + C.blue }}><Counter to={D.turnover / 1e9} t={t} dec={2} prefix="LKR " suffix="B" /></div>
        <div style={{ fontFamily: F.mono, fontSize: 24, opacity: 0.8, marginTop: 6 }}>{fmt(D.trades, 0)} TRADES  //  {fmt(D.shareVol / 1e6, 1)}M SHARES</div>
      </Card>
      <div style={{ width: 900, display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 8 }}>
        {secs.map((s, i) => {
          const a = interpolate(t - 0.4 - i * 0.04, [0, 0.25], [0, 1], cl);
          const k = Math.min(1, Math.abs(s.pct) / 2.5);
          const col = s.pct > 0 ? "rgba(46,211,46," + (0.15 + 0.6 * k) + ")" : s.pct < 0 ? "rgba(224,53,60," + (0.25 + 0.6 * k) + ")" : "rgba(100,110,126,0.3)";
          return (<div key={i} style={{ opacity: a, background: col, border: "1px solid rgba(255,255,255,0.15)", padding: "8px 8px", height: 74, fontFamily: F.body, color: "#fff" }}><div style={{ fontSize: 17, lineHeight: 1.05, height: 36, overflow: "hidden", textTransform: "uppercase" }}>{s.name}</div><div style={{ fontFamily: F.mono, fontSize: 22, fontWeight: 700 }}>{(s.pct > 0 ? "+" : "") + s.pct.toFixed(2)}%</div></div>);
        })}
      </div>
      <div style={{ fontFamily: F.hud, fontSize: 16, letterSpacing: 4, color: C.steel }}>SECTOR HEAT // S&P/CSE INDUSTRY GROUPS</div>
    </div>
  );
};

const Movers: React.FC<{ t: number; up: boolean }> = ({ t, up }) => {
  const rows = (up ? D.gainers : D.losers) as { sym: string; name: string; px: number; pct: number }[];
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 20, alignItems: "center" }}>
      {rows.map((r, i) => (
        <Card key={i} kind={up ? "green" : "red"} tag={(up ? "TOP GAINER #" : "ALERT // TOP LOSER #") + (i + 1)} title={r.sym + "   " + (r.pct > 0 ? "+" : "") + r.pct.toFixed(2) + "%"} sub={r.name + "  //  LKR " + fmt(r.px)} t={t} delay={i * (up ? 0.9 : 0.7)}>
          {up && i === 0 && <div style={{ marginTop: 10, display: "inline-block", fontFamily: F.hud, fontSize: 20, letterSpacing: 3, background: C.amber, color: "#000", padding: "4px 12px" }}>CSE NOTICE: TRADING HALT LIFTED</div>}
        </Card>
      ))}
    </div>
  );
};

const Active: React.FC<{ t: number }> = ({ t }) => {
  const rows = D.active as { sym: string; name: string; to: number }[];
  const sum = rows.reduce((a, b) => a + b.to, 0);
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 20, alignItems: "center" }}>
      {rows.map((r, i) => (
        <Card key={i} kind="dark" tag={"CONCENTRATION // #" + (i + 1) + " BY TURNOVER"} title={r.sym} sub={r.name} t={t} delay={i * 0.8}>
          <div style={{ display: "flex", alignItems: "center", gap: 16, marginTop: 14 }}>
            <div style={{ height: 26, width: interpolate(t - i * 0.8, [0.2, 1.2], [0, (r.to / rows[0].to) * 560], cl), background: C.blue, boxShadow: "0 0 16px " + C.blue }} />
            <span style={{ fontFamily: F.mono, fontSize: 28 }}>LKR {fmt(r.to / 1e6, 1)}M</span>
          </div>
        </Card>
      ))}
      <div style={{ fontFamily: F.cap, fontSize: 34, color: C.text, opacity: t > 2.4 ? 1 : 0, textShadow: "0 0 16px " + C.blue }}>COMBINED  LKR {fmt(sum / 1e6, 1)}M</div>
    </div>
  );
};

// ---------- caption (role label + typed text) ----------
const Caption: React.FC<{ time: number }> = ({ time }) => {
  const cur = [...L].reverse().find((l) => time >= l.start - 0.05 && time < l.start + l.dur + 0.5);
  if (!cur) return null;
  const local = time - cur.start;
  const typeDur = Math.min(cur.dur * 0.6, cur.cap.length * 0.035);
  const n = Math.floor(interpolate(local, [0, typeDur], [0, cur.cap.length], cl));
  const roleCol = cur.role === "COMMANDER" ? C.red : C.green;
  const cursor = Math.floor(time * 3) % 2 === 0;
  return (
    <div style={{ position: "absolute", top: 170, left: 60, right: 60, display: "flex", flexDirection: "column", alignItems: "center" }}>
      <div style={{ fontFamily: F.hud, fontWeight: 700, fontSize: 30, letterSpacing: 8, color: roleCol, background: "rgba(0,0,0,0.85)", padding: "6px 18px", textShadow: "0 0 14px " + roleCol }}>{cur.role}</div>
      <div style={{ marginTop: 10, background: "rgba(0,0,0,0.82)", padding: "14px 22px", fontFamily: F.cap, fontSize: 40, lineHeight: 1.38, letterSpacing: 2, color: C.text, textTransform: "uppercase", textAlign: "center", maxWidth: 960, minHeight: 60 }}>
        {cur.cap.slice(0, n)}<span style={{ opacity: cursor ? 1 : 0, color: roleCol }}>{"\u2588"}</span>
      </div>
    </div>
  );
};

// ---------- main ----------
export const Main: React.FC = () => {
  const frame = useCurrentFrame();
  const time = frame / FPS;
  const scene = [...sceneOrder].reverse().find((s) => time >= sceneStart[s])!;
  const st = time - sceneStart[scene];
  const cut = sceneOrder.filter((s) => s !== "hook").some((s) => Math.abs(time - sceneStart[s]) < 0.14);
  const zoom = 1.04 + 0.03 * Math.sin(time * 0.35) + interpolate(st, [0, 0.5], [0.08, 0], { ...cl, easing: Easing.out(Easing.cubic) });
  const driftX = 14 * Math.sin(time * 0.27), driftY = 10 * Math.cos(time * 0.21);
  const alert = scene === "losers" ? 1 : scene === "foreign" ? 0.6 : 0;
  const mapBig = scene === "hook";
  const mapOp = mapBig ? 1 : 0.28;
  const intro = interpolate(time, [0, 0.2, 3.2, 3.8], [0, 1, 1, 0], cl);
  const tick = (D.ann as string[]).join("     ///     ");
  const endCard = interpolate(time, [T.total - 2.2, T.total - 1.6], [0, 1], cl);
  const shake = cut ? (random("s" + frame) - 0.5) * 18 : 0;
  return (
    <AbsoluteFill style={{ background: C.bg, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: "translate(" + (driftX + shake) + "px," + driftY + "px) scale(" + zoom + ")" }}>
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #0a1426 0%, " + C.navy + " 45%, #000 80%)" }} />
        <AbsoluteFill style={{ backgroundImage: "linear-gradient(" + C.grid + " 2px, transparent 2px), linear-gradient(90deg, " + C.grid + " 2px, transparent 2px)", backgroundSize: "90px 90px", backgroundPosition: "0 " + ((time * 12) % 90) + "px", opacity: 0.9 }} />
        {alert > 0 && <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, rgba(120,10,14," + (0.10 + 0.08 * Math.sin(time * 8)) * alert + ") 0%, transparent 70%)" }} />}
        <div style={{ position: "absolute", left: 0, top: mapBig ? 520 : 470, width: 1080, height: mapBig ? 1000 : 1150, opacity: mapOp }}>
          <MapLK t={time} W={1080} H={mapBig ? 1000 : 1150} alert={alert} arcs={scene === "hook" ? interpolate(time, [1.2, 4.5], [0, 1.5], cl) : scene === "foreign" ? 1.5 : 0} />
        </div>
        <div style={{ position: "absolute", top: 560, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
          {scene === "foreign" && <Foreign t={st} />}
          {scene === "aspi" && <Aspi t={st} />}
          {scene === "turnover" && <Turnover t={st} />}
          {scene === "gainers" && <Movers t={st} up />}
          {scene === "losers" && <Movers t={st} up={false} />}
          {scene === "active" && <Active t={st} />}
          {scene === "outro" && <Card kind="dark" tag="WATCHLIST // NEXT SESSION 09:30 SLT" title="TRACK AT OPEN" t={st}>
            <div style={{ fontFamily: F.mono, fontSize: 28, marginTop: 14, lineHeight: 1.7 }}>
              <div><span style={{ color: C.red }}>■</span> FOREIGN NET FLOW  (TODAY LKR {fmt((D.fBuy - D.fSell) / 1e6, 1)}M)</div>
              <div><span style={{ color: C.green }}>■</span> ASPI vs {fmt(D.aspi.v)}</div>
              <div><span style={{ color: C.amber }}>■</span> MDL AFTER TRADING HALT LIFTED</div>
            </div>
          </Card>}
        </div>
      </AbsoluteFill>
      {/* intro title */}
      <div style={{ position: "absolute", top: 1180, left: 110, opacity: intro, fontFamily: F.mono, color: C.green, textShadow: "0 0 18px " + C.green }}>
        <div style={{ fontSize: 34, color: "#fff" }}>15/12/2026</div>
        <div style={{ fontSize: 54, fontWeight: 700, letterSpacing: 3 }}>{"CSE OPERATIONS ROOM".slice(0, Math.floor(interpolate(time, [0.2, 1.4], [0, 19], cl)))}</div>
        <div style={{ fontSize: 54, fontWeight: 700, letterSpacing: 3 }}>{"MARKET CLOSE".slice(0, Math.floor(interpolate(time, [1.2, 2.0], [0, 12], cl)))}</div>
      </div>
      {/* corner HUD */}
      <div style={{ position: "absolute", top: 70, left: 60, fontFamily: F.hud, fontSize: 20, letterSpacing: 4, color: C.text, opacity: 0.85, display: "flex", gap: 12, alignItems: "center" }}><span style={{ width: 14, height: 14, borderRadius: 7, background: C.red, opacity: Math.floor(time * 2) % 2 ? 1 : 0.2 }} />CSE // OPS ROOM</div>
      <div style={{ position: "absolute", top: 70, right: 60, fontFamily: F.mono, fontSize: 20, letterSpacing: 2, color: C.amber, opacity: 0.9 }}>MARKET CLOSED // 14:30 SLT</div>
      {[[40, 40, "0 0"], [1040, 40, "100% 0"], [40, 1880, "0 100%"], [1040, 1880, "100% 100%"]].map(([x, y], i) => (<div key={i} style={{ position: "absolute", left: (x as number) - 30, top: (y as number) - 30, width: 60, height: 60, borderLeft: i % 2 === 0 ? "3px solid " + C.blue : undefined, borderRight: i % 2 ? "3px solid " + C.blue : undefined, borderTop: i < 2 ? "3px solid " + C.blue : undefined, borderBottom: i >= 2 ? "3px solid " + C.blue : undefined, opacity: 0.6 }} />))}
      <Caption time={time} />
      {/* live ticker + disclaimer (kept above the phone UI zone) */}
      <div style={{ position: "absolute", top: 1530, left: 0, right: 0, height: 46, background: "rgba(0,0,0,0.85)", borderTop: "1px solid " + C.slateEdge, borderBottom: "1px solid " + C.slateEdge, overflow: "hidden", display: "flex", alignItems: "center" }}>
        <div style={{ background: C.red, color: "#fff", fontFamily: F.hud, fontSize: 18, letterSpacing: 3, padding: "12px 14px", zIndex: 2 }}>CSE FEED</div>
        <div style={{ whiteSpace: "nowrap", fontFamily: F.mono, fontSize: 20, color: C.text, transform: "translateX(" + (1080 - time * 140) + "px)" }}>{tick}</div>
      </div>
      <div style={{ position: "absolute", top: 1590, left: 0, right: 0, textAlign: "center", fontFamily: F.mono, fontSize: 24, color: "#9aa3b2", letterSpacing: 1 }}>NOT FINANCIAL ADVICE // DATA: CSE.LK // {D.asOf}</div>
      <div style={{ position: "absolute", top: 1630, left: 340, width: 400, height: 3, background: "rgba(255,255,255,0.15)" }}><div style={{ width: (time / T.total) * 400, height: 3, background: "#fff" }} /></div>
      {/* end card */}
      {endCard > 0 && <AbsoluteFill style={{ background: "rgba(0,0,0," + 0.85 * endCard + ")", alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 20, opacity: endCard }}>
        <div style={{ fontFamily: F.cap, fontSize: 52, color: C.green, textShadow: "0 0 24px " + C.green, letterSpacing: 4 }}>MONITORING</div>
        <div style={{ fontFamily: F.cap, fontSize: 40, color: C.text, letterSpacing: 4 }}>ALL SECTORS</div>
        <div style={{ fontFamily: F.hud, fontSize: 26, color: C.steel, letterSpacing: 5, marginTop: 30 }}>NEXT BRIEFING: TOMORROW 14:30 SLT</div>
      </AbsoluteFill>}
      {/* scanlines, vignette, glitch */}
      <AbsoluteFill style={{ backgroundImage: "repeating-linear-gradient(0deg, rgba(0,0,0,0.28) 0px, rgba(0,0,0,0.28) 2px, transparent 2px, transparent 5px)", pointerEvents: "none" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, transparent 55%, rgba(0,0,0,0.75) 100%)" }} />
      {cut && <AbsoluteFill style={{ background: "rgba(158,195,255,0.08)", mixBlendMode: "screen", transform: "translateX(" + shake * 2 + "px)" }} />}
      <AbsoluteFill style={{ opacity: 0.05 + 0.03 * random("n" + frame), background: "#fff", mixBlendMode: "overlay" }} />
    </AbsoluteFill>
  );
};
