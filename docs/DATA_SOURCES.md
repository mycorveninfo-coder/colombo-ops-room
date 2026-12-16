# DATA SOURCES (verified 15 Dec 2026)

## In plain English
All numbers come from the **public CSE website API** (cse.lk) after the market closes. The scripts ask the same web addresses the website itself uses. Nothing is typed by hand. If the exchange was not open today (weekend, public holiday) the data is dated yesterday, the checker notices, and **no video is made**. We then derive a few extra figures ourselves (net foreign flow, breadth, top-5 share, sector company lists) with fixed formulas written below.
Note: these are unofficial/undocumented endpoints used by the CSE site; use them gently (≈ 50 requests per run) and expect they may change - see TROUBLESHOOTING.md.

## 1. How to call
- Base URL: `https://www.cse.lk/api/<endpoint>`
- Method: **POST** with `Content-Type: application/x-www-form-urlencoded` (GET returns "not allowed"). Form body empty unless noted.
- Headers: `User-Agent: Mozilla/5.0`, `Referer: https://www.cse.lk/`, `Origin: https://www.cse.lk` (without them some endpoints answer 403/empty).
- Timeout 30 s, 3 tries 2 s apart (`fetch_data.py`, stdlib only: urllib).
- Timestamps are milliseconds since 1970 (UTC). Convert to Asia/Colombo (UTC+5:30) before printing.
- Money is in **LKR** (rupees). Percent fields are percentages (0.05 = 0.05 %).

## 2. Endpoints used (saved as `data_live/<endpoint>.json`)
| Endpoint | Body params | Fields used (path) | Used for |
|---|---|---|---|
| `aspiData` | - | `value`, `change`, `percentage`, `lowValue`, `highValue`, `timestamp` | ASPI card, mode rule, **market date** (timestamp → trading-day check) |
| `snpData` | - | `value`, `change`, `percentage` | S&P SL20 card |
| `marketSummery` (sic) | - | `tradeVolume` (= **turnover in LKR**; yes, the name is misleading), `shareVolume`, `trades` | total turnover (B), validity |
| `marketStatus` | - | `status` ("Market Closed") | must contain "closed" or exit 4 |
| `dailyMarketSummery` | - | the row whose `tradeDate` = trading date: `equityForeignPurchase`, `equityForeignSales` (LKR) | foreign flow (published later than the index data; the run waits for it) |
| `tradeSummary` | - | `reqTradeSummery[]`: `symbol`, `name`, `percentageChange`, `price`, `turnover`, `sharevolume`, `tradevolume`, `crossingVolume` | breadth, stock movers, top-5 candidates, losers |
| `allSectors` | - | `name`, `percentage`, `indexValue`, `change` (22 rows: 20 sectors + "S&P SL20" + "ALL SHARE PRICE INDEX") | sector grid & ranking |
| `chartData` | `symbol=ASPI&chartId=1&period=1` | list of `{d: ms, v: value}` (1-minute points, ≈ 297) | ASPI intraday line |
| `companyProfile` | `symbol=<full symbol e.g. COMB.N0000>` | `reqComSumInfo[0].sector` | stock → sector map (cached) |
| `companyInfoSummery` | `symbol=<symbol>` | `reqSymbolInfo.tdyTurnover` | **true** per-stock turnover incl. block/crossing trades |
| `approvedAnnouncement`, `topGainers`, `mostActiveTrades` | - | (fetched and stored; **not used** by the locked videos) | reserved for future ideas |
Broken / avoid: `topLooser` (POST → 400; that is why decliners are derived from tradeSummary); GET on any endpoint; `list_by_market_cap` (works but unused). The earlier first-sample idea of reading `topGainers` for stock movers was dropped (it lists gainers only and only the top 10 market-wide).

