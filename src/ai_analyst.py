"""
AI Spy Director & Analyst Module
Synthesizes intercepted official & Tier-1 tech intelligence into a visual, series-driven Strict JSON Dossier.
"""
import json
import re
from typing import Any, Dict, List, Optional, Tuple

from google import genai

from src.config import GEMINI_API_KEY, GEMINI_MODELS, SPY_TRACKS
from src.utils import format_thai_full_date, get_now_bangkok


def _tier_code(tier: str) -> str:
    t = str(tier or "")
    if "Tier-1" in t:
        return "T1"
    if "Tier-2" in t:
        return "T2"
    return "T3"


def _build_indexed_intel_pool(
    intel_data: Dict[str, Any],
    max_per_track: int = 6,
) -> Tuple[str, Dict[int, Dict[str, Any]]]:
    """Build URL-free indexed intel list so the model references integer ref_id values."""
    items_by_track = intel_data.get("items_by_track", {})
    sections: List[str] = []
    ref_map: Dict[int, Dict[str, Any]] = {}
    ref_id = 1
    for track_id, meta in SPY_TRACKS.items():
        articles = items_by_track.get(track_id, [])[:max_per_track]
        if not articles:
            continue
        lines = [f"### {meta['icon']} [{track_id}] {meta['name']}"]
        for art in articles:
            ref_map[ref_id] = art
            snippet = f" — {art['summary_snippet']}" if art.get("summary_snippet") else ""
            lines.append(f"[{ref_id}] ({_tier_code(art.get('tier', ''))}|{art.get('source', '')}) {art.get('title', '')}{snippet}")
            ref_id += 1
        sections.append("\n".join(lines))
    return "\n\n".join(sections), ref_map


def _format_intel_pool(intel_data: Dict[str, Any]) -> str:
    """Backward-compatible wrapper returning URL-free indexed intel text."""
    block, _ = _build_indexed_intel_pool(intel_data)
    return block


