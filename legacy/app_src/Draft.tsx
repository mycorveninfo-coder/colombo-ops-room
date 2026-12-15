import React from "react";
import { AbsoluteFill, useCurrentFrame, interpolate, spring, Easing, random } from "remotion";
import LKA from "./lka.json";
const FPS = 30;
const cl = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
const F = { cap: "Michroma, Orbitron, sans-serif", hud: "Orbitron, sans-serif", body: "'Chakra Petch', sans-serif", mono: "'JetBrains Mono', monospace" };
const fmt = (n: number, d = 2) => n.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
const PAL = {
  red: { acc: "#E0353C", deep: "#6b0d0f", edge: "#8a2a2e", rgb: "224,53,60", up: "#2ED32E", bg: "#0a1426", cardTop: "#7a1014", cardBot: "#4a080a", cmdCol: "#E0353C" },
  green: { acc: "#19E68C", deep: "#0a4a3a", edge: "#1fa57a", rgb: "25,230,140", up: "#19E68C", bg: "#04231f", cardTop: "#0f6a50", cardBot: "#06382c", cmdCol: "#22d3ee" },
};
const DOWN = "#E0353C", AMBER = "#f2b33d", BLUE = "#4472b3", ICE = "#9ec3ff", TEXT = "#E8EEF2", SLATE = "#16181d", SEDGE = "#454e5d", STEEL = "#8d96a6";
const ring: number[][] = (LKA as any).features[0].geometry.coordinates[0];
const MW = 1080, MH = 600;
const proj = (lon: number, lat: number) => {
  const x0 = 79.5, x1 = 82.0, y0 = 5.8, y1 = 10.0, k = Math.cos((8 * Math.PI) / 180);
  const s = Math.min(MW / ((x1 - x0) * k), MH / (y1 - y0));
  return [(lon - x0) * k * s + (MW - (x1 - x0) * k * s) / 2, (y1 - lat) * s + (MH - (y1 - y0) * s) / 2];
};
const MapLK: React.FC<{ t: number; P: any; arcs: number; flow: "out" | "in" | "none"; label?: string }> = ({ t, P, arcs, flow, label }) => {
  const d = ring.map(([lo, la], i) => { const [x, y] = proj(lo, la); return (i ? "L" : "M") + x.toFixed(1) + "," + y.toFixed(1); }).join(" ") + "Z";
  const [cx, cy] = proj(79.86, 6.93);
  const pulse = (t * 1.2) % 1;
  const targets = [[40, 60], [1040, 40], [30, 330], [1050, 250], [300, 20], [800, 15], [1040, 520]];
  const col = flow === "in" ? P.acc : DOWN;
  return (
    <svg width={MW} height={MH} viewBox={"0 0 " + MW + " " + MH} style={{ overflow: "hidden" }}>
      <defs>
        <radialGradient id="lkfill" cx="50%" cy="55%" r="60%"><stop offset="0" stopColor="#13213a" /><stop offset="1" stopColor="#070b14" /></radialGradient>
        <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
      </defs>
      {[0.2, 0.34, 0.48].map((r, i) => (<circle key={i} cx={cx} cy={cy} r={MW * r} fill="none" stroke={BLUE} strokeOpacity={0.14} strokeDasharray="4 10" />))}
      <path d={d} fill="url(#lkfill)" stroke={flow === "none" ? BLUE : P.acc} strokeWidth={4} filter="url(#glow)" />
      {flow !== "none" && targets.map(([tx, ty], i) => {
        const p = interpolate(arcs - i * 0.1, [0, 1], [0, 1], cl);
        if (p <= 0) return null;
        const mx = (cx + tx) / 2, my = Math.min(cy, ty) - 90;
        const A = flow === "out" ? [cx, cy] : [tx, ty], B = flow === "out" ? [tx, ty] : [cx, cy];
        const path = "M" + A[0] + "," + A[1] + " Q" + mx + "," + my + " " + B[0] + "," + B[1];
        const u = (t * 0.55 + i * 0.17) % 1;
        const bx = (1 - u) * (1 - u) * A[0] + 2 * (1 - u) * u * mx + u * u * B[0];
        const by = (1 - u) * (1 - u) * A[1] + 2 * (1 - u) * u * my + u * u * B[1];
        return (<g key={i}><path d={path} fill="none" stroke={col} strokeWidth={3} strokeDasharray={1500} strokeDashoffset={1500 * (1 - p)} filter="url(#glow)" opacity={0.85} />
          {p >= 1 && <circle cx={bx} cy={by} r={7} fill="#fff" filter="url(#glow)" />}</g>);
      })}
      <circle cx={cx} cy={cy} r={10 + 55 * pulse} fill="none" stroke={col === DOWN && flow === "none" ? BLUE : col} strokeWidth={3} opacity={1 - pulse} />
      <circle cx={cx} cy={cy} r={9} fill={flow === "none" ? BLUE : col} filter="url(#glow)" />
      <g transform={"translate(" + (cx + 22) + "," + (cy - 14) + ")"}><rect x={0} y={-22} width={190} height={34} fill="#000" stroke={SEDGE} /><text x={12} y={2} fill={TEXT} fontFamily={F.hud} fontSize={20} letterSpacing={3}>COLOMBO</text></g>
      {label && <g><rect x={290} y={MH - 50} width={500} height={40} fill="rgba(0,0,0,0.8)" stroke={col} /><text x={540} y={MH - 22} textAnchor="middle" fill={col} fontFamily={F.hud} fontSize={22} letterSpacing={4}>{label}</text></g>}
    </svg>
  );
};
type CK = "acc" | "slate" | "up" | "down";
const Card: React.FC<{ kind: CK; P: any; tag: string; t: number; delay?: number; width?: number; asOf: string; children?: React.ReactNode }> = ({ kind, P, tag, t, delay = 0, width = 920, asOf, children }) => {
  const f = Math.max(0, (t - delay) * FPS);
  const sp = spring({ frame: f, fps: FPS, config: { damping: 16, stiffness: 150 } });
  const flick = f < 5 ? (Math.floor(f) % 2 ? 0.3 : 1) : 1;
  const bgs: any = { acc: "linear-gradient(180deg," + P.cardTop + "," + P.deep + " 55%," + P.cardBot + ")", slate: "linear-gradient(180deg,#1b1e25," + SLATE + ")", up: "linear-gradient(180deg,#0d2a12,#06170a)", down: "linear-gradient(180deg,#7a1014,#4a080a)" };
  const edges: any = { acc: P.edge, slate: SEDGE, up: "#2a7a33", down: "#8a2a2e" };
  const dot = kind === "up" ? P.up : kind === "acc" ? P.acc : DOWN;
  return (
    <div style={{ width, opacity: sp * flick, transform: "translateY(" + (1 - sp) * 50 + "px)", background: bgs[kind], border: "2px solid " + edges[kind], boxShadow: "0 0 36px rgba(" + (kind === "acc" ? P.rgb : kind === "up" ? "46,211,46" : kind === "down" ? "224,53,60" : "68,114,179") + ",0.35)", padding: "18px 26px 14px", fontFamily: F.body, color: TEXT }}>
      <div style={{ fontFamily: F.hud, fontSize: 20, letterSpacing: 5, display: "flex", alignItems: "center", gap: 10 }}><span style={{ width: 12, height: 12, borderRadius: 6, background: dot, opacity: Math.sin(t * 10) > 0 ? 1 : 0.3 }} />{tag}</div>
      <div style={{ height: 2, background: "rgba(255,255,255,0.25)", margin: "10px 0" }} />
      {children}
      <div style={{ display: "flex", justifyContent: "space-between", fontFamily: F.mono, fontSize: 18, opacity: 0.65, marginTop: 10, letterSpacing: 2 }}><span>CSE // OPS ROOM</span><span>{asOf}</span></div>
    </div>
  );
};
const dirCol = (dir: number, P: any) => (dir > 0 ? P.up : dir < 0 ? DOWN : STEEL);
export const Draft: React.FC<any> = (T) => {
  const frame = useCurrentFrame();
  const time = frame / FPS;
  const P = (PAL as any)[T.mode];
  const green = T.mode === "green";
  const shots: any[] = T.shots, lines: any[] = T.lines, D = T.data, asOf = T.asOf;
  const S = [...shots].reverse().find((s) => time >= s.start) || shots[0];
  const st = time - S.start;
  const pl = S.payload;
  const lineT = (li: number) => lines[S.lines[li]].start - S.start;
  const cut = S.id !== shots[0].id && st < 0.14;
  const shake = cut ? (random("s" + frame) - 0.5) * 16 : 0;
  const zoom = 1.03 + 0.02 * Math.sin(time * 0.4) + interpolate(st, [0, 0.4], [0.06, 0], { ...cl, easing: Easing.out(Easing.cubic) });
  const alert = !green && (S.type === "hook" || S.id === "flow") ? 1 : 0;
  const flow: "out" | "in" | "none" = S.type === "hook" ? pl.flow : S.type === "map" ? pl.flow : green ? "in" : "none";
  const arcs = S.type === "hook" || S.type === "map" ? interpolate(st, [0.3, 2.2], [0, 1.6], cl) : flow !== "none" ? 1.6 : 0;
  const showMap = S.type !== "grid" && S.type !== "end";
  // caption
  const cur = [...lines].reverse().find((l) => time >= l.start - 0.05 && time < l.start + l.dur + 0.55);
  let cap: any = null;
  if (cur && S.type !== "end") {
    const loc = time - cur.start, n = Math.floor(interpolate(loc, [0, Math.min(cur.dur * 0.6, cur.cap.length * 0.03)], [0, cur.cap.length], cl));
    const rc = cur.role === "COMMANDER" ? P.cmdCol : "#2ED32E";
    cap = (<div style={{ position: "absolute", top: 110, left: 50, right: 50, display: "flex", flexDirection: "column", alignItems: "center" }}>
      <div style={{ fontFamily: F.hud, fontWeight: 700, fontSize: 30, letterSpacing: 8, color: rc, background: "rgba(0,0,0,0.85)", padding: "4px 16px", textShadow: "0 0 12px " + rc }}>{cur.role}</div>
      <div style={{ marginTop: 8, background: "rgba(0,0,0,0.82)", padding: "12px 20px", fontFamily: F.cap, fontSize: 40, lineHeight: 1.35, letterSpacing: 2, color: TEXT, textTransform: "uppercase", textAlign: "center", maxWidth: 980 }}>{cur.cap.slice(0, n)}<span style={{ color: rc, opacity: Math.floor(time * 3) % 2 ? 0 : 1 }}>{"\u2588"}</span></div></div>);
  }
  const bigVal = (txt: string, col: string, size: number) => (<div style={{ fontFamily: F.cap, fontSize: size, fontWeight: 700, color: "#fff", textShadow: "0 0 28px " + col + ", 0 0 6px " + col, marginTop: 6 }}>{txt}</div>);
  let body: any = null;
  if (S.type === "hook") {
    body = (<Card kind="acc" P={P} tag={"ALERT // " + pl.label} t={st} asOf={asOf}>{bigVal(pl.big, P.acc, 84)}<div style={{ fontFamily: F.mono, fontSize: 26, opacity: 0.85, marginTop: 8 }}>{pl.flow === "out" ? "FOREIGN NET FLOW // COLOMBO STOCK EXCHANGE" : "GAINERS // COLOMBO STOCK EXCHANGE"}</div></Card>);
  } else if (S.type === "flow") {
    const mx = Math.max(...pl.rows.map((r: any) => r.val));
    body = (<Card kind="acc" P={P} tag="BREAKING // FOREIGN FLOW" t={st} asOf={asOf}>
      <div style={{ fontFamily: F.cap, fontSize: 40, letterSpacing: 4 }}>CAPITAL OUTFLOW</div>
      <div style={{ marginTop: 20, fontFamily: F.mono, fontSize: 30 }}>
        {pl.rows.map((r: any, i: number) => { const p = interpolate(st - lineT(r.li), [0, 0.9], [0, 1], { ...cl, easing: Easing.out(Easing.cubic) }); const c = r.col === "up" ? P.up : DOWN; return (
          <div key={i} style={{ display: "flex", alignItems: "center", gap: 14, marginBottom: 16, opacity: st >= lineT(r.li) - 0.1 ? 1 : 0.15 }}><span style={{ width: 150 }}>{r.label}</span><div style={{ height: 36, width: (r.val / mx) * 480 * p, background: c, boxShadow: "0 0 18px " + c }} /><span style={{ fontWeight: 700 }}>{fmt(r.val * p, 1)}M</span></div>); })}
        <div style={{ marginTop: 10, fontFamily: F.cap, fontSize: 50, color: "#fff", textShadow: "0 0 24px " + DOWN, opacity: st > lineT(1) + 0.5 ? 1 : 0 }}>NET -LKR {fmt(Math.abs(pl.net), 1)}M</div>
      </div></Card>);
  } else if (S.type === "map") {
    body = null;
  } else if (S.type === "kpi") {
    const c = dirCol(pl.dir, P);
    const pts: number[] = D.chart; const W = 840, H = 260;
    const lo = Math.min(...pts, D.aspi.lo) - 5, hi = Math.max(...pts, D.aspi.hi) + 5, prev = D.aspi.v - D.aspi.ch;
    const y = (v: number) => H - ((v - lo) / (hi - lo)) * H;
    const p = interpolate(st, [0.2, 2.6], [0, 1], { ...cl, easing: Easing.inOut(Easing.quad) });
    const n = Math.max(2, Math.floor(pts.length * p));
    const path = pts.slice(0, n).map((v, i) => (i ? "L" : "M") + ((i / (pts.length - 1)) * W).toFixed(1) + "," + y(v).toFixed(1)).join(" ");
    body = (<Card kind="slate" P={P} tag={pl.tag} t={st} asOf={asOf}>
      <div style={{ display: "flex", alignItems: "baseline", gap: 24 }}><div style={{ fontFamily: F.cap, fontSize: 40, letterSpacing: 4 }}>{pl.title}</div></div>
      {bigVal(pl.value, c, 84)}
      <div style={{ fontFamily: F.mono, fontSize: 32, color: c, fontWeight: 700, marginTop: 6 }}>{pl.change}</div>
      {pl.chart && <svg width={W} height={H + 20} style={{ marginTop: 12 }}>
        <line x1={0} x2={W} y1={y(prev)} y2={y(prev)} stroke={AMBER} strokeDasharray="8 8" strokeOpacity={0.8} />
        <text x={W - 4} y={y(prev) - 8} textAnchor="end" fill={AMBER} fontFamily={F.mono} fontSize={20}>PREV CLOSE {fmt(prev)}</text>
        <path d={path} fill="none" stroke={c} strokeWidth={4} style={{ filter: "drop-shadow(0 0 8px " + c + ")" }} /></svg>}
    </Card>);
  } else if (S.type === "stat") {
    const pr = interpolate(st, [0, 1.2], [0, 1], { ...cl, easing: Easing.out(Easing.cubic) });
    body = (<Card kind="slate" P={P} tag={pl.tag} t={st} asOf={asOf}><div style={{ fontFamily: F.cap, fontSize: 40, letterSpacing: 4 }}>{pl.title}</div>{bigVal(pl.pre + fmt(pl.to * pr, 2) + pl.suf, BLUE, 96)}<div style={{ fontFamily: F.mono, fontSize: 28, opacity: 0.85, marginTop: 8 }}>{pl.sub}</div></Card>);
  } else if (S.type === "movers") {
    body = (<div style={{ display: "flex", flexDirection: "column", gap: 12 }}>{pl.rows.map((r: any, i: number) => {
      const a = spring({ frame: Math.max(0, (st - lineT(r.li) + 0.05) * FPS), fps: FPS, config: { damping: 16, stiffness: 150 } });
      const c = dirCol(r.dir, P); const bg = r.dir > 0 ? "linear-gradient(90deg,#0d2a12,#06170a)" : r.dir < 0 ? "linear-gradient(90deg,#4a080a,#2a0507)" : "linear-gradient(90deg,#1b1e25," + SLATE + ")";
      return (<div key={i} style={{ width: 940, height: 118, opacity: a, transform: "translateX(" + (1 - a) * 80 + "px)", background: bg, border: "2px solid " + c, boxShadow: "0 0 24px " + c + "55", display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0 26px", color: TEXT }}>
        <div><div style={{ fontFamily: F.cap, fontSize: 40, fontWeight: 700, letterSpacing: 3 }}>{r.sym}</div><div style={{ fontFamily: F.body, fontSize: 24, opacity: 0.85 }}>{r.name}</div></div>
        <div style={{ fontFamily: F.mono, fontSize: r.dir === 0 ? 32 : 52, fontWeight: 700, color: c, textShadow: "0 0 14px " + c }}>{r.main}</div></div>); })}</div>);
  } else if (S.type === "cmd") {
    const pu = 0.6 + 0.4 * Math.sin(time * 6);
    body = (<div style={{ width: 920, textAlign: "center", paddingTop: 60 }}>
      <div style={{ fontFamily: F.cap, fontSize: 56, color: P.cmdCol, textShadow: "0 0 28px " + P.cmdCol, letterSpacing: 5, opacity: pu }}>{pl.text}</div>
      {pl.small && <div style={{ fontFamily: F.hud, fontSize: 28, color: STEEL, letterSpacing: 6, marginTop: 24 }}>{pl.small}</div>}</div>);
  } else if (S.type === "grid") {
    body = null;
  } else if (S.type === "rank") {
    const c = dirCol(pl.dir, P); const k = Math.min(1, Math.abs(pl.pct) / 3);
    body = (<Card kind={pl.dir > 0 ? "up" : pl.dir < 0 ? "down" : "slate"} P={P} tag={pl.tag} t={st} asOf={asOf}>
      <div style={{ fontFamily: F.cap, fontSize: 46, letterSpacing: 3, lineHeight: 1.25, minHeight: 116 }}>{pl.name.toUpperCase()}</div>
      {bigVal(pl.value, c, 100)}
      {pl.dir !== 0 && <div style={{ marginTop: 18, height: 22, background: "rgba(255,255,255,0.08)", position: "relative" }}><div style={{ position: "absolute", left: pl.dir > 0 ? "50%" : (50 - 50 * k * interpolate(st, [0.2, 1.2], [0, 1], cl)) + "%", width: 50 * k * interpolate(st, [0.2, 1.2], [0, 1], cl) + "%", height: 22, background: c, boxShadow: "0 0 16px " + c }} /><div style={{ position: "absolute", left: "50%", top: -4, width: 2, height: 30, background: "#fff" }} /></div>}
    </Card>);
  }
  const gridEl = S.type === "grid" ? (() => { const tl: any[] = pl.tiles; return (<div style={{ position: "absolute", top: 350, left: 40, width: 1000 }}>
    <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 8 }}>{tl.map((x, i) => {
      const a = interpolate(st - 0.1 - i * 0.07, [0, 0.2], [0, 1], cl); const k = Math.min(1, Math.abs(x.pct) / 2.5);
      const col = x.pct > 0 ? (green ? "rgba(25,230,140," : "rgba(46,211,46,") + (0.18 + 0.6 * k) + ")" : x.pct < 0 ? "rgba(224,53,60," + (0.3 + 0.6 * k) + ")" : "rgba(100,110,126,0.35)";
      return (<div key={i} style={{ opacity: a, background: col, border: "1px solid rgba(255,255,255,0.2)", padding: "8px 10px", height: 128, color: "#fff" }}><div style={{ fontFamily: F.body, fontSize: 21, lineHeight: 1.05, height: 46, overflow: "hidden", textTransform: "uppercase" }}>{x.name}</div><div style={{ fontFamily: F.mono, fontSize: 38, fontWeight: 700 }}>{(x.pct > 0 ? "+" : "") + x.pct.toFixed(2)}%</div></div>); })}</div>
    <div style={{ marginTop: 26, textAlign: "center", fontFamily: F.cap, fontSize: 34, letterSpacing: 3, opacity: st > 1.5 ? 1 : 0 }}><span style={{ color: P.up }}>{pl.up} UP</span>  //  <span style={{ color: DOWN }}>{pl.dn} DOWN</span>  //  <span style={{ color: STEEL }}>{pl.fl} FLAT</span></div>
    <div style={{ marginTop: 14, textAlign: "center", fontFamily: F.hud, fontSize: 20, letterSpacing: 4, color: STEEL }}>SECTOR HEAT // S&P/CSE INDUSTRY GROUPS</div></div>); })() : null;
  const endAlpha = S.type === "end" ? interpolate(st, [0, 0.3], [0, 1], cl) : 0;
  const endEl = S.type === "end" ? (<AbsoluteFill style={{ opacity: endAlpha, background: "radial-gradient(ellipse at 50% 40%, " + P.bg + " 0%, #000 75%)", alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 26, paddingBottom: 220 }}>
    <div style={{ fontFamily: F.cap, fontSize: 60, color: P.acc, textShadow: "0 0 28px " + P.acc, letterSpacing: 4 }}>{pl.l1}</div>
    <div style={{ fontFamily: F.cap, fontSize: 52, color: "#fff", letterSpacing: 4 }}>{pl.l2}</div>
    <div style={{ fontFamily: F.mono, fontSize: 38, color: TEXT, letterSpacing: 4 }}>{pl.l3}</div>
    <div style={{ marginTop: 20, fontFamily: F.hud, fontSize: 34, letterSpacing: 5, color: "#000", background: P.acc, padding: "12px 28px", fontWeight: 700 }}>{pl.l4}</div>
    <div style={{ fontFamily: F.hud, fontSize: 36, letterSpacing: 6, color: "#fff", opacity: 0.55 + 0.45 * Math.sin(time * 5), marginTop: 10 }}>{pl.l5}</div>
    <div style={{ position: "absolute", bottom: 330, fontFamily: F.mono, fontSize: 24, color: STEEL, textAlign: "center", lineHeight: 1.6 }}>NOT FINANCIAL ADVICE<br />DATA: CSE.LK // {asOf}</div></AbsoluteFill>) : null;
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: "translate(" + (shake + 12 * Math.sin(time * 0.27)) + "px," + 8 * Math.cos(time * 0.21) + "px) scale(" + zoom + ")" }}>
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 35%, " + P.bg + " 0%, #03050c 45%, #000 80%)" }} />
        <AbsoluteFill style={{ backgroundImage: "linear-gradient(#0f1117 2px, transparent 2px), linear-gradient(90deg, #0f1117 2px, transparent 2px)", backgroundSize: "90px 90px", backgroundPosition: "0 " + ((time * 12) % 90) + "px" }} />
        {alert > 0 && <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, rgba(120,10,14," + (0.12 + 0.08 * Math.sin(time * 8)) + ") 0%, transparent 70%)" }} />}
        {green && <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, rgba(25,230,140," + (0.07 + 0.04 * Math.sin(time * 5)) + ") 0%, transparent 70%)" }} />}
        {showMap && <div style={{ position: "absolute", left: 0, top: 340, width: MW, height: MH }}><MapLK t={time} P={P} arcs={arcs} flow={flow} label={S.type === "map" ? pl.label : undefined} /></div>}
        {body && <div style={{ position: "absolute", top: 960, left: 0, right: 0, display: "flex", justifyContent: "center" }}>{body}</div>}
        {gridEl}
      </AbsoluteFill>
      <div style={{ position: "absolute", top: 60, left: 50, fontFamily: F.hud, fontSize: 22, letterSpacing: 4, color: TEXT, display: "flex", gap: 12, alignItems: "center" }}><span style={{ width: 14, height: 14, borderRadius: 7, background: P.acc, opacity: Math.floor(time * 2) % 2 ? 1 : 0.25 }} />CSE // OPS ROOM</div>
      <div style={{ position: "absolute", top: 60, right: 50, fontFamily: F.mono, fontSize: 22, color: AMBER }}>{T.name.indexOf("green") === 0 ? "GREEN MODE PREVIEW" : "MARKET CLOSED // 14:30 SLT"}</div>
      {cap}
      {S.type !== "end" && <div style={{ position: "absolute", top: 1570, left: 0, right: 0, textAlign: "center", fontFamily: F.mono, fontSize: 24, color: STEEL, lineHeight: 1.5 }}>{green ? "STYLE DEMO WITH REAL 15 DEC DATA. TODAY'S FOREIGN FLOW WAS AN OUTFLOW." : ""}<br />NOT FINANCIAL ADVICE // DATA: CSE.LK // {asOf}</div>}
      {S.type !== "end" && <div style={{ position: "absolute", top: 1660, left: 340, width: 400, height: 3, background: "rgba(255,255,255,0.15)" }}><div style={{ width: (time / T.total) * 400, height: 3, background: "#fff" }} /></div>}
      {endEl}
      <AbsoluteFill style={{ backgroundImage: "repeating-linear-gradient(0deg, rgba(0,0,0,0.25) 0px, rgba(0,0,0,0.25) 2px, transparent 2px, transparent 5px)" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, transparent 55%, rgba(0,0,0,0.7) 100%)" }} />
      {cut && <AbsoluteFill style={{ background: "rgba(158,195,255,0.08)", mixBlendMode: "screen" }} />}
    </AbsoluteFill>
  );
};