## 3. Derived metrics and formulas (all in `build_script.py`)
| Metric | Formula |
|---|---|
| Net foreign (LKR M) | `(equityForeignPurchase − equityForeignSales) / 1,000,000`; 15 Dec: bought 78.4, sold 480.9, net **-402.5** (outflow) |
| Direction word | net < 0 outflow, net ≥ 0 inflow |
| Index change | `percentage` rounded to 2 dp for text and colour (0.0523 → +0.05 %; -0.01 → -0.01 %) |
| Traded stocks | rows of tradeSummary with `tradevolume > 0` (15 Dec: 280) |
| Advanced / declined / unchanged | count of traded stocks with round(percentageChange, 2) >0 / <0 / =0 (15 Dec: 103 / 99 / 78) |
| Total turnover | `marketSummery.tradeVolume` ÷ 1e9 → "LKR 1.61B" (2 dp) |
| Per-stock turnover | `companyInfoSummery.tdyTurnover` (includes block/crossing trades; tradeSummary.turnover omits them and would rank wrongly - e.g. it understated COMB) |
| Top-5 candidates | rank tradeSummary rows by estimate = turnover + max(0, crossingVolume − sharevolume) × price; take the top **30**; fetch companyInfoSummery for each (≈ 30 calls); sort by tdyTurnover → `turnoverLeaders.json` |
| Top-5 share | sum(top 5 tdyTurnover) ÷ marketSummery.tradeVolume × 100 (15 Dec: COMB 29.8, JKH 6.6, BERU 5.5, SAMP 5.5, NDB 3.6 = **51.0 %**) |
| Leader share | #1 share rounded to integer (30 %) |
| Sector ranking | allSectors rows excluding the 2 index names; gainers = pct>0 desc top 3; decliners = pct<0 asc top 3 |
| Company boxes | `sector_map` (below) → per sector: traded stocks, top 3 gainers/decliners by percentageChange |
| Mode | green iff ASPI change > 0 AND net foreign ≥ 0 else red |
Do not "fix" the mismatch between `marketSummery.trades` (12,993) and `dailyMarketSummery.marketTrades` (13,217); the videos never show trade counts.

## 4. Sector map
`fetch_data.py` calls `companyProfile` once per traded symbol that is not yet in `sector_map.json` (≈ 280 on the first run, then only new symbols), reads `reqComSumInfo[0].sector` and stores symbol → sector name. **Names do not exactly match allSectors**, so both sides are normalised (`lower-case letters only, brackets removed`) and aliased with config `data_rules.sector_alias` (e.g. "Application Software"→"Software & Services", "Property & Casualty Insurance"→"Insurance", "Consumer Finance"/"Investment Banking & Brokerage"→"Diversified Financials", "Real Estate"→"Real Estate Management & Development"). Unknown or unmatched symbols are skipped from boxes and logged (`audio_d/<name>.unmapped.json`; 15 Dec: 8). Adding a new alias = a documented config change (the lock hash must be updated).
Cache file `sector_map.json` is committed to git (small, 278 entries) so a fresh runner does not need to refetch it all.

## 5. Caching and politeness
- `data_live/` is overwritten every run (not committed). `sector_map.json` persists and grows.
- ~13 base calls + ≤ 30 turnover calls + new-symbol profile calls (usually 0-3) ≈ 45 requests, 4 threads, ≤ 60 s.
- No login, no API key, no personal data.

## 6. Trading days, holidays, timing
- CSE trades Mon-Fri, **09:30-14:30 SLT** (UTC+5:30); closing auction data stamps ≈ 14:57 SLT. Run **after 15:15; suggested 15:30 SLT (= 10:00 UTC)**. Config `schedule`.
- `check_data.py` rules (exit codes): **3** the latest ASPI timestamp's date ≠ today (SLT) → "no trading day = no video" (weekends, Poya/public holidays, special closures); **4** marketStatus not "closed"; **5** missing/NaN numbers, < 100 traded stocks, zero turnover, sector count ≠ 20, < 5 turnover leaders, or > 5 % of traded stocks absent from the sector map; **0** ok.
- Do **not** hard-code a holiday calendar: the data itself is the truth. A scheduled job that gets exit 3 simply ends quietly.
- Verified 15 Dec 2026 (simulated stale data → exit 3).
- If the market closed early (half-day) the data is still dated today → video is made normally.

## 7. Failure and legal notes
- If any endpoint changes shape the build stops with a Python error before any video is made (nothing is published automatically).
- Data are CSE public market statistics shown on the open website; the videos credit "DATA: CSE.LK" and state "NOT FINANCIAL ADVICE". Before monetising, re-read the CSE website terms of use (https://www.cse.lk) - this is a to-do for the owner (see NEXT_PHASE_PUBLISHING.md).
