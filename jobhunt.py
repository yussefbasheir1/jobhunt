import flet as ft
import json, os, threading, webbrowser
from datetime import datetime
from searcher import run_search, run_all_profiles, SEARCH_PROFILES

# ── Data ───────────────────────────────────────────────────────────────────────
JOBS_FILE = "jobs.json"

def load_jobs():
    if not os.path.exists(JOBS_FILE): return []
    try:
        with open(JOBS_FILE, "r", encoding="utf-8") as f: return json.load(f)
    except: return []

def save_jobs(jobs):
    with open(JOBS_FILE, "w", encoding="utf-8") as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)

# ── Colors ─────────────────────────────────────────────────────────────────────
BG     = "#080b14"
PANEL  = "#0e1420"
CARD   = "#111827"
CYAN   = "#00f5ff"
GREEN  = "#00cc66"
PINK   = "#e94560"
ORANGE = "#ff9944"
PURPLE = "#aa88ff"
YELLOW = "#ffd700"
TEXT   = "#e8eaf0"
DIM    = "#8892a4"
BORDER = "#1e2d42"

STATUS_COLORS = {
    "new": CYAN, "saved": YELLOW, "applied": GREEN,
    "interview": PURPLE, "rejected": PINK, "offer": ORANGE,
}

def score_color(s):
    if s >= 70: return GREEN
    if s >= 40: return ORANGE
    return PINK