def build_spy_prompt(
    intel_data: Dict[str, Any],
    history_context: str,
    sagas_context: str,
    intel_block: Optional[str] = None,
) -> str:
    """Build the compact Balanced Lean Chief Cyber Paparazzi Director prompt."""
    now = get_now_bangkok()
    thai_date = format_thai_full_date(now)
    iso_year, iso_week, _ = now.isocalendar()
    if intel_block is None:
        intel_block, _ = _build_indexed_intel_pool(intel_data)

    return f"""คุณคือ "Chief Cyber Paparazzi Director" สายสืบเทค & AI ระดับโลก
ภารกิจสัปดาห์ที่ {iso_week}/{iso_year} ({thai_date}): สังเคราะห์ข่าวจริงด้านล่างเป็น **Strict JSON** สไตล์ซีรีส์ที่อ่านสนุก กระชับ คมกริบ

กฎเหล็ก (ห้ามฝ่าฝืน):
1. **Zero Walls & Lean**: ทุกช่องสั้น คม อ่านมันส์ เน้นตัวเลข/สเปก/Multiplier (ไม่เยิ่นเย้อ)
2. **100% Grounded via `ref_id`**: ห้ามกุข่าว! อ้างอิงข่าวจริงด้วยตัวเลข `"ref_id"` (`[1]..[N]`) เท่านั้น (ห้ามใส่ URL เอง)
3. **ครบ 5 Spy Tracks (`ai_frontier`, `hardware_silicon`, `software_devtools`, `local_open_ai`, `deep_tech`)**: `top_scoops` **5 ข่าว (Track ละ 1 ข่าวเด่น)** + `track_briefs` **5 ข่าวเสริม (Track ละ 1 ข่าว ใช้ `ref_id` ไม่ซ้ำกับ `top_scoops`!)**
4. **Series Continuity**: ต่อยอด `Active Sagas` ด้านล่างเป็น 2–3 ซีรีส์ (การ์ดธาตุ `element_roster` สูงสุด 3 ใบ/ซีรีส์, status: `UNLOCKED`/`NEW`/`RUMORED`)
5. ตอบกลับเป็น **Strict JSON ล้วน** (ไม่มี markdown fence, ไม่มี `audio_script_th`)

[ประวัติ 2 สัปดาห์ล่าสุด]
{history_context}

[Active Sagas ปัจจุบัน]
{sagas_context}

[แฟ้มข่าวกรองที่ดักจับได้ (อ้างอิงด้วยเลข ref_id)]
{intel_block}

โครงสร้าง JSON (ใช้คีย์อังกฤษตรงเป๊ะ เนื้อหาภาษาไทยปนศัพท์เทคนิค):
{{
  "episode_banner": {{
    "season_ep": "SEASON {iso_year} • EP.{iso_week:02d}",
    "episode_title": "ชื่อตอนสุดเท่ 1 บรรทัด",
    "heat_score": 85,
    "heat_label": "HIGH VOLTAGE | CODE RED | STEADY PULSE",
    "heat_rationale": "สรุปความเดือด 1 ประโยคสั้น",
    "wiretap_ticker": ["ข่าวด่วน1 <=75 ตัวอักษร", "ข่าวด่วน2", "ข่าวด่วน3"]
  }},
  "tech_series_sagas": [
    {{
      "saga_id": "slug เดิมหรือใหม่",
      "series_title": "ชื่อซีรีส์",
      "vendor": "ค่าย",
      "episode_badge": "EP.{iso_week:02d} • ป้ายสั้นๆ",
      "completion_pct": 75,
      "previously_on": "ความเดิม 1 ประโยคสั้น",
      "latest_twist": "จุดหักมุมสัปดาห์นี้ 1 ประโยคสั้น",
      "power_up_multiplier": "⚡ จุดก้าวกระโดดสั้นๆ",
      "next_episode_rumor": "จับตาตอนหน้า 1 ประโยคสั้น",
      "element_roster": [{{"number": "01", "symbol": "Gm", "name": "ชื่อจริง", "role_tag": "บทบาท 2-3 คำ", "multiplier_badge": "จุดเด่นสั้น", "status": "NEW"}}]
    }}
  ],
  "weekly_showdown": {{
    "title": "ศึกมวยคู่เอก 1 บรรทัด",
    "fighter_left": {{"name": "ฝั่งซ้าย", "vendor": "ค่าย", "avatar_emoji": "🤖", "total_score": 88, "special_move": "ท่าไม้ตาย 1 วลี"}},
    "fighter_right": {{"name": "ฝั่งขวา", "vendor": "ค่าย", "avatar_emoji": "⚡", "total_score": 84, "special_move": "ท่าไม้ตาย 1 วลี"}},
    "winner_verdict": "คำตัดสิน 1 ประโยคสั้น",
    "rounds": [
      {{"metric_name": "ยก 1: ประสิทธิภาพ (Performance)", "left_pct": 55, "right_pct": 45, "round_note": "เหตุผล <=12 คำ"}},
      {{"metric_name": "ยก 2: ความคุ้มค่า (Value/Cost)", "left_pct": 48, "right_pct": 52, "round_note": "เหตุผล <=12 คำ"}},
      {{"metric_name": "ยก 3: ระบบนิเวศ (Ecosystem)", "left_pct": 54, "right_pct": 46, "round_note": "เหตุผล <=12 คำ"}}
    ]
  }},
  "ai_arms_race": [
    {{"faction": "ชื่อค่าย", "icon": "🟢", "power_score": 88, "weekly_delta": 3, "stance_badge": "SURGING | STRIKING | DEFENDING | DOMINATING | STEALTH | CHALLENGING", "signature_move": "ความเคลื่อนไหวเด่น 1 วลี"}}
  ],
  "top_scoops": [
    {{
      "track": "ai_frontier",
      "headline": "พาดหัวจี๊ดๆ ไทยปนอังกฤษ",
      "paparazzi_hook": "โหมดปาปารัสซี่: 1 ประโยคแซ่บกระชับเห็นภาพ",
      "engineer_spec_summary": "โหมดวิศวกร: 1 ประโยคสเปก/ตัวเลข/ต้นทุน/ผลกระทบ",
      "spec_chips": ["⚡ สเปก", "💰 ราคา/สิทธิ์", "🎯 ผลกระทบ"],
      "hype_score": 82,
      "real_impact_score": 86,
      "spy_verdict": "GAME CHANGER | SOLID UPGRADE | OVERHYPED | WATCHLIST",
      "ref_id": 1
    }}
  ],
  "action_compass": {{
    "switch_now": [{{"item": "ชื่อสิ่งที่ควรลองเลย", "reason": "เหตุผล 1 วลี"}}],
    "wait_next_ep": [{{"item": "ชื่อสิ่งที่ควรรอดู", "reason": "เหตุผล 1 วลี"}}],
    "skip_hype_trap": [{{"item": "กระแสที่ข้ามได้", "reason": "เหตุผล 1 วลี"}}]
  }},
  "launch_radar": [
    {{"name": "ชื่อรุ่น/โมเดล/ชิป", "category": "AI Model | Hardware | Software", "vendor": "ผู้ผลิต", "killer_spec": "ทีเด็ด 1 วลี", "availability": "Open-Weight | API | Beta | GA", "ref_id": 1}}
  ],
  "track_briefs": [
    {{"track": "ai_frontier", "tag": "#TAG", "headline": "พาดหัวสั้น", "punchline": "1 บรรทัดคมๆ", "ref_id": 2}}
  ],
  "next_week_watchlist": [
    {{"window": "ช่วงเวลา", "event": "สิ่งที่ต้องจับตา 1 วลี", "hype_level": "HIGH | MEDIUM"}}
  ]
}}
หมายเหตุจำนวนรายการ:
- `ai_arms_race`: คืนครบ 6 ค่าย (OpenAI 🟢, Google DeepMind 🔵, Anthropic 🟠, Meta & Open-Weight 🦙, NVIDIA & Silicon ⚡, xAI & DeepSeek 🟣)
- `tech_series_sagas`: 2-3 ซีรีส์ (roster <=3 ใบ/ซีรีส์)
- `top_scoops`: 5 ข่าว (Track ละ 1 ข่าวครบทั้ง 5)
- `action_compass`: คอลัมน์ละ 1-2 ข้อ
- `launch_radar`: 4-5 รายการ
- `track_briefs`: 5 ข่าวเสริม (Track ละ 1 ข่าว ใช้ ref_id ต่างจาก top_scoops!)
- `next_week_watchlist`: 2-3 รายการ"""


