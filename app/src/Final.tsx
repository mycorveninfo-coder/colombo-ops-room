import React from "react";
import { AbsoluteFill, useCurrentFrame, interpolate, spring, Easing, random } from "remotion";
import LKA from "./lka.json";
import LAND from "./land.json";
// ALL look constants come from the locked config (config/locked_config.json). Do not hard-code colours/fonts/positions here.
import CFG from "../../config/locked_config.json";
const ST: any = (CFG as any).style, CO = ST.colors, LY = ST.layout, MO = ST.motion;
const FPS = 30;
const cl = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };
const F = ST.fonts;
const fmt = (n: number, d = 2) => n.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
const PAL: any = ST.mode_palette;
const UP = CO.up, DOWN = CO.down, FLAT = CO.flat, AMBER = CO.amber, BLUE = CO.blue, ICE = CO.ice, TEXT = CO.text, SLATE = CO.slate, SEDGE = CO.slate_edge, STEEL = CO.steel;
const dcol = (d: number) => (d > 0 ? UP : d < 0 ? DOWN : FLAT);
const sgn = (x: number) => (Math.round(x * 100) > 0 ? 1 : Math.round(x * 100) < 0 ? -1 : 0);

// ---------- globe (orthographic, Natural Earth 110m land) ----------
const Globe: React.FC<{ lon0: number; lat0: number; R: number; cx: number; cy: number; acc: string; op: number }> = ({ lon0, lat0, R, cx, cy, acc, op }) => {
  const rad = Math.PI / 180, sl0 = Math.sin(lat0 * rad), cl0 = Math.cos(lat0 * rad);
  const pr = (lon: number, lat: number): [number, number, boolean] => {
    const la = lat * rad, dl = (lon - lon0) * rad;
    const cosc = sl0 * Math.sin(la) + cl0 * Math.cos(la) * Math.cos(dl);
    return [cx + R * Math.cos(la) * Math.sin(dl), cy - R * (cl0 * Math.sin(la) - sl0 * Math.cos(la) * Math.cos(dl)), cosc > 0];
  };
  const pathOf = (pts: number[][]) => { let d = "", pen = false; for (const [lo, la] of pts) { const [x, y, v] = pr(lo, la); if (!v) { pen = false; continue; } d += (pen ? "L" : "M") + x.toFixed(1) + "," + y.toFixed(1); pen = true; } return d; };
  const land = (LAND as any as number[][][]).map(pathOf).join(" ");
  const grat: string[] = [];
  for (let lo = -180; lo < 180; lo += 15) { const pts: number[][] = []; for (let la = -90; la <= 90; la += 5) pts.push([lo, la]); grat.push(pathOf(pts)); }
  for (let la = -75; la <= 75; la += 15) { const pts: number[][] = []; for (let lo = -180; lo <= 180; lo += 5) pts.push([lo, la]); grat.push(pathOf(pts)); }
  const lk = pathOf((LKA as any).features[0].geometry.coordinates[0]);
  const [sx, sy, sv] = pr(79.86, 6.93);
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0, opacity: op }}>
      <defs><radialGradient id="gl" cx="45%" cy="40%" r="60%"><stop offset="0" stopColor="#0d1a33" /><stop offset="1" stopColor="#02040a" /></radialGradient>
        <filter id="gg" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="14" /></filter></defs>
      <circle cx={cx} cy={cy} r={R + 6} fill="none" stroke={BLUE} strokeWidth={16} opacity={0.55} filter="url(#gg)" />
      <circle cx={cx} cy={cy} r={R} fill="url(#gl)" stroke={BLUE} strokeWidth={2} />
      <path d={grat.join(" ")} fill="none" stroke={ICE} strokeOpacity={0.12} strokeWidth={1.2} />
      <path d={land} fill="none" stroke="#7d8ca6" strokeOpacity={0.75} strokeWidth={1.6} />
      <path d={lk} fill={acc} fillOpacity={0.35} stroke={acc} strokeWidth={3} />
      {sv && <circle cx={sx} cy={sy} r={8} fill={acc} />}
    </svg>
  );
};

// ---------- Sri Lanka 3D map ----------
const ring: number[][] = (LKA as any).features[0].geometry.coordinates[0];
const MW = LY.map_w, MH = LY.map_h;
const proj = (lon: number, lat: number) => {
  const x0 = 79.5, x1 = 82.0, y0 = 5.8, y1 = 10.0, k = Math.cos((8 * Math.PI) / 180);
  const s = Math.min(MW / ((x1 - x0) * k), MH / (y1 - y0));
  return [(lon - x0) * k * s + (MW - (x1 - x0) * k * s) / 2, (y1 - lat) * s + (MH - (y1 - y0) * s) / 2];
};
const MAPD = ring.map(([lo, la], i) => { const [x, y] = proj(lo, la); return (i ? "L" : "M") + x.toFixed(1) + "," + y.toFixed(1); }).join(" ") + "Z";
const MapLK: React.FC<{ t: number; P: any; arcs: number; flow: string; edge: string }> = ({ t, P, arcs, flow, edge }) => {
  const [cx, cy] = proj(79.86, 6.93);
  const pulse = (t * 1.2) % 1, sweep = (t * 60) % 360;
  const targets = [[40, 60], [1040, 40], [30, 330], [1050, 250], [300, 20], [800, 15], [1040, 520]];
  const col = flow === "in" ? UP : DOWN;
  return (
    <svg width={MW} height={MH} viewBox={"0 0 " + MW + " " + MH} style={{ overflow: "visible" }}>
      <defs>
        <radialGradient id="lkfill" cx="50%" cy="55%" r="60%"><stop offset="0" stopColor="#13213a" /><stop offset="1" stopColor="#070b14" /></radialGradient>
        <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
        <clipPath id="lkc"><path d={MAPD} /></clipPath>
      </defs>
      {[0.2, 0.34, 0.48].map((r, i) => (<circle key={i} cx={cx} cy={cy} r={MW * r} fill="none" stroke={BLUE} strokeOpacity={0.16} strokeDasharray="4 10" />))}
      <g transform={"rotate(" + sweep + " " + cx + " " + cy + ")"}><path d={"M" + cx + "," + cy + " L" + (cx + 520) + "," + cy + " A520,520 0 0,0 " + (cx + 520 * Math.cos(0.45)) + "," + (cy - 520 * Math.sin(0.45)) + " Z"} fill={BLUE} opacity={0.08} /></g>
      <path d={MAPD} transform="translate(0,14)" fill="#02040a" opacity={0.9} />
      <path d={MAPD} fill="url(#lkfill)" stroke={edge} strokeWidth={4} filter="url(#glow)" />
      <g clipPath="url(#lkc)" opacity={0.35}>{Array.from({ length: 30 }).map((_, i) => (<line key={i} x1={0} x2={MW} y1={i * 22 + ((t * 30) % 22)} y2={i * 22 + ((t * 30) % 22)} stroke={ICE} strokeOpacity={0.3} />))}</g>
      {flow !== "none" && targets.map(([tx, ty], i) => {
        const p = interpolate(arcs - i * 0.1, [0, 1], [0, 1], cl);
        if (p <= 0) return null;
        const mx = (cx + tx) / 2, my = Math.min(cy, ty) - 90;
        const A = flow === "out" ? [cx, cy] : [tx, ty], B = flow === "out" ? [tx, ty] : [cx, cy];
        const u = (t * 0.55 + i * 0.17) % 1;
        const bx = (1 - u) * (1 - u) * A[0] + 2 * (1 - u) * u * mx + u * u * B[0], by = (1 - u) * (1 - u) * A[1] + 2 * (1 - u) * u * my + u * u * B[1];
        return (<g key={i}><path d={"M" + A[0] + "," + A[1] + " Q" + mx + "," + my + " " + B[0] + "," + B[1]} fill="none" stroke={col} strokeWidth={3.5} strokeDasharray={1500} strokeDashoffset={1500 * (1 - p)} filter="url(#glow)" opacity={0.9} />
          {p >= 1 && <circle cx={bx} cy={by} r={7} fill="#fff" filter="url(#glow)" />}</g>);
      })}
      <circle cx={cx} cy={cy} r={10 + 55 * pulse} fill="none" stroke={edge} strokeWidth={3} opacity={1 - pulse} />
      <circle cx={cx} cy={cy} r={9} fill={edge} filter="url(#glow)" />
      <g transform={"translate(" + (cx + 22) + "," + (cy - 14) + ")"}><rect x={0} y={-22} width={190} height={34} fill="#000" stroke={SEDGE} /><text x={12} y={2} fill={TEXT} fontFamily={F.hud} fontSize={20} letterSpacing={3}>COLOMBO</text></g>
    </svg>
  );
};

