#!/usr/bin/env python3
"""Paper 027: full-population audit of schedule DEFINITION files on disk.
Scans read-only copies: ~/workspace/cron.d/**, ~/workspace/system-cron.d/**,
~/workspace/goals/*/crons/** (all *.md). Counts email-pattern matches only
(strings never extracted). Cross-checks against parent cron.list snapshot (51).
"""
import json, re, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path

HOME = Path.home()
WS = HOME / "workspace"
OUT = WS / "goals/goal/hidden_files/audit-027/audit-027-results.json"
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
SNAPSHOT = {"source": "parent cron.list include_disabled=true, 2026-11-24 ~05:46 JST",
            "total": 51, "enabled": 50, "disabled": 1,
            "disabled_ids": ["muse-use-cases-report-20261106"],
            "feed_pulse_jobs": 24, "feed_pulse_ids_pattern": "feed-pulse-00..23"}

def parse_frontmatter(text):
    """Very small YAML-subset parser for the fields we need. Returns dict + set of parseable fields."""
    fm = {}
    if not text.startswith("---"):
        return fm, set()
    end = text.find("\n---", 3)
    if end == -1:
        return fm, set()
    block = text[3:end]
    cur_section = None
    for line in block.splitlines():
        if not line.strip() or line.lstrip().startswith("-"):
            continue
        indent = len(line) - len(line.lstrip())
        m = re.match(r"\s*([A-Za-z_]+):\s*(.*)$", line)
        if not m:
            continue
        key, val = m.group(1), m.group(2).strip()
        if indent == 0:
            cur_section = key if val == "" else None
            if val != "":
                fm[key] = val
        elif cur_section == "schedule":
            fm.setdefault("schedule", {})[key] = val
        elif cur_section == "metadata":
            fm.setdefault("metadata", {})[key] = val
    got = set()
    for f in ("id", "enabled", "owner", "mode"):
        if f in fm:
            got.add(f)
    if "schedule" in fm:
        got.add("schedule")
    return fm, got

def interval_hours(s):
    if not s:
        return None
    m = re.fullmatch(r"(\d+(?:\.\d+)?)(m|h|d|s)", s.strip())
    if not m:
        return None
    v, u = float(m.group(1)), m.group(2)
    return {"s": v/3600, "m": v/60, "h": v, "d": v*24}[u]

def main():
    trees = {"cron.d": WS/"cron.d", "system-cron.d": WS/"system-cron.d", "goals": WS/"goals"}
    files = []  # per-file records
    tree_exists = {}
    for tree, root in trees.items():
        tree_exists[tree] = root.exists()
        if not root.exists():
            continue
        if tree == "goals":
            paths = sorted(root.glob("*/crons/**/*.md"))
        else:
            paths = sorted(root.rglob("*.md"))
        for p in paths:
            raw = p.read_bytes()
            text = raw.decode("utf-8", errors="replace")
            fm, got = parse_frontmatter(text)
            sched = fm.get("schedule", {}) if isinstance(fm.get("schedule"), dict) else {}
            # kind: frontmatter schedule.kind > filename __kind@ > path component
            kind = sched.get("kind")
            kind_source = "frontmatter"
            if not kind:
                m = re.search(r"__(daily|weekly|interval|hourly|minutely|runonce|monthly|yearly|secondly)@", p.name)
                if m:
                    kind, kind_source = m.group(1), "filename"
            if not kind:
                for part in p.parts:
                    if part in ("daily","weekly","hourly","minutely","monthly","runonce","yearly","secondly"):
                        kind, kind_source = part, "path"
                        break
            if not kind:
                kind, kind_source = "unknown", "none"
            # interval length: frontmatter every > filename interval@X
            every = sched.get("every")
            if not every:
                m = re.search(r"interval@(\d+[mhds])", p.name)
                every = m.group(1) if m else None
            # daily/weekly fire time: frontmatter time > filename @HH:MM
            fire_time = sched.get("time")
            if not fire_time:
                m = re.search(r"@(\d{2}:\d{2}(?::\d{2})?)", p.name)
                fire_time = m.group(1) if m else None
            owner = fm.get("owner")
            if not owner and tree == "goals":
                # path: goals/<slug>/crons/...
                try:
                    owner = "goal:" + p.relative_to(root).parts[0]
                except Exception:
                    owner = None
            enabled_raw = fm.get("enabled")
            enabled = True if enabled_raw == "true" else (False if enabled_raw == "false" else None)
            subdir = ""
            if tree == "cron.d":
                rel = p.relative_to(root)
                subdir = rel.parts[0] if len(rel.parts) > 1 else "(root)"
            files.append({
                "path": str(p.relative_to(WS)), "tree": tree, "subdir": subdir,
                "id": fm.get("id"), "enabled": enabled, "owner": owner,
                "mode": fm.get("mode"), "kind": kind, "kind_source": kind_source,
                "every": every, "fire_time": fire_time,
                "size_bytes": len(raw), "parseable_fields": sorted(got),
                "email_pattern_matches": len(EMAIL_RE.findall(text)),
                "archived": ("_archive" in p.parts), "invalid": ("_invalid" in p.parts),
            })
    total = len(files)
    by_tree = Counter(f["tree"] for f in files)
    by_kind = Counter(f["kind"] for f in files)
    by_owner = Counter(f["owner"] or "(null)" for f in files)
    by_mode = Counter(f["mode"] or "(none)" for f in files)
    enabled_known = [f for f in files if f["enabled"] is not None]
    sizes = [f["size_bytes"] for f in files]
    biggest = max(files, key=lambda f: f["size_bytes"]) if files else None
    # duplicate daily fire times (all files, and live-only subset)
    def dup_times(subset):
        c = Counter(f["fire_time"] for f in subset if f["kind"] == "daily" and f["fire_time"])
        return {t: {"count": n, "ids": [f["id"] for f in subset if f["kind"]=="daily" and f["fire_time"]==t]}
                for t, n in sorted(c.items()) if n > 1}
    live = [f for f in files if not f["archived"] and not f["invalid"]]
    # estimated fires per day
    def fires_per_day(subset):
        total_f, detail, unknown = 0.0, {}, []
        for f in subset:
            k = f["kind"]
            if k == "daily": v = 1.0
            elif k == "weekly": v = 1/7
            elif k == "monthly": v = 1/30.4375
            elif k == "yearly": v = 1/365.25
            elif k == "runonce": v = 0.0
            elif k in ("interval", "hourly", "minutely"):
                h = interval_hours(f["every"])
                if h is None or h <= 0:
                    unknown.append(f["id"]); continue
                v = 24.0/h
            else:
                unknown.append(f["id"]); continue
            total_f += v; detail[f["id"] or f["path"]] = round(v, 4)
        return round(total_f, 2), detail, unknown
    fpd_all, det_all, unk_all = fires_per_day(files)
    fpd_live, det_live, unk_live = fires_per_day(live)
    results = {
        "audit": "paper-027 schedule definition files full-population audit",
        "snapshot_date": "2026-11-24",
        "trees_scanned": {t: {"path": str(trees[t].relative_to(WS)), "exists": tree_exists[t]} for t in trees},
        "total_files": total,
        "by_tree": dict(by_tree), "by_kind": dict(by_kind),
        "by_owner": dict(by_owner.most_common()), "by_mode": dict(by_mode),
        "cron_d_subdirs": dict(Counter(f["subdir"] for f in files if f["tree"]=="cron.d")),
        "archived_files": sum(1 for f in files if f["archived"]),
        "invalid_files": sum(1 for f in files if f["invalid"]),
        "live_files_excl_archive_invalid": len(live),
        "live_by_tree": dict(Counter(f["tree"] for f in live)),
        "live_by_kind": dict(Counter(f["kind"] for f in live)),
        "live_by_owner": dict(Counter(f["owner"] or "(null)" for f in live).most_common()),
        "enabled_parseable_files": len(enabled_known),
        "enabled_true": sum(1 for f in enabled_known if f["enabled"]),
        "enabled_false": sum(1 for f in enabled_known if not f["enabled"]),
        "enabled_false_ids": [f["id"] for f in enabled_known if not f["enabled"]],
        "field_parseability": {fld: sum(1 for f in files if fld in f["parseable_fields"])
                               for fld in ("id","enabled","owner","mode","schedule")},
        "size_bytes": {"total": sum(sizes), "median": statistics.median(sizes) if sizes else None,
                       "mean": round(statistics.mean(sizes),1) if sizes else None,
                       "min": min(sizes) if sizes else None,
                       "max": biggest["size_bytes"] if biggest else None,
                       "max_id": biggest["id"] if biggest else None,
                       "max_path": biggest["path"] if biggest else None},
        "duplicate_daily_fire_times_all": dup_times(files),
        "duplicate_daily_fire_times_live": dup_times(live),
        "daily_fire_times_live": sorted({f["fire_time"] for f in live if f["kind"]=="daily" and f["fire_time"]}),
        "estimated_fires_per_day_all_files": fpd_all,
        "estimated_fires_per_day_live_files": fpd_live,
        "fires_unknown_interval_ids_live": unk_live,
        "email_pattern_matches_total": sum(f["email_pattern_matches"] for f in files),
        "email_pattern_matches_live": sum(f["email_pattern_matches"] for f in live),
        "files_with_email_matches": sum(1 for f in files if f["email_pattern_matches"]>0),
        "cross_check_snapshot": SNAPSHOT,
        "cross_check": {
            "snapshot_total": SNAPSHOT["total"], "disk_total_files": total,
            "disk_live_files": len(live),
            "difference_snapshot_minus_disk_live": SNAPSHOT["total"] - len(live),
            "difference_snapshot_minus_disk_total": SNAPSHOT["total"] - total,
            "feed_pulse_files_on_disk": sum(1 for f in files if f["id"] and f["id"].startswith("feed-pulse")),
            "system_cron_d_exists": tree_exists["system-cron.d"],
            "note": "Discrepancies are reported, not hidden: see evidence notes for interpretation."},
        "files": files,
    }
    OUT.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in results.items() if k != "files"}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