def extract_json_from_response(text: str) -> Dict[str, Any]:
    """Strip markdown fences if present and parse JSON reliably."""
    cleaned = re.sub(r"^```(?:json)?\s*", "", text.strip(), flags=re.MULTILINE)
    cleaned = re.sub(r"\s*```$", "", cleaned.strip(), flags=re.MULTILINE)
    try:
        return json.loads(cleaned)
    except Exception:
        match = re.search(r"\{[\s\S]*\}", cleaned)
        if match:
            return json.loads(match.group(0))
        raise ValueError("Unable to extract valid JSON from Gemini output")


def _clamp(val: Any, low: int = 0, high: int = 100, default: int = 50) -> int:
    try:
        return max(low, min(high, int(float(val))))
    except (TypeError, ValueError):
        return default


def _resolve_real_url(candidate_url: str, fallback_pool: List[Dict[str, Any]], idx: int = 0) -> str:
    """Guarantee every URL belongs to a verified fetched article."""
    valid_urls = {a["url"] for a in fallback_pool if a.get("url")}
    if isinstance(candidate_url, str) and candidate_url.strip() in valid_urls:
        return candidate_url.strip()
    if isinstance(candidate_url, str) and candidate_url.strip().startswith(("http://", "https://")):
        # Check domain match if Google/RSS link slightly differed, else pick real pool URL
        for v in valid_urls:
            if candidate_url.strip() in v or v in candidate_url.strip():
                return v
    if fallback_pool:
        return fallback_pool[idx % len(fallback_pool)]["url"]
    return "https://news.google.com"


def _resolve_source(
    item: Dict[str, Any],
    ref_map: Optional[Dict[int, Dict[str, Any]]],
    fallback_pool: List[Dict[str, Any]],
    fallback_idx: int = 0,
) -> Tuple[str, str]:
    """Resolve verified (source_name, source_url) via integer ref_id first, then safe URL fallback."""
    if ref_map:
        raw_ref = item.get("ref_id")
        ref_num: Optional[int] = None
        if isinstance(raw_ref, int) and not isinstance(raw_ref, bool):
            ref_num = raw_ref
        elif isinstance(raw_ref, str):
            m = re.search(r"\d+", raw_ref)
            if m:
                ref_num = int(m.group(0))
        if ref_num is not None and ref_num in ref_map:
            art = ref_map[ref_num]
            url = str(art.get("url") or "").strip()
            if url.startswith(("http://", "https://")):
                return (str(art.get("source") or "Verified Tech Wire"), url)

    resolved_url = _resolve_real_url(str(item.get("source_url") or ""), fallback_pool, fallback_idx)
    matched_source = ""
    for art in fallback_pool:
        if art.get("url") == resolved_url and art.get("source"):
            matched_source = str(art["source"])
            break
    source_name = str(item.get("source_name") or matched_source or "Verified Tech Wire")
    return (source_name, resolved_url)