# ── Main ───────────────────────────────────────────────────────────────────────
def main(page: ft.Page):
    page.title       = "JobHunt"
    page.theme_mode  = ft.ThemeMode.DARK
    page.bgcolor     = BG
    page.padding     = 0
    page.window.width  = 1200
    page.window.height = 800

    # ── Shared state ──────────────────────────────────────────────────────────
    saved_jobs   = load_jobs()
    search_results = []
    current_view = ["home"]   # list so lambda can mutate it
    is_searching = [False]

    # ── Main content area ──────────────────────────────────────────────────────
    content = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO)
    status  = ft.Text("Ready", size=11, color=DIM)
    ring    = ft.ProgressRing(width=14, height=14, stroke_width=2,
                              color=CYAN, visible=False)

    # ── Helpers ────────────────────────────────────────────────────────────────
    def score_badge(score):
        return ft.Container(
            ft.Text(f"{score}%", size=10, weight="bold",
                   color=BG if score >= 40 else TEXT),
            bgcolor=score_color(score), border_radius=4,
            padding=ft.Padding.symmetric(horizontal=8, vertical=2))

    def chip(text, color):
        return ft.Container(
            ft.Text(text, size=9, color=color),
            border=ft.Border.all(1, color), border_radius=4,
            padding=ft.Padding.symmetric(horizontal=6, vertical=2))

    def job_card(job, show_actions=True):
        jid = job.get("id","")
        is_saved = any(j["id"] == jid for j in saved_jobs)

        def toggle_save(e):
            nonlocal saved_jobs
            if is_saved:
                saved_jobs = [j for j in saved_jobs if j["id"] != jid]
            else:
                j2 = dict(job); j2["status"] = "saved"; j2["saved"] = True
                saved_jobs.append(j2)
            save_jobs(saved_jobs)
            refresh()

        def set_status(e, s):
            for j in saved_jobs:
                if j["id"] == jid: j["status"] = s
            save_jobs(saved_jobs)
            refresh()

        matched = [
            chip(k, CYAN) for k in job.get("matched", [])[:5]
        ]

        src_colors = {"RemoteOK": GREEN, "Adzuna": PURPLE, "Web Search": CYAN}
        src_color  = src_colors.get(job.get("source",""), DIM)

        cur_status = next((j.get("status","saved") for j in saved_jobs if j["id"]==jid), None)

        rows = [
            ft.Row([
                ft.Column([
                    ft.Text(job.get("title","No title"), size=13,
                           weight="bold", color=TEXT),
                    ft.Text(job.get("company",""), size=11, color=DIM),
                ], expand=True, spacing=2),
                ft.Row([
                    score_badge(job.get("score",0)),
                    chip(job.get("source",""), src_color),
                ], spacing=6),
            ]),
            ft.Row([
                ft.Icon(ft.Icons.LOCATION_ON, size=12, color=DIM),
                ft.Text(job.get("location",""), size=11, color=DIM),
                ft.Container(width=10),
                ft.Icon(ft.Icons.ATTACH_MONEY, size=12, color=DIM),
                ft.Text(job.get("salary","") or "Not listed", size=11, color=DIM),
            ], spacing=3),
            ft.Text(job.get("description","")[:180]+"...", size=11, color=DIM),
        ]

        if matched:
            rows.append(ft.Row(matched, wrap=True, spacing=4))

        if show_actions:
            action_row = ft.Row([
                ft.TextButton("🔗 Open",
                    on_click=lambda e: webbrowser.open(job.get("url","")),
                    style=ft.ButtonStyle(color=CYAN)),
                ft.TextButton(
                    "🔖 Remove" if is_saved else "🔖 Save",
                    on_click=toggle_save,
                    style=ft.ButtonStyle(color=PINK if is_saved else YELLOW)),
            ], spacing=4)

            if is_saved and cur_status:
                for s, sc in STATUS_COLORS.items():
                    if s in ("new",): continue
                    action_row.controls.append(
                        ft.TextButton(s.capitalize(),
                            on_click=lambda e, st=s: set_status(e, st),
                            style=ft.ButtonStyle(color=sc)))

            rows.append(action_row)

            if is_saved and cur_status:
                rows.insert(1, ft.Container(
                    ft.Text(cur_status.upper(), size=9, weight="bold", color=BG),
                    bgcolor=STATUS_COLORS.get(cur_status, DIM),
                    border_radius=4,
                    padding=ft.Padding.symmetric(horizontal=6, vertical=2)))

        return ft.Container(
            ft.Column(rows, spacing=8),
            bgcolor=CARD,
            border=ft.Border.all(1, BORDER),
            border_radius=10, padding=16,
            margin=ft.Margin.only(bottom=10))

    # ── Views ──────────────────────────────────────────────────────────────────
    def view_home():
        kw_field  = ft.TextField(
            hint_text="e.g. game developer unity junior",
            value="game developer unity python",
            expand=True, bgcolor=PANEL,
            border_color=BORDER, focused_border_color=CYAN,
            color=TEXT, hint_style=ft.TextStyle(color=DIM),
            prefix_icon=ft.Icons.SEARCH)

        loc_field = ft.TextField(
            hint_text="remote / cairo",
            value="remote cairo", width=200,
            bgcolor=PANEL, border_color=BORDER,
            focused_border_color=CYAN, color=TEXT,
            hint_style=ft.TextStyle(color=DIM),
            prefix_icon=ft.Icons.LOCATION_ON)

        def do_search(kw, loc):
            if is_searching[0]: return
            is_searching[0] = True
            ring.visible = True
            status.value = f"Searching: {kw}..."
            page.update()

            def run():
                try:
                    jobs = run_search(kw, loc,
                        on_progress=lambda m: setattr(status, 'value', m) or page.update())
                    search_results.clear()
                    search_results.extend(jobs)
                    status.value = f"✅ Found {len(jobs)} jobs"
                except Exception as ex:
                    status.value = f"❌ {ex}"
                finally:
                    is_searching[0] = False
                    ring.visible = False
                    page.run_task(go_results)

            threading.Thread(target=run, daemon=True).start()

        async def go_results():
            show_view("results")

        def do_all(e):
            if is_searching[0]: return
            is_searching[0] = True
            ring.visible = True
            status.value = "Running all profiles..."
            page.update()

            def run():
                try:
                    jobs = run_all_profiles(
                        on_progress=lambda m: setattr(status,'value',m) or page.update())
                    search_results.clear()
                    search_results.extend(jobs)
                    status.value = f"✅ Found {len(jobs)} jobs"
                except Exception as ex:
                    status.value = f"❌ {ex}"
                finally:
                    is_searching[0] = False
                    ring.visible = False
                    page.run_task(go_results)

            threading.Thread(target=run, daemon=True).start()

        saved_c    = len(saved_jobs)
        applied_c  = len([j for j in saved_jobs if j.get("status")=="applied"])
        interview_c= len([j for j in saved_jobs if j.get("status")=="interview"])

        def stat(val, label, color):
            return ft.Container(
                ft.Column([
                    ft.Text(str(val), size=28, weight="bold", color=color),
                    ft.Text(label, size=11, color=DIM),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
                bgcolor=CARD, border=ft.Border.all(1, BORDER),
                border_radius=10, padding=20, expand=True)

        profile_btns = ft.Row([
            ft.Container(
                ft.Text(p["title"], size=11, color=CYAN),
                border=ft.Border.all(1, CYAN), border_radius=20,
                padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                on_click=lambda e, p=p: do_search(
                    p["keywords"],
                    "remote cairo" if p["cairo"] else "remote"),
                ink=True)
            for p in SEARCH_PROFILES
        ], wrap=True, spacing=8)

        return [
            ft.Container(height=32),
            ft.Text("◈ JOBHUNT", size=32, weight="bold", color=CYAN),
            ft.Text("Find your next role in game dev & tech", size=13, color=DIM),
            ft.Container(height=24),
            ft.Row([stat(saved_c,"Saved",YELLOW),
                    stat(applied_c,"Applied",GREEN),
                    stat(interview_c,"Interviews",PURPLE)], spacing=12),
            ft.Container(height=20),
            ft.Container(
                ft.Column([
                    ft.Text("Search Jobs", size=14, weight="bold", color=TEXT),
                    ft.Container(height=8),
                    ft.Row([kw_field, loc_field,
                            ft.FilledButton("Search", bgcolor=CYAN, color=BG,
                                height=48,
                                on_click=lambda e: do_search(
                                    kw_field.value, loc_field.value))
                            ], spacing=10),
                    ft.Container(height=10),
                    ft.Row([ft.Text("Quick:", size=11, color=DIM), profile_btns],
                           spacing=10, wrap=True),
                    ft.Container(height=6),
                    ft.TextButton("✨ Search all profiles at once",
                        on_click=do_all,
                        style=ft.ButtonStyle(color=PURPLE)),
                ]),
                bgcolor=CARD, border=ft.Border.all(1, BORDER),
                border_radius=12, padding=20),
        ]

    def view_results():
        if not search_results:
            return [
                ft.Container(height=60),
                ft.Icon(ft.Icons.SEARCH_OFF, size=64, color=DIM),
                ft.Text("No results yet — run a search first",
                       size=16, color=DIM),
                ft.TextButton("Go to Home",
                    on_click=lambda e: show_view("home"),
                    style=ft.ButtonStyle(color=CYAN)),
            ]

        filter_val = ["all"]

        def set_filter(f):
            filter_val[0] = f
            fj2 = get_filtered(f)
            content.controls = [
                ft.Row([
                    ft.Text(f"Results — {len(fj2)} jobs", size=18,
                           weight="bold", color=TEXT),
                    ft.Text(f"(total: {len(search_results)})", size=12, color=DIM),
                ], spacing=8),
                build_tabs(f),
                ft.Divider(color=BORDER),
            ] + [job_card(j) for j in fj2]
            nav_col.controls = build_nav()
            page.update()

        def get_filtered(f):
            if f == "high":   return [j for j in search_results if j.get("score",0)>=60]
            if f == "remote": return [j for j in search_results if "remote" in j.get("location","").lower()]
            if f == "cairo":  return [j for j in search_results if "cairo"  in j.get("location","").lower()]
            return search_results

        def build_tabs(active):
            return ft.Row([
                ft.TextButton(label,
                    style=ft.ButtonStyle(color=CYAN if active==key else DIM),
                    on_click=lambda e, k=key: set_filter(k))
                for label, key in [("All","all"),("High Match","high"),
                                    ("Remote","remote"),("Cairo","cairo")]
            ], spacing=4)

        fj = get_filtered("all")

        return [
            ft.Row([
                ft.Text(f"Results — {len(fj)} jobs", size=18,
                       weight="bold", color=TEXT),
                ft.Text(f"(total: {len(search_results)})", size=12, color=DIM),
            ], spacing=8),
            build_tabs("all"),
            ft.Divider(color=BORDER),
        ] + [job_card(j) for j in fj]

    def view_saved():
        if not saved_jobs:
            return [
                ft.Container(height=60),
                ft.Icon(ft.Icons.BOOKMARK_BORDER, size=64, color=DIM),
                ft.Text("No saved jobs yet", size=16, color=DIM),
            ]

        groups = {}
        for j in saved_jobs:
            s = j.get("status","saved")
            groups.setdefault(s, []).append(j)

        items = [
            ft.Row([
                ft.Text(f"Saved Jobs — {len(saved_jobs)}",
                       size=18, weight="bold", color=TEXT),
                ft.TextButton("📊 Export Excel",
                    style=ft.ButtonStyle(color=GREEN),
                    on_click=lambda e: do_export()),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Divider(color=BORDER),
        ]
        for status_key, group in groups.items():
            sc = STATUS_COLORS.get(status_key, DIM)
            items.append(ft.Container(
                ft.Text(f"{status_key.upper()} ({len(group)})",
                       size=11, weight="bold", color=sc),
                margin=ft.Margin.only(top=12, bottom=4)))
            items.extend([job_card(j, show_actions=True) for j in group])
        return items

    def view_settings():
        kw = ft.TextField(label="Default Keywords",
            value="game developer unity python",
            bgcolor=PANEL, border_color=BORDER,
            focused_border_color=CYAN, color=TEXT,
            label_style=ft.TextStyle(color=DIM))

        return [
            ft.Text("Settings", size=22, weight="bold", color=TEXT),
            ft.Divider(color=BORDER),
            ft.Container(
                ft.Column([
                    ft.Text("Your Skills", size=14, weight="bold", color=CYAN),
                    ft.Container(height=8),
                    ft.Row([chip(s, CYAN) for s in
                            ["Python","Unity","C#","Game Design","Ren'Py","Godot"]],
                           wrap=True, spacing=6),
                    ft.Container(height=16),
                    kw,
                    ft.Container(height=12),
                    ft.FilledButton("Save", bgcolor=CYAN, color=BG,
                        on_click=lambda e: page.show_snack_bar(
                            ft.SnackBar(ft.Text("Saved!", color=BG),
                                       bgcolor=GREEN))),
                ]),
                bgcolor=CARD, border=ft.Border.all(1, BORDER),
                border_radius=12, padding=20),
        ]

    def do_export():
        try:
            from exporter import export_excel
            export_excel(saved_jobs)
            page.show_snack_bar(
                ft.SnackBar(ft.Text("✅ Exported!", color=BG), bgcolor=GREEN))
        except Exception as ex:
            page.show_snack_bar(
                ft.SnackBar(ft.Text(f"❌ {ex}", color=BG), bgcolor=PINK))

    # ── Navigation ─────────────────────────────────────────────────────────────
    def show_view(name):
        current_view[0] = name
        views = {"home": view_home, "results": view_results,
                 "saved": view_saved, "settings": view_settings}
        content.controls = views.get(name, view_home)()
        # Rebuild nav for active state
        nav_col.controls = build_nav()
        page.update()

    def refresh():
        show_view(current_view[0])

    def nav_item(icon, label, view):
        active = current_view[0] == view
        return ft.Container(
            ft.Column([
                ft.Icon(icon, size=20, color=CYAN if active else DIM),
                ft.Text(label, size=9, color=CYAN if active else DIM),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
            padding=ft.Padding.symmetric(horizontal=16, vertical=10),
            border_radius=8,
            bgcolor=CARD if active else "transparent",
            on_click=lambda e, v=view: show_view(v),
            ink=True)

    def build_nav():
        return [
            ft.Container(
                ft.Text("◈", size=22, weight="bold", color=CYAN),
                padding=ft.Padding.symmetric(vertical=16),
                alignment=ft.alignment.Alignment(0, 0)),
            ft.Divider(color=BORDER, height=1),
            ft.Container(height=8),
            ft.Column([
                nav_item(ft.Icons.HOME_OUTLINED,    "Home",     "home"),
                nav_item(ft.Icons.SEARCH,            "Results",  "results"),
                nav_item(ft.Icons.BOOKMARK_OUTLINED, "Saved",    "saved"),
                nav_item(ft.Icons.SETTINGS_OUTLINED, "Settings", "settings"),
            ], spacing=4),
        ]

    # ── Build page ─────────────────────────────────────────────────────────────
    nav_col = ft.Column(controls=build_nav())

    nav_bar = ft.Container(
        nav_col, width=80, bgcolor=PANEL,
        border=ft.Border.only(right=ft.BorderSide(1, BORDER)))

    top_bar = ft.Container(
        ft.Row([
            ft.Text("JobHunt", size=15, weight="bold", color=TEXT),
            ft.Row([ring, status], spacing=8),
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        bgcolor=PANEL, padding=ft.Padding.symmetric(horizontal=24, vertical=12),
        border=ft.Border.only(bottom=ft.BorderSide(1, BORDER)))

    content.controls = view_home()

    page.add(ft.Row([
        nav_bar,
        ft.Column([
            top_bar,
            ft.Container(
                content=content, expand=True,
                padding=ft.Padding.symmetric(horizontal=24, vertical=16)),
        ], expand=True, spacing=0),
    ], expand=True, spacing=0))

ft.run(main)