from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = 1


def mmss_to_sec(s: str) -> float:
    try:
        parts = [float(p) for p in str(s).strip().split(":")]
    except ValueError:
        return 0.0
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return 0.0


def join_retention(segments: list[dict], retention: list[dict], duration_sec: int) -> list[dict]:
    pts = sorted(({"t": float(r["elapsed_ratio"]) * duration_sec, "w": float(r["audience_watch_ratio"] or 0),
                   "p": float(r.get("relative_retention_performance") or 0)} for r in retention), key=lambda x: x["t"])
    out = []
    for idx, seg in enumerate(segments):
        s, e = mmss_to_sec(seg["start"]), mmss_to_sec(seg["end"])
        last = idx == len(segments) - 1
        # last segment is closed and extended to the full duration (so the ratio=1.0 point is kept even if the observed end is 1-2 s short); others are [s, e)
        hi = max(e, s + 0.01, float(duration_sec)) if last else max(e, s + 0.01)
        inside = [p for p in pts if s <= p["t"] and (p["t"] <= hi if last else p["t"] < hi)]
        if not inside and pts:
            inside = [min(pts, key=lambda p: abs(p["t"] - s))]
        ws = inside[0]["w"] if inside else None
        we = inside[-1]["w"] if inside else None
        out.append({"start": seg["start"], "end": seg["end"], "label": seg.get("label", ""), "start_s": s, "end_s": e,
                    "watch_start": ws, "watch_end": we,
                    "drop_pct": round((ws - we) * 100, 2) if inside else None,
                    "rel_perf_avg": round(sum(p["p"] for p in inside) / len(inside), 3) if inside else None,
                    "points": len(inside)})
    return out


def top_drops(joined: list[dict], n: int = 3) -> list[dict]:
    return sorted([j for j in joined if j.get("drop_pct") is not None], key=lambda j: j["drop_pct"], reverse=True)[:n]


def build_bundle(video: dict, observation: dict | None, analytics: dict, retention_join: list[dict], traffic: list[dict],
                 comments: list[dict], compare: list[dict], cost: dict, provenance: dict, missing: list[dict]) -> dict:
    return {"schema_version": SCHEMA_VERSION, "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "video": video, "observation": observation, "analytics": analytics, "retention_join": retention_join,
            "retention_top_drops": top_drops(retention_join), "traffic_sources": traffic, "comments": comments,
            "compare": compare, "cost": cost, "provenance": provenance, "missing": missing}


def _fmt(v, nd=2):
    return "—" if v is None else (f"{v:.{nd}f}" if isinstance(v, float) else str(v))


def render_observations_md(b: dict) -> str:
    v, obs = b["video"], b.get("observation") or {}
    L = [f"# Observations: {v.get('title','')} (`{v.get('video_id')}`)", "",
         f"- duration {v.get('duration_sec')}s · own channel: {'yes' if v.get('is_own_channel') else 'no'} · model {b['provenance'].get('model')} · mode {b['provenance'].get('mode')}",
         f"- cost [EST]: {_fmt(b['cost'].get('usd_est'), 4)} USD · tokens {b['cost'].get('tokens', {})}", ""]
    if obs:
        L += ["## First 10 seconds (hook)", obs.get("hook_first_10s", ""), "", "## Structure timeline",
              "| Segment | Label | On screen | Said | On-screen text | B-roll |", "|---|---|---|---|---|---|"]
        for s in obs.get("segments", []):
            L.append(f"| {s['start']}~{s['end']} | {s.get('label','')} | {s.get('what_is_shown','')} | {s.get('what_is_said','')} | {s.get('on_screen_text','')} | {s.get('b_roll','')} |")
        L += ["", "## CTA moments", *([f"- {c}" for c in obs.get("cta_moments", [])] or ["- none"]), "",
              "## Claims and numbers stated in the video", *([f"- {c}" for c in obs.get("claims_made", [])] or ["- none"]), ""]
    a = b.get("analytics") or {}
    if a.get("available"):
        t = a.get("totals") or {}
        L += ["## Analytics totals", f"- views {t.get('views')} · avg view duration {_fmt(t.get('averageViewDuration'),0)}s ({_fmt(t.get('averageViewPercentage'))}%) · likes {t.get('likes')} · comments {t.get('comments')} · shares {t.get('shares')} · subscribers +{t.get('subscribersGained')}/-{t.get('subscribersLost')}", ""]
        if b.get("retention_join"):
            L += ["## Retention × timeline (audienceWatchRatio start→end, drop in %p, relative performance)", "| Segment | Label | Start | End | Drop | Rel. perf | Points |", "|---|---|---|---|---|---|---|"]
            for j in b["retention_join"]:
                L.append(f"| {j['start']}~{j['end']} | {j['label']} | {_fmt(j['watch_start'])} | {_fmt(j['watch_end'])} | {_fmt(j['drop_pct'])} | {_fmt(j['rel_perf_avg'],3)} | {j['points']} |")
            L += ["", "### Biggest drop-off segments", *[f"- {d['start']}~{d['end']} {d['label']}: -{_fmt(d['drop_pct'])}%p" for d in b.get("retention_top_drops", [])], ""]
        if b.get("traffic_sources"):
            L += ["## Traffic sources", *[f"- {t['source_type']}: {t['views']}" for t in b["traffic_sources"]], ""]
    else:
        L += ["## Analytics", f"- not available: {a.get('reason','')}", ""]
    if b.get("comments"):
        L += [f"## Comments: {len(b['comments'])} (full text in bundle.json)", ""]
    th = b.get("thumbnail_observation")
    if th:
        L += ["## Thumbnail observation", f"- text: {th.get('visible_text','')}", f"- elements: {', '.join(th.get('visual_elements', []))}",
              f"- implied promise: {th.get('implied_promise','')}", f"- emotion: {th.get('emotion','')}", ""]
    L += ["## Not collected", *([f"- {m['item']}: {m['reason']}" for m in b.get("missing", [])] or ["- none"]), ""]
    return "\n".join(L)


def write_outputs(out_dir: str | Path, video_id: str, bundle: dict) -> tuple[Path, Path]:
    d = Path(out_dir) / video_id
    d.mkdir(parents=True, exist_ok=True)
    bp, op = d / "bundle.json", d / "observations.md"
    bp.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")
    op.write_text(render_observations_md(bundle), encoding="utf-8")
    return bp, op