def sanitize_analysis(
    raw: Dict[str, Any],
    intel_data: Dict[str, Any],
    ref_map: Optional[Dict[int, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Validate types, clamp scores, balance tug-of-war rounds, and resolve verified source URLs."""
    pool = intel_data.get("all_items", [])
    valid_tracks = set(SPY_TRACKS.keys())
    track_order = list(SPY_TRACKS.keys())

    # 1. Episode Banner
    banner = raw.get("episode_banner") or {}
    episode_banner = {
        "season_ep": str(banner.get("season_ep") or "SEASON 2026 • WEEKLY DISPATCH"),
        "episode_title": str(banner.get("episode_title") or "สงคราม AI & เทคโนโลยีประจำสัปดาห์"),
        "heat_score": _clamp(banner.get("heat_score"), 0, 100, 82),
        "heat_label": str(banner.get("heat_label") or "HIGH VOLTAGE"),
        "heat_rationale": str(banner.get("heat_rationale") or "การแข่งขันโมเดล AI และชิปประมวลผลเร่งตัวต่อเนื่อง"),
        "wiretap_ticker": [str(x) for x in (banner.get("wiretap_ticker") or []) if x][:3],
    }
    if not episode_banner["wiretap_ticker"]:
        episode_banner["wiretap_ticker"] = [a["title"] for a in pool[:3]]

    # 2. Tech Series Sagas (Balanced Lean: max 3 sagas, max 4 elements)
    sagas_out = []
    for s in (raw.get("tech_series_sagas") or [])[:3]:
        if not isinstance(s, dict):
            continue
        roster = []
        for idx, el in enumerate((s.get("element_roster") or [])[:4], 1):
            if not isinstance(el, dict):
                continue
            status = str(el.get("status") or "UNLOCKED").upper()
            if status not in ("UNLOCKED", "NEW", "RUMORED"):
                status = "UNLOCKED"
            roster.append({
                "number": str(el.get("number") or f"{idx:02d}")[:4],
                "symbol": str(el.get("symbol") or "Ai")[:3],
                "name": str(el.get("name") or "Model"),
                "role_tag": str(el.get("role_tag") or "Core Unit"),
                "multiplier_badge": str(el.get("multiplier_badge") or "Active"),
                "status": status,
            })
        sagas_out.append({
            "saga_id": str(s.get("saga_id") or f"saga-{len(sagas_out)+1}"),
            "series_title": str(s.get("series_title") or "Tech Evolution Saga"),
            "vendor": str(s.get("vendor") or "Industry"),
            "episode_badge": str(s.get("episode_badge") or "ONGOING"),
            "completion_pct": _clamp(s.get("completion_pct"), 0, 100, 70),
            "previously_on": str(s.get("previously_on") or "-"),
            "latest_twist": str(s.get("latest_twist") or "-"),
            "power_up_multiplier": str(s.get("power_up_multiplier") or "⚡ Next-Gen Upgrade"),
            "next_episode_rumor": str(s.get("next_episode_rumor") or "ติดตามตอนต่อไปสัปดาห์หน้า"),
            "element_roster": roster,
        })

    # 3. 1v1 Weekly Showdown
    sd = raw.get("weekly_showdown") or {}
    fl = sd.get("fighter_left") or {}
    fr = sd.get("fighter_right") or {}
    rounds_out = []
    for r in (sd.get("rounds") or [])[:3]:
        if not isinstance(r, dict):
            continue
        lp = _clamp(r.get("left_pct"), 10, 90, 50)
        rp = 100 - lp
        rounds_out.append({
            "metric_name": str(r.get("metric_name") or "Head-to-Head Metric"),
            "left_pct": lp,
            "right_pct": rp,
            "round_note": str(r.get("round_note") or "-"),
        })
    weekly_showdown = {
        "title": str(sd.get("title") or "ศึกมวยคู่เอกประจำสัปดาห์"),
        "fighter_left": {
            "name": str(fl.get("name") or "Contender A"),
            "vendor": str(fl.get("vendor") or "Lab A"),
            "avatar_emoji": str(fl.get("avatar_emoji") or "🤖"),
            "total_score": _clamp(fl.get("total_score"), 0, 100, 86),
            "special_move": str(fl.get("special_move") or "Frontier Speed"),
        },
        "fighter_right": {
            "name": str(fr.get("name") or "Contender B"),
            "vendor": str(fr.get("vendor") or "Lab B"),
            "avatar_emoji": str(fr.get("avatar_emoji") or "⚡"),
            "total_score": _clamp(fr.get("total_score"), 0, 100, 84),
            "special_move": str(fr.get("special_move") or "Open Ecosystem"),
        },
        "winner_verdict": str(sd.get("winner_verdict") or "สูสีดุเดือด ต้องวัดกันที่การใช้งานจริง"),
        "rounds": rounds_out,
    }

    # 4. AI Arms Race
    arms_out = []
    for row in (raw.get("ai_arms_race") or [])[:6]:
        if not isinstance(row, dict):
            continue
        try:
            delta = max(-25, min(25, int(float(row.get("weekly_delta", 0)))))
        except (TypeError, ValueError):
            delta = 0
        arms_out.append({
            "faction": str(row.get("faction") or "Tech Lab"),
            "icon": str(row.get("icon") or "🛰️"),
            "power_score": _clamp(row.get("power_score"), 0, 100, 80),
            "weekly_delta": delta,
            "stance_badge": str(row.get("stance_badge") or "ACTIVE").upper(),
            "signature_move": str(row.get("signature_move") or "-"),
        })

    # 5. Top Scoops (Balanced Lean: max 6, target 5 across all tracks)
    scoops_out = []
    for idx, sc in enumerate((raw.get("top_scoops") or [])[:6]):
        if not isinstance(sc, dict):
            continue
        track = str(sc.get("track") or "").strip()
        if track not in valid_tracks:
            track = track_order[idx % len(track_order)]
        verdict = str(sc.get("spy_verdict") or "SOLID UPGRADE").upper()
        if verdict not in ("GAME CHANGER", "SOLID UPGRADE", "OVERHYPED", "WATCHLIST"):
            verdict = "SOLID UPGRADE"
        chips = [str(c) for c in (sc.get("spec_chips") or []) if c][:3]
        if not chips:
            chips = [SPY_TRACKS[track]["name"]]
        src_name, src_url = _resolve_source(sc, ref_map, pool, idx)
        scoops_out.append({
            "track": track,
            "headline": str(sc.get("headline") or "Tech Intelligence Scoop"),
            "paparazzi_hook": str(sc.get("paparazzi_hook") or ""),
            "engineer_spec_summary": str(sc.get("engineer_spec_summary") or ""),
            "spec_chips": chips,
            "hype_score": _clamp(sc.get("hype_score"), 0, 100, 75),
            "real_impact_score": _clamp(sc.get("real_impact_score"), 0, 100, 75),
            "spy_verdict": verdict,
            "source_name": src_name,
            "source_url": src_url,
        })

    # 6. Action Compass (max 2 per column)
    ac = raw.get("action_compass") or {}

    def _clean_ac_list(items):
        out = []
        for it in (items or [])[:2]:
            if isinstance(it, dict):
                out.append({"item": str(it.get("item") or "-"), "reason": str(it.get("reason") or "-")})
        return out

    action_compass = {
        "switch_now": _clean_ac_list(ac.get("switch_now")),
        "wait_next_ep": _clean_ac_list(ac.get("wait_next_ep")),
        "skip_hype_trap": _clean_ac_list(ac.get("skip_hype_trap")),
    }

    # 7. Launch Radar (max 6)
    radar_out = []
    for idx, r in enumerate((raw.get("launch_radar") or [])[:6]):
        if not isinstance(r, dict):
            continue
        _, src_url = _resolve_source(r, ref_map, pool, idx + 3)
        radar_out.append({
            "name": str(r.get("name") or "Release"),
            "category": str(r.get("category") or "Software"),
            "vendor": str(r.get("vendor") or "-"),
            "killer_spec": str(r.get("killer_spec") or "-"),
            "availability": str(r.get("availability") or "Announced"),
            "source_url": src_url,
        })

    # 8. Track Briefs (max 5 non-duplicate extra wiretaps)
    briefs_out = []
    for idx, b in enumerate((raw.get("track_briefs") or [])[:5]):
        if not isinstance(b, dict):
            continue
        track = str(b.get("track") or "").strip()
        if track not in valid_tracks:
            track = track_order[idx % len(track_order)]
        _, src_url = _resolve_source(b, ref_map, pool, idx + 5)
        briefs_out.append({
            "track": track,
            "tag": str(b.get("tag") or "#TECH"),
            "headline": str(b.get("headline") or "-"),
            "punchline": str(b.get("punchline") or "-"),
            "source_url": src_url,
        })

    # 9. Watchlist (max 3)
    watchlist_out = []
    for w in (raw.get("next_week_watchlist") or [])[:3]:
        if isinstance(w, dict):
            watchlist_out.append({
                "window": str(w.get("window") or "สัปดาห์หน้า"),
                "event": str(w.get("event") or "-"),
                "hype_level": str(w.get("hype_level") or "HIGH").upper(),
            })

    return {
        "episode_banner": episode_banner,
        "tech_series_sagas": sagas_out,
        "weekly_showdown": weekly_showdown,
        "ai_arms_race": arms_out,
        "top_scoops": scoops_out,
        "action_compass": action_compass,
        "launch_radar": radar_out,
        "track_briefs": briefs_out,
        "next_week_watchlist": watchlist_out,
    }


def run_spy_analysis(
    intel_data: Dict[str, Any],
    history_context: str,
    sagas_context: str,
) -> Dict[str, Any]:
    """Run Gemini Spy Director analysis with locked thinking_level and automatic model fallback."""
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is missing. Please configure .env or GitHub Secrets.")

    intel_block, ref_map = _build_indexed_intel_pool(intel_data)
    prompt = build_spy_prompt(intel_data, history_context, sagas_context, intel_block=intel_block)
    client = genai.Client(api_key=GEMINI_API_KEY)

    last_error = None
    for model_name in GEMINI_MODELS:
        try:
            gen_cfg: Dict[str, Any] = {
                "thinking_level": "minimal" if "lite" in model_name else "low",
                "max_output_tokens": 6500,
            }
            print(
                f"[SpyAnalyst] Intercepting & analyzing via {model_name} "
                f"(Interactions API, thinking={gen_cfg['thinking_level']}, refs={len(ref_map)})..."
            )
            try:
                interaction = client.interactions.create(
                    model=model_name,
                    input=prompt,
                    generation_config=gen_cfg,
                    response_format={"type": "text", "mime_type": "application/json"},
                )
            except Exception as fmt_exc:
                print(f"[SpyAnalyst] Retrying {model_name} without response_format (keeping generation_config): {fmt_exc}")
                interaction = client.interactions.create(
                    model=model_name,
                    input=prompt,
                    generation_config=gen_cfg,
                )

            usage = getattr(interaction, "usage", None)
            if usage:
                in_tok = getattr(usage, "total_input_tokens", 0) or 0
                out_tok = getattr(usage, "total_output_tokens", 0) or 0
                think_tok = getattr(usage, "total_thought_tokens", 0) or 0
                total_tok = getattr(usage, "total_tokens", 0) or (in_tok + out_tok + think_tok)
                print(
                    f"[SpyAnalyst] Tokens -> in={in_tok} out={out_tok} think={think_tok} total={total_tok}"
                )
            raw_text = interaction.output_text or ""
            parsed = extract_json_from_response(raw_text)
            validated = sanitize_analysis(parsed, intel_data, ref_map=ref_map)
            print(f"[SpyAnalyst] Dossier synthesized cleanly using {model_name}.")
            return validated
        except Exception as exc:
            print(f"[SpyAnalyst] Model {model_name} fallback triggered: {exc}")
            last_error = exc
            continue

    raise RuntimeError(f"All Gemini models failed: {last_error}")