type CK = "acc" | "slate" | "up" | "down" | "flat";
const Card: React.FC<{ kind: CK; P: any; tag: string; t: number; delay?: number; width?: number; asOf: string; children?: React.ReactNode }> = ({ kind, P, tag, t, delay = 0, width = LY.card_width, asOf, children }) => {
  const f = Math.max(0, (t - delay) * FPS);
  const sp = spring({ frame: f, fps: FPS, config: { damping: 16, stiffness: 150 } });
  const flick = f < 5 ? (Math.floor(f) % 2 ? 0.3 : 1) : 1;
  const CB = ST.cards.bg, lg = (a: string[]) => "linear-gradient(180deg," + a[0] + "," + a[1] + ")";
  const bgs: any = { acc: "linear-gradient(180deg," + P.top + "," + P.deep + " 55%," + P.bot + ")", slate: lg(CB.slate), flat: lg(CB.flat), up: lg(CB.up), down: lg(CB.down) };
  const edges: any = { acc: P.edge, slate: SEDGE, flat: ST.cards.edge.flat, up: ST.cards.edge.up, down: ST.cards.edge.down };
  const glow: any = { acc: P.rgb, ...ST.cards.glow_rgb };
  const dot = kind === "up" ? UP : kind === "down" ? DOWN : kind === "acc" ? P.acc : FLAT;
  return (
    <div style={{ width, opacity: sp * flick, transform: "perspective(1400px) rotateX(" + (1 - sp) * 25 + "deg) translateY(" + (1 - sp) * 50 + "px)", background: bgs[kind], border: "2px solid " + edges[kind], boxShadow: "0 0 40px rgba(" + glow[kind] + ",0.38), inset 0 0 30px rgba(0,0,0,0.5)", padding: "18px 28px 14px", fontFamily: F.body, color: TEXT, position: "relative" }}>
      <div style={{ position: "absolute", left: -2, top: -2, width: 26, height: 26, borderLeft: "4px solid #fff", borderTop: "4px solid #fff", opacity: 0.7 }} />
      <div style={{ position: "absolute", right: -2, bottom: -2, width: 26, height: 26, borderRight: "4px solid #fff", borderBottom: "4px solid #fff", opacity: 0.7 }} />
      <div style={{ fontFamily: F.hud, fontSize: 21, letterSpacing: 5, display: "flex", alignItems: "center", gap: 10 }}><span style={{ width: 12, height: 12, borderRadius: 6, background: dot, opacity: Math.sin(t * 10) > 0 ? 1 : 0.3 }} />{tag}</div>
      <div style={{ height: 2, background: "rgba(255,255,255,0.25)", margin: "10px 0" }} />
      {children}
      <div style={{ display: "flex", justifyContent: "space-between", fontFamily: F.mono, fontSize: 18, opacity: 0.6, marginTop: 12, letterSpacing: 2 }}><span>CSE // OPS ROOM</span><span>{asOf}</span></div>
    </div>
  );
};
const Big: React.FC<{ txt: string; col: string; size: number }> = ({ txt, col, size }) => (<div style={{ fontFamily: F.cap, fontSize: size, fontWeight: 700, color: "#fff", textShadow: "0 0 30px " + col + ", 0 0 8px " + col, marginTop: 4, whiteSpace: "nowrap" }}>{txt}</div>);

export const Final: React.FC<any> = (T) => {
  const frame = useCurrentFrame();
  const time = frame / FPS;
  const P = PAL[T.mode];
  const shots: any[] = T.shots, lines: any[] = T.lines, D = T.data, asOf = T.asOf;
  const S = [...shots].reverse().find((s) => time >= s.start) || shots[0];
  const st = time - S.start, pl = S.payload;
  const lineT = (li: number) => (S.lines[li] !== undefined ? lines[S.lines[li]].start - S.start : 0);
  const cut = S.id !== shots[0].id && st < MO.camera.cut_flash_s;
  const shake = cut ? (random("s" + frame) - 0.5) * MO.camera.shake_px : 0;
  const zoom = MO.camera.base_zoom + MO.camera.breathe * Math.sin(time * 0.4) + interpolate(st, [0, MO.camera.punch_s], [MO.camera.punch_in, 0], { ...cl, easing: Easing.out(Easing.cubic) });
  const isHook = S.type === "hook";
  const red = T.mode === "red";
  const alert = isHook || S.id === "flow" ? (pl.dir < 0 || (S.id === "flow" && pl.net < 0) ? 1 : 0) : 0;
  const flow: string = isHook ? pl.flow : S.id === "flow" ? (pl.net < 0 ? "out" : "in") : "none";
  const arcs = isHook ? interpolate(st, [MO.arcs.start_after_s, MO.arcs.full_after_s], [0, MO.arcs.draw_to], cl) : flow !== "none" ? 1.6 : 0;
  const mapEdge = flow === "out" ? DOWN : flow === "in" ? UP : (S.type === "rank" || S.type === "kpi") ? dcol(pl.dir) : BLUE;
  // intro globe: zoom from orbit into Sri Lanka during first 2.6s of the video
  const GI = MO.globe_intro, EG = MO.end_globe;
  const gp = interpolate(time, [0, GI.duration_s], [0, 1], { ...cl, easing: Easing.inOut(Easing.cubic) });
  const globeOp = S.type === "end" ? 0 : interpolate(time, [GI.fade_start_s, GI.fade_end_s], [1, 0], cl);
  const mapIn = interpolate(time, [GI.fade_start_s, GI.fade_end_s], [0, 1], cl);
  const showMap = S.type !== "grid" && S.type !== "end";
  // caption
  const cur = [...lines].reverse().find((l) => time >= l.start - 0.05 && time < l.start + l.dur + 0.55);
  let cap: any = null;
  if (cur && S.type !== "end") {
    const loc = time - cur.start, n = Math.floor(interpolate(loc, [0, Math.min(cur.dur * 0.6, cur.cap.length * 0.03)], [0, cur.cap.length], cl));
    const rc = cur.role === "COMMANDER" ? DOWN : UP;
    const rcol = cur.role === "COMMANDER" ? (red ? CO.commander_label_red : CO.commander_label_green) : CO.operator_label;
    cap = (<div style={{ position: "absolute", top: LY.caption_top, left: 40, right: 40, display: "flex", flexDirection: "column", alignItems: "center" }}>
      <div style={{ fontFamily: F.hud, fontWeight: 700, fontSize: 30, letterSpacing: 8, color: rcol, background: "rgba(0,0,0,0.85)", padding: "4px 16px", textShadow: "0 0 12px " + rcol }}>{cur.role}</div>
      <div style={{ marginTop: 8, background: "rgba(0,0,0,0.84)", padding: "12px 22px", fontFamily: F.cap, fontSize: 38, lineHeight: 1.35, letterSpacing: 2, color: TEXT, textTransform: "uppercase", textAlign: "center", maxWidth: 1000, borderLeft: "3px solid " + rcol }}>{cur.cap.slice(0, n)}<span style={{ color: rcol, opacity: Math.floor(time * 3) % 2 ? 0 : 1 }}>{"\u2588"}</span></div></div>);
    void rc;
  }
  let body: any = null;
  if (isHook) {
    body = (<Card kind={pl.dir < 0 ? "down" : "up"} P={P} tag={"BREAKING // " + pl.label} t={st - 0.15} asOf={asOf}><Big txt={pl.big} col={dcol(pl.dir)} size={92} /><div style={{ fontFamily: F.mono, fontSize: 26, opacity: 0.9, marginTop: 8 }}>FOREIGN NET FLOW // COLOMBO STOCK EXCHANGE</div></Card>);
  } else if (S.type === "flow") {
    const mx = Math.max(...pl.rows.map((r: any) => r.val));
    body = (<Card kind={pl.net < 0 ? "down" : "up"} P={P} tag="BREAKING // FOREIGN FLOW" t={st} asOf={asOf}>
      <div style={{ fontFamily: F.cap, fontSize: 40, letterSpacing: 4 }}>{pl.title}</div>
      <div style={{ marginTop: 20, fontFamily: F.mono, fontSize: 32 }}>
        {pl.rows.map((r: any, i: number) => { const p = interpolate(st - lineT(r.li), [0, 0.9], [0, 1], { ...cl, easing: Easing.out(Easing.cubic) }); const c = dcol(r.dir); return (
          <div key={i} style={{ display: "flex", alignItems: "center", gap: 14, marginBottom: 16, opacity: st >= lineT(r.li) - 0.1 ? 1 : 0.15 }}><span style={{ width: 160 }}>{r.label}</span><div style={{ height: 38, width: (r.val / mx) * 440 * p, background: c, boxShadow: "0 0 18px " + c }} /><span style={{ fontWeight: 700 }}>{fmt(r.val * p, 1)}M</span></div>); })}
        <div style={{ marginTop: 8, fontFamily: F.cap, fontSize: 48, color: "#fff", textShadow: "0 0 24px " + dcol(pl.net), opacity: st > lineT(1) + 1.2 ? 1 : 0 }}>NET {pl.net < 0 ? "-" : "+"}LKR {fmt(Math.abs(pl.net), 1)}M</div>
      </div></Card>);
  } else if (S.type === "kpi") {
    const c = dcol(pl.dir);
    const pts: number[] = D.chart; const W = 860, H = 240;
    const lo = Math.min(...pts, D.aspi.lo) - 5, hi = Math.max(...pts, D.aspi.hi) + 5, prev = D.aspi.v - D.aspi.ch;
    const y = (v: number) => H - ((v - lo) / (hi - lo)) * H;
    const p = interpolate(st, [0.3, 2.8], [0, 1], { ...cl, easing: Easing.inOut(Easing.quad) });
    const n = Math.max(2, Math.floor(pts.length * p));
    const path = pts.slice(0, n).map((v, i) => (i ? "L" : "M") + ((i / (pts.length - 1)) * W).toFixed(1) + "," + y(v).toFixed(1)).join(" ");
    body = (<Card kind={pl.dir > 0 ? "up" : pl.dir < 0 ? "down" : "flat"} P={P} tag={pl.tag} t={st} asOf={asOf}>
      <div style={{ fontFamily: F.cap, fontSize: 40, letterSpacing: 4 }}>{pl.title}</div>
      <Big txt={pl.value} col={c} size={84} />
      <div style={{ fontFamily: F.mono, fontSize: 34, color: c, fontWeight: 700, marginTop: 6, textShadow: "0 0 10px " + c }}>{(pl.dir > 0 ? "\u25B2 " : pl.dir < 0 ? "\u25BC " : "\u25A0 ") + pl.change}</div>
      {pl.chart && <svg width={W} height={H + 20} style={{ marginTop: 12 }}>
        <line x1={0} x2={W} y1={y(prev)} y2={y(prev)} stroke={AMBER} strokeDasharray="8 8" strokeOpacity={0.8} />
        <text x={W - 4} y={y(prev) - 8} textAnchor="end" fill={AMBER} fontFamily={F.mono} fontSize={20}>PREV CLOSE {fmt(prev)}</text>
        <path d={path + " L" + ((n - 1) / (pts.length - 1)) * W + "," + H + " L0," + H + " Z"} fill={c} fillOpacity={0.1} />
        <path d={path} fill="none" stroke={c} strokeWidth={4} style={{ filter: "drop-shadow(0 0 8px " + c + ")" }} /></svg>}
    </Card>);
  } else if (S.type === "money") {
    const pr = interpolate(st, [0.2, 1.4], [0, 1], { ...cl, easing: Easing.out(Easing.cubic) });
    const mx = pl.rows[0].share;
    body = (<Card kind="slate" P={P} tag="MONEY FLOW // TOP 5 BY TURNOVER" t={st} asOf={asOf}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}><div style={{ fontFamily: F.cap, fontSize: 30, letterSpacing: 3 }}>TURNOVER</div><Big txt={"LKR " + fmt((pl.total / 1e9) * pr, 2) + "B"} col={BLUE} size={58} /></div>
      <div style={{ marginTop: 8 }}>{pl.rows.map((r: any, i: number) => {
        const a = interpolate(st - lineT(2) + 0.2 - i * 0.18, [0, 0.4], [0, 1], cl); const c = dcol(Math.sign(Math.round(r.p * 100)));
        const hl = i === 0 && st > lineT(3) - 0.1;
        return (<div key={i} style={{ opacity: a, display: "flex", alignItems: "center", height: 54, gap: 14, borderBottom: "1px solid rgba(255,255,255,0.08)", background: hl ? "rgba(68,114,179,0.18)" : "transparent" }}>
          <div style={{ width: 150, fontFamily: F.cap, fontSize: 30, fontWeight: 700 }}>{r.t}</div>
          <div style={{ flex: 1, height: 26, background: "rgba(255,255,255,0.06)", position: "relative" }}><div style={{ height: 26, width: (r.share / mx) * 100 * a + "%", background: BLUE, boxShadow: "0 0 14px " + BLUE }} /></div>
          <div style={{ width: 110, textAlign: "right", fontFamily: F.mono, fontSize: 30, fontWeight: 700 }}>{r.share.toFixed(1)}%</div>
          <div style={{ width: 120, textAlign: "right", fontFamily: F.mono, fontSize: 24, color: c }}>{(r.p > 0 ? "+" : "") + r.p.toFixed(2)}%</div></div>); })}</div>
      <div style={{ marginTop: 10, display: "flex", justifyContent: "space-between", alignItems: "baseline" }}><span style={{ fontFamily: F.cap, fontSize: 28, letterSpacing: 2, color: AMBER, opacity: st > lineT(2) + 0.6 ? 1 : 0 }}>TOP 5 = {pl.s5.toFixed(1)}% OF TURNOVER</span><span style={{ fontFamily: F.mono, fontSize: 18, color: STEEL }}>SHARE // DAY CHG</span></div>
          </Card>);
  } else if (S.type === "breadth") {
    const tot = pl.adv + pl.dec + pl.unch;
    const seg = [{ k: "ADVANCED", v: pl.adv, c: UP, li: 1 }, { k: "DECLINED", v: pl.dec, c: DOWN, li: 2 }, { k: "UNCHANGED", v: pl.unch, c: FLAT, li: 3 }];
    body = (<Card kind="slate" P={P} tag="MARKET BREADTH // STOCKS TRADED" t={st} asOf={asOf}>
      <div style={{ display: "flex", height: 70, marginTop: 10, background: "rgba(255,255,255,0.05)" }}>{seg.map((s, i) => { const a = interpolate(st - lineT(s.li), [0, 0.7], [0, 1], { ...cl, easing: Easing.out(Easing.cubic) }); return (<div key={i} style={{ width: (s.v / tot) * 100 * a + "%", background: s.c, boxShadow: "0 0 20px " + s.c, opacity: 0.9 }} />); })}</div>
      <div style={{ display: "flex", justifyContent: "space-between", marginTop: 22 }}>{seg.map((s, i) => { const on = st >= lineT(s.li) - 0.05; return (
        <div key={i} style={{ width: 280, textAlign: "center", opacity: on ? 1 : 0.15 }}><div style={{ fontFamily: F.cap, fontSize: 86, fontWeight: 700, color: s.c, textShadow: "0 0 24px " + s.c }}>{on ? Math.round(s.v * interpolate(st - lineT(s.li), [0, 0.6], [0, 1], cl)) : 0}</div><div style={{ fontFamily: F.hud, fontSize: 24, letterSpacing: 4 }}>{s.k}</div></div>); })}</div>
      <div style={{ marginTop: 16, fontFamily: F.mono, fontSize: 22, color: STEEL, textAlign: "center" }}>{tot} STOCKS TRADED  //  ADV/DEC RATIO {(pl.adv / Math.max(1, pl.dec)).toFixed(2)}</div>
    </Card>);
  } else if (S.type === "cmd") {
    const pu = 0.65 + 0.35 * Math.sin(time * 6);
    body = (<div style={{ width: 940, textAlign: "center", paddingTop: 70 }}>
      <div style={{ fontFamily: F.cap, fontSize: 60, color: "#fff", textShadow: "0 0 30px " + P.acc, letterSpacing: 6, opacity: pu }}>{pl.text}</div>
      {pl.small && <div style={{ fontFamily: F.hud, fontSize: 28, color: TEXT, letterSpacing: 5, marginTop: 26, background: "rgba(0,0,0,0.7)", border: "1px solid " + P.edge, padding: "12px 20px", display: "inline-block" }}>{pl.small}</div>}</div>);
  } else if (S.type === "rank") {
    const c = dcol(pl.dir), k = Math.min(1, Math.abs(pl.pct) / 3), mv = pl.mv;
    const col = (title: string, arr: any[], cc: string, d0: number) => (<div style={{ flex: 1, background: "rgba(0,0,0,0.35)", border: "1px solid " + cc + "88", padding: "10px 14px" }}>
      <div style={{ fontFamily: F.hud, fontSize: 18, letterSpacing: 3, color: cc, marginBottom: 6 }}>{title}</div>
      {arr.length === 0 ? <div style={{ fontFamily: F.mono, fontSize: 24, color: STEEL, height: 40 }}>NONE TODAY</div> : arr.map((x: any, i: number) => (<div key={i} style={{ display: "flex", justifyContent: "space-between", fontFamily: F.mono, fontSize: 30, height: 42, opacity: interpolate(st - d0 - i * 0.15, [0, 0.3], [0, 1], cl) }}><span style={{ fontWeight: 700 }}>{x.t}</span><span style={{ color: cc }}>{(x.p > 0 ? "+" : "") + x.p.toFixed(2)}%</span></div>))}</div>);
    body = (<Card kind={pl.dir > 0 ? "up" : pl.dir < 0 ? "down" : "flat"} P={P} tag={pl.tag} t={st} asOf={asOf}>
      <div style={{ fontFamily: F.cap, fontSize: pl.name.length > 26 ? 36 : 44, letterSpacing: 3, lineHeight: 1.2 }}>{pl.name.toUpperCase()}</div>
      <Big txt={pl.value} col={c} size={92} />
      <div style={{ marginTop: 10, height: 18, background: "rgba(255,255,255,0.08)", position: "relative" }}><div style={{ position: "absolute", left: pl.dir > 0 ? "50%" : (50 - 50 * k * interpolate(st, [0.2, 1.2], [0, 1], cl)) + "%", width: 50 * k * interpolate(st, [0.2, 1.2], [0, 1], cl) + "%", height: 18, background: c, boxShadow: "0 0 16px " + c }} /><div style={{ position: "absolute", left: "50%", top: -4, width: 2, height: 26, background: "#fff" }} /></div>
      <div style={{ display: "flex", gap: 14, marginTop: 16 }}>{col("TOP GAINERS", mv.g, UP, 0.6)}{col("TOP DECLINERS", mv.d, DOWN, 0.9)}</div>
      <div style={{ fontFamily: F.mono, fontSize: 18, color: STEEL, marginTop: 8 }}>{mv.n} LISTED STOCKS MAPPED TO THIS SECTOR (CSE.LK)</div>
    </Card>);
  }
  const gridEl = S.type === "grid" ? (() => { const tl: any[] = pl.tiles; return (<div style={{ position: "absolute", top: LY.grid_top, left: LY.grid_left, width: LY.grid_width }}>
    <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 8, transform: "perspective(1600px) rotateX(" + interpolate(st, [0, 1], [18, 6], cl) + "deg)" }}>{tl.map((x, i) => {
      const a = interpolate(st - 0.1 - i * 0.06, [0, 0.2], [0, 1], cl); const kk = Math.min(1, Math.abs(x.pct) / 2.5); const s = sgn(x.pct);
      const col = s > 0 ? "rgba(46,211,46," + (0.2 + 0.6 * kk) + ")" : s < 0 ? "rgba(224,53,60," + (0.3 + 0.6 * kk) + ")" : "rgba(100,110,126,0.4)";
      return (<div key={i} style={{ opacity: a, background: col, border: "1px solid rgba(255,255,255,0.22)", padding: "8px 10px", height: 128, color: "#fff" }}><div style={{ fontFamily: F.body, fontSize: 20, lineHeight: 1.05, height: 46, overflow: "hidden", textTransform: "uppercase" }}>{x.name}</div><div style={{ fontFamily: F.mono, fontSize: 36, fontWeight: 700 }}>{(x.pct > 0 ? "+" : "") + x.pct.toFixed(2)}%</div></div>); })}</div>
    <div style={{ marginTop: 26, textAlign: "center", fontFamily: F.cap, fontSize: 34, letterSpacing: 3 }}>
      <span style={{ color: UP, opacity: st > lineT(0) ? 1 : 0.15 }}>{pl.up} GAINED</span>  //  <span style={{ color: DOWN, opacity: st > lineT(1) ? 1 : 0.15 }}>{pl.dn} DECLINED</span>  //  <span style={{ color: FLAT, opacity: st > lineT(2) ? 1 : 0.15 }}>{pl.fl} UNCH</span></div>
    <div style={{ marginTop: 14, textAlign: "center", fontFamily: F.hud, fontSize: 20, letterSpacing: 4, color: STEEL }}>SECTOR HEAT // S&P/CSE INDUSTRY GROUPS</div></div>); })() : null;
  const endEl = S.type === "end" ? (<AbsoluteFill style={{ opacity: interpolate(st, [0, 0.35], [0, 1], cl), background: "#000" }}>
    <Globe lon0={EG.lon_start + time * EG.spin_deg_per_s} lat0={EG.lat} R={EG.r} cx={EG.cx} cy={EG.cy} acc={P.acc} op={0.9} />
    <div style={{ position: "absolute", top: LY.end_text_top, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center", gap: 22 }}>
      <div style={{ fontFamily: F.cap, fontSize: 60, color: P.acc, textShadow: "0 0 28px " + P.acc, letterSpacing: 4 }}>{pl.l1}</div>
      <div style={{ fontFamily: F.cap, fontSize: 54, color: "#fff", letterSpacing: 4 }}>{pl.l2}</div>
      <div style={{ fontFamily: F.mono, fontSize: 38, color: TEXT, letterSpacing: 4 }}>{pl.l3}</div>
      <div style={{ marginTop: 14, fontFamily: F.hud, fontSize: 32, letterSpacing: 4, color: "#000", background: P.acc, padding: "12px 26px", fontWeight: 700 }}>{pl.l4}</div>
      <div style={{ fontFamily: F.hud, fontSize: 36, letterSpacing: 6, color: "#fff", opacity: 0.55 + 0.45 * Math.sin(time * 5), marginTop: 6 }}>{pl.l5}</div>
      <div style={{ marginTop: 30, fontFamily: F.mono, fontSize: 24, color: STEEL, textAlign: "center", lineHeight: 1.6 }}>NOT FINANCIAL ADVICE<br />DATA: CSE.LK // {asOf}</div></div></AbsoluteFill>) : null;
  const introTitle = interpolate(time, MO.intro_title_keys_s, [0, 1, 1, 0], cl);
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: "translate(" + (shake + 12 * Math.sin(time * 0.27)) + "px," + 8 * Math.cos(time * 0.21) + "px) scale(" + zoom + ")" }}>
        <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 32%, " + P.bg + " 0%, #03050c 45%, #000 80%)" }} />
        <AbsoluteFill style={{ backgroundImage: "linear-gradient(#0f1117 2px, transparent 2px), linear-gradient(90deg, #0f1117 2px, transparent 2px)", backgroundSize: "90px 90px", backgroundPosition: "0 " + ((time * 12) % 90) + "px" }} />
        <div style={{ position: "absolute", left: -540, right: -540, top: 1100, height: 1200, transform: "perspective(700px) rotateX(68deg)", transformOrigin: "50% 0%", backgroundImage: "linear-gradient(rgba(68,114,179,0.35) 2px, transparent 2px), linear-gradient(90deg, rgba(68,114,179,0.35) 2px, transparent 2px)", backgroundSize: "120px 120px", backgroundPosition: "0 " + ((time * 60) % 120) + "px", opacity: 0.5, maskImage: "linear-gradient(transparent, black 30%)" }} />
        {alert > 0 && <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 35%, rgba(140,10,14," + (0.14 + 0.09 * Math.sin(time * 8)) + ") 0%, transparent 70%)" }} />}
        {!red && <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 35%, rgba(25,230,140," + (0.07 + 0.04 * Math.sin(time * 5)) + ") 0%, transparent 70%)" }} />}
        {globeOp > 0 && <Globe lon0={GI.lon_from + (GI.lon_to - GI.lon_from) * gp} lat0={GI.lat_from - (GI.lat_from - GI.lat_to) * gp} R={GI.r_start + GI.r_grow * Math.pow(gp, 3)} cx={GI.cx} cy={GI.cy} acc={DOWN} op={globeOp} />}
        {showMap && <div style={{ position: "absolute", left: 0, top: LY.map_top, width: MW, height: MH, opacity: mapIn, perspective: 1500 }}>
          <div style={{ transform: "rotateX(" + (22 + 4 * Math.sin(time * 0.5)) + "deg) rotateZ(" + 2.5 * Math.sin(time * 0.3) + "deg) scale(" + (1 + 0.04 * Math.sin(time * 0.6)) + ")", transformOrigin: "50% 60%" }}>
            <MapLK t={time} P={P} arcs={arcs} flow={flow} edge={mapEdge} /></div></div>}
        {body && <div style={{ position: "absolute", top: LY.card_top, left: 0, right: 0, display: "flex", justifyContent: "center" }}>{body}</div>}
        {gridEl}
      </AbsoluteFill>
      {introTitle > 0 && <div style={{ position: "absolute", top: LY.intro_title_top, left: LY.intro_title_left, opacity: introTitle, fontFamily: F.mono, color: "#2ED32E", textShadow: "0 0 18px #2ED32E" }}>
        <div style={{ fontSize: 34, color: "#fff" }}>{D.dnum}</div>
        <div style={{ fontSize: 54, fontWeight: 700, letterSpacing: 3 }}>{"CSE OPERATIONS ROOM".slice(0, Math.floor(interpolate(time, [0.1, 1.1], [0, 19], cl)))}</div>
        <div style={{ fontSize: 54, fontWeight: 700, letterSpacing: 3 }}>{(T.name.indexOf("video2") === 0 ? "SECTOR REPORT" : "DAILY BRIEFING").slice(0, Math.floor(interpolate(time, [1.0, 1.7], [0, 14], cl)))}</div></div>}
      <div style={{ position: "absolute", top: LY.hud_top, left: 50, fontFamily: F.hud, fontSize: 22, letterSpacing: 4, color: TEXT, display: "flex", gap: 12, alignItems: "center" }}><span style={{ width: 14, height: 14, borderRadius: 7, background: P.acc, opacity: Math.floor(time * 2) % 2 ? 1 : 0.25 }} />CSE // OPS ROOM // {T.name.indexOf("video2") === 0 ? "SECTOR REPORT" : "DAILY BRIEFING"}</div>
      <div style={{ position: "absolute", top: LY.hud_top, right: 50, fontFamily: F.mono, fontSize: 22, color: AMBER }}>MARKET CLOSED</div>
      {[[40, 40], [1040, 40], [40, 1880], [1040, 1880]].map(([x, y], i) => (<div key={i} style={{ position: "absolute", left: x - 30, top: y - 30, width: 60, height: 60, borderLeft: i % 2 === 0 ? "3px solid " + BLUE : undefined, borderRight: i % 2 ? "3px solid " + BLUE : undefined, borderTop: i < 2 ? "3px solid " + BLUE : undefined, borderBottom: i >= 2 ? "3px solid " + BLUE : undefined, opacity: 0.6 }} />))}
      {cap}
      {S.type !== "end" && <div style={{ position: "absolute", top: LY.disclaimer_top, left: 0, right: 0, textAlign: "center", fontFamily: F.mono, fontSize: 24, color: STEEL }}>NOT FINANCIAL ADVICE // DATA: CSE.LK // {asOf}</div>}
      {S.type !== "end" && <div style={{ position: "absolute", top: LY.progress_top, left: LY.progress_left, width: LY.progress_width, height: 3, background: "rgba(255,255,255,0.15)" }}><div style={{ width: (time / T.total) * LY.progress_width, height: 3, background: "#fff" }} /></div>}
      {endEl}
      <AbsoluteFill style={{ backgroundImage: "repeating-linear-gradient(0deg, rgba(0,0,0,0.25) 0px, rgba(0,0,0,0.25) 2px, transparent 2px, transparent 5px)" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, transparent 55%, rgba(0,0,0,0.72) 100%)" }} />
      {cut && <AbsoluteFill style={{ background: "rgba(158,195,255,0.08)", mixBlendMode: "screen" }} />}
      <AbsoluteFill style={{ opacity: 0.04 + 0.03 * random("n" + frame), background: "#fff", mixBlendMode: "overlay" }} />
    </AbsoluteFill>
  );
};
