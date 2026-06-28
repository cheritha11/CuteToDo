"""
CuteTodo — main Flet application
"""
from __future__ import annotations
import flet as ft
from datetime import datetime
from typing import Optional, List

from themes.colors import *
from config import *
from core.task_manager import TaskManager
from core.export import export_csv, export_pdf
from models.task import Task


# ── helpers ──────────────────────────────────────────────────────────────────
def _pri_color(p: str) -> str:
    return {"High": PRIORITY_HIGH, "Medium": PRIORITY_MEDIUM, "Low": PRIORITY_LOW}.get(p, SHADOW)


def _cat_color(c: str) -> str:
    return CAT_COLORS.get(c, SHADOW)


def _chip(label: str, bg: str, fg: str = TEXT_DARK, size: int = 10) -> ft.Container:
    return ft.Container(
        content=ft.Text(label, size=size, color=fg, weight=ft.FontWeight.W_600),
        bgcolor=bg, border_radius=20,
        padding=ft.Padding(left=8, right=8, top=3, bottom=3)
,
    )


# ── Add / Edit dialog ─────────────────────────────────────────────────────────
class TaskDialog(ft.AlertDialog):
    def __init__(self, page: ft.Page, manager: TaskManager,
                 on_saved, task: Optional[Task] = None):
        self._page    = page
        self._manager = manager
        self._on_saved = on_saved
        self._task    = task
        editing       = task is not None

        self._title_field = ft.TextField(
            value=task.title if editing else "",
            hint_text="What do you want to accomplish?",
            border_color=SHADOW,
            focused_border_color=COFFEE_BROWN,
            border_radius=12,
            bgcolor=SURFACE,
            color=TEXT_DARK,
            cursor_color=COFFEE_BROWN,
            text_size=14,
            autofocus=True,
        )
        self._note_field = ft.TextField(
            value=task.note if editing else "",
            hint_text="Add a note… (optional)",
            border_color=SHADOW,
            focused_border_color=COFFEE_BROWN,
            border_radius=12,
            bgcolor=SURFACE,
            color=TEXT_DARK,
            cursor_color=COFFEE_BROWN,
            text_size=13,
            multiline=True, min_lines=2, max_lines=4,
        )
        self._due_field = ft.TextField(
            value=task.due_date if editing else "",
            hint_text="YYYY-MM-DD  (optional)",
            border_color=SHADOW,
            focused_border_color=COFFEE_BROWN,
            border_radius=12,
            bgcolor=SURFACE,
            color=TEXT_DARK,
            cursor_color=COFFEE_BROWN,
            text_size=13,
        )

        self._cat_dd = ft.Dropdown(
            value=task.category if editing else "Personal",
            options=[ft.dropdown.Option(c) for c in CATEGORIES],
            border_color=SHADOW,
            focused_border_color=COFFEE_BROWN,
            border_radius=12,
            bgcolor=SURFACE,
            color=TEXT_DARK,
            text_size=13,
        )
        self._pri_dd = ft.Dropdown(
            value=task.priority if editing else "Medium",
            options=[ft.dropdown.Option(p) for p in PRIORITIES],
            border_color=SHADOW,
            focused_border_color=COFFEE_BROWN,
            border_radius=12,
            bgcolor=SURFACE,
            color=TEXT_DARK,
            text_size=13,
        )

        self._err = ft.Text("", color=DANGER, size=12)

        super().__init__(
            bgcolor=PAPER,
            shape=ft.RoundedRectangleBorder(radius=18),
            title=ft.Text("✏️ Edit Goal" if editing else "✨ Add New Goal",
                          size=18, weight=ft.FontWeight.W_700, color=DARK_BROWN),
            content=ft.Container(
                width=420,
                content=ft.Column([
                    ft.Text("What's the goal?", size=12,
                            color=TEXT_MUTED, weight=ft.FontWeight.W_600),
                    self._title_field,
                    ft.Row([
                        ft.Column([
                            ft.Text("Category", size=12, color=TEXT_MUTED,
                                    weight=ft.FontWeight.W_600),
                            self._cat_dd,
                        ], expand=1),
                        ft.Column([
                            ft.Text("Priority", size=12, color=TEXT_MUTED,
                                    weight=ft.FontWeight.W_600),
                            self._pri_dd,
                        ], expand=1),
                    ], spacing=12),
                    ft.Text("Due date", size=12, color=TEXT_MUTED,
                            weight=ft.FontWeight.W_600),
                    self._due_field,
                    ft.Text("Note", size=12, color=TEXT_MUTED,
                            weight=ft.FontWeight.W_600),
                    self._note_field,
                    self._err,
                ], spacing=10, tight=True),
            ),
            actions=[
                ft.TextButton("Cancel", on_click=self._cancel,
                              style=ft.ButtonStyle(color=TEXT_MUTED)),
                ft.ElevatedButton(
                    "Save  ✓" if editing else "Add Goal  ✨",
                    on_click=self._save,
                    style=ft.ButtonStyle(
                        bgcolor=COFFEE_BROWN, color=WHITE,
                        shape=ft.RoundedRectangleBorder(radius=12),
                        elevation=2,
                    ),
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

    def _cancel(self, _):
        self.open = False
        self._page.update()

    def _save(self, _):
        title = self._title_field.value.strip()
        if not title:
            self._err.value = "Please enter a title ☕"
            self._page.update()
            return
        if self._task:
            self._manager.update(
                self._task.id,
                title=title,
                category=self._cat_dd.value,
                priority=self._pri_dd.value,
                note=self._note_field.value.strip(),
                due_date=self._due_field.value.strip(),
            )
        else:
            self._manager.add(Task(
                title=title,
                category=self._cat_dd.value or "Personal",
                priority=self._pri_dd.value or "Medium",
                note=self._note_field.value.strip(),
                due_date=self._due_field.value.strip(),
            ))
        self.open = False
        self._page.update()
        self._on_saved()


# ── Task Card ─────────────────────────────────────────────────────────────────
class TaskCard(ft.AnimatedSwitcher):
    """Paper-style card with check, edit and delete."""

    def __init__(self, task: Task, manager: TaskManager,
                 page: ft.Page, on_refresh):
        self._task       = task
        self._manager    = manager
        self._page       = page
        self._on_refresh = on_refresh
        self._visible    = True

        super().__init__(
            content=self._build(),
            transition=ft.AnimatedSwitcherTransition.SCALE,
            duration=300,
            reverse_duration=200,
            switch_in_curve=ft.AnimationCurve.EASE_OUT,
            switch_out_curve=ft.AnimationCurve.EASE_IN,
        )

    def _build(self) -> ft.Control:
        t = self._task
        done_style = ft.TextDecoration.LINE_THROUGH if t.done else ft.TextDecoration.NONE
        title_color = DONE_TEXT if t.done else TEXT_DARK

        # Priority dot
        pri_dot = ft.Container(
            width=10, height=10,
            border_radius=10,
            bgcolor=_pri_color(t.priority),
            tooltip=f"{t.priority} priority",
        )

        # Due date badge
        due_badge = None
        if t.due_date:
            overdue = t.is_overdue
            due_badge = ft.Container(
                content=ft.Row([
                    ft.Icon(ft.Icons.CALENDAR_TODAY_OUTLINED, size=11,
                            color=DANGER if overdue else TEXT_MUTED),
                    ft.Text(t.due_date, size=10,
                            color=DANGER if overdue else TEXT_MUTED),
                ], spacing=3, tight=True),
            )

        note_row = ft.Text(t.note, size=11, color=TEXT_MUTED,
                           max_lines=1, overflow=ft.TextOverflow.ELLIPSIS) if t.note else ft.Container()

        card = ft.Container(
            content=ft.Row([
                # ── checkbox ────────────────────────────────────────────────
                ft.GestureDetector(
                    content=ft.Container(
                        content=ft.Icon(
                            ft.Icons.CHECK_CIRCLE if t.done
                            else ft.Icons.RADIO_BUTTON_UNCHECKED,
                            color=ACCENT_GREEN if t.done else SHADOW,
                            size=22,
                        ),
                        animate_scale=ft.Animation(300, ft.AnimationCurve.BOUNCE_OUT),
                    ),
                    on_tap=lambda e: self._toggle(),
                ),
                # ── body ─────────────────────────────────────────────────────
                ft.Column([
                    ft.Row([
                        pri_dot,
                        ft.Text(
                            t.title, size=14,
                            weight=ft.FontWeight.W_600 if not t.done else ft.FontWeight.W_400,
                            color=title_color,
                            #decoration=done_style,
                            expand=True,
                            max_lines=2,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                    ], spacing=6),
                    note_row,
                    ft.Row([
                        _chip(t.category, _cat_color(t.category)),
                        *([ due_badge ] if due_badge else []),
                    ], spacing=6),
                ], expand=True, spacing=4),
                # ── actions ──────────────────────────────────────────────────
                ft.Row([
                    ft.IconButton(
                        icon=ft.Icons.EDIT_OUTLINED,
                        icon_color=TEXT_MUTED,
                        icon_size=18,
                        tooltip="Edit",
                        on_click=lambda e: self._edit(),
                        style=ft.ButtonStyle(
                            overlay_color=ft.Colors.with_opacity(0.08, COFFEE_BROWN)),
                    ),
                    ft.IconButton(
                        icon=ft.Icons.DELETE_OUTLINE,
                        icon_color=DANGER,
                        icon_size=18,
                        tooltip="Delete",
                        on_click=lambda e: self._delete(),
                        style=ft.ButtonStyle(
                            overlay_color=ft.Colors.with_opacity(0.08, DANGER)),
                    ),
                ], spacing=0),
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
            bgcolor=PAPER,
            border_radius=CARD_RADIUS,
            padding=ft.Padding(left=16, right=16, top=10, bottom=10),
            shadow=ft.BoxShadow(
                spread_radius=0,
                blur_radius=8,
                color=ft.Colors.with_opacity(0.15, SHADOW),
                offset=ft.Offset(0, 3),
            ),
            animate=ft.Animation(300, ft.AnimationCurve.EASE_OUT),
        )
        return card

    def _toggle(self):
        self._manager.toggle_done(self._task.id)
        self._on_refresh()

    def _edit(self):
        dlg = TaskDialog(self._page, self._manager, self._on_refresh, task=self._task)
        self._page.overlay.append(dlg)
        dlg.open = True
        self._page.update()

    def _delete(self):
        def confirm_delete(_):
            dlg.open = False
            self._page.update()
            self._manager.delete(self._task.id)
            self._on_refresh()

        def cancel(_):
            dlg.open = False
            self._page.update()

        dlg = ft.AlertDialog(
            bgcolor=PAPER,
            shape=ft.RoundedRectangleBorder(radius=16),
            title=ft.Text("Delete this task?", size=16, color=DARK_BROWN,
                          weight=ft.FontWeight.W_700),
            content=ft.Text(f'"{self._task.title}" will be gone forever 🗑️',
                            size=13, color=TEXT_MUTED),
            actions=[
                ft.TextButton("Keep it", on_click=cancel,
                              style=ft.ButtonStyle(color=TEXT_MUTED)),
                ft.ElevatedButton(
                    "Delete",
                    on_click=confirm_delete,
                    style=ft.ButtonStyle(
                        bgcolor=DANGER, color=WHITE,
                        shape=ft.RoundedRectangleBorder(radius=10),
                    ),
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self._page.overlay.append(dlg)
        dlg.open = True
        self._page.update()


# ── Sidebar ───────────────────────────────────────────────────────────────────
class Sidebar(ft.Container):
    def __init__(self, manager: TaskManager,
                 on_filter_change, on_add, on_export_csv, on_export_pdf,
                 active_filter: str = "All"):
        self._manager       = manager
        self._on_filter     = on_filter_change
        self._active        = active_filter
        self._on_add        = on_add
        self._on_export_csv = on_export_csv
        self._on_export_pdf = on_export_pdf
        self._ref_items     = {}  # label -> Text ref for active state
        super().__init__(
            width=SIDEBAR_W,
            bgcolor=DARK_BROWN,
            padding=ft.Padding(left=16, right=16, top=10, bottom=10),
            content=self._build(),
        )

    def _nav_item(self, icon, label: str, count: int = 0) -> ft.Control:
        is_active = self._active == label
        txt = ft.Text(
            label, size=13,
            color=WHITE if is_active else ft.Colors.with_opacity(0.7, WHITE),
            weight=ft.FontWeight.W_600 if is_active else ft.FontWeight.W_400,
        )
        cnt_badge = ft.Container(
            content=ft.Text(label.upper(), size=10,
                color=ft.Colors.with_opacity(0.5, WHITE),
                weight=ft.FontWeight.W_700),
            bgcolor=PAPER if is_active else ft.Colors.with_opacity(0.25, WHITE),
            border_radius=10,
            padding=ft.Padding(left=16, right=16, top=10, bottom=10)
,
            visible=count > 0,
        ) if count >= 0 else ft.Container()

        return ft.GestureDetector(
            content=ft.Container(
                content=ft.Row([
                    ft.Icon(icon, size=18,
                            color=WHITE if is_active
                            else ft.Colors.with_opacity(0.65, WHITE)),
                    txt,
                    ft.Container(expand=True),
                    cnt_badge,
                ], spacing=10),
                bgcolor=ft.Colors.with_opacity(0.18, WHITE) if is_active else "transparent",
                border_radius=10,
                padding=ft.Padding(left=16, right=16, top=10, bottom=10)
,
            ),
            on_tap=lambda e, lbl=label: self._on_filter(lbl),
        )

    def _section_label(self, text: str) -> ft.Control:
        return ft.Container(
            content=ft.Text(text.upper(), size=10,
                            color=ft.Colors.with_opacity(0.5, WHITE),
                            weight=ft.FontWeight.W_700),
            padding=ft.Padding(left=10, top=16, bottom=4),
    )



    def _build(self) -> ft.Column:
        s = self._manager.stats()
        cats = self._manager.stats()["by_cat"]

        cat_items = [
            self._nav_item(ft.Icons.LABEL_OUTLINE, c, cats.get(c, 0))
            for c in CATEGORIES if cats.get(c, 0) > 0
        ]

        return ft.Column([
            # ── brand ───────────────────────────────────────────────────────
            ft.Container(
                content=ft.Column([
                    ft.Text("☕", size=32),
                    ft.Text("CuteTodo", size=20, color=WHITE,
                            weight=ft.FontWeight.W_800),
                    ft.Text("stay cozy, stay focused",
                            size=11, color=ft.Colors.with_opacity(0.6, WHITE)),
                ], spacing=2, horizontal_alignment=ft.CrossAxisAlignment.START),
                padding=ft.Padding(bottom=20),
            ),
            

            # ── brand ───────────────────────────────────────────────────────
            ft.Container(
                content=ft.Column([
                    ft.Text("☕", size=32),
                    ft.Text("CuteTodo", size=20, color=WHITE,
                        weight=ft.FontWeight.W_800),
                    ft.Text("stay cozy, stay focused",
                            size=11, color=ft.Colors.with_opacity(0.6, WHITE)),
                ], spacing=2, horizontal_alignment=ft.CrossAxisAlignment.START),
                padding=ft.Padding(bottom=20),   # ✅ fixed
                ),

            # ── add button ──────────────────────────────────────────────────
            ft.ElevatedButton(
                "＋  New Goal",
                on_click=lambda e: self._on_add(),
                style=ft.ButtonStyle(
                    bgcolor=COFFEE_BROWN,
                    color=WHITE,
                    shape=ft.RoundedRectangleBorder(radius=12),
                    elevation=3,
                ),
                width=SIDEBAR_W - 32,
                height=40,
            ),

            ft.Divider(height=16, color=ft.Colors.with_opacity(0.15, WHITE)),

            # ── views ────────────────────────────────────────────────────────
            self._section_label("Views"),
            self._nav_item(ft.Icons.GRID_VIEW_OUTLINED,  "All",     s["total"]),
            self._nav_item(ft.Icons.PENDING_OUTLINED,    "Pending", s["pending"]),
            self._nav_item(ft.Icons.CHECK_CIRCLE_OUTLINE,"Done",    s["done"]),
            self._nav_item(ft.Icons.WARNING_AMBER_OUTLINED,"Overdue", s["overdue"]),

            *([ self._section_label("Categories"), *cat_items ] if cat_items else []),

            ft.Container(expand=True),

            # ── exports ──────────────────────────────────────────────────────
            ft.Divider(height=8, color=ft.Colors.with_opacity(0.15, WHITE)),
            ft.Row([
                ft.TextButton(
                    "CSV",
                    on_click=lambda e: self._on_export_csv(),
                    style=ft.ButtonStyle(color=ft.Colors.with_opacity(0.65, WHITE)),
                ),
                ft.TextButton(
                    "PDF",
                    on_click=lambda e: self._on_export_pdf(),
                    style=ft.ButtonStyle(color=ft.Colors.with_opacity(0.65, WHITE)),
                ),
            ], alignment=ft.MainAxisAlignment.CENTER),
        ], spacing=2, expand=True)


# ── Stats Banner ──────────────────────────────────────────────────────────────
class StatsBanner(ft.Container):
    def __init__(self, manager: TaskManager):
        self._manager = manager
        super().__init__(
            content=self._build(),
            bgcolor=SURFACE,
            border_radius=14,
            padding=ft.Padding(left=16, right=16, top=10, bottom=10)
        )

    def _stat_box(self, value, label: str, color: str) -> ft.Column:
        return ft.Column([
            ft.Text(str(value), size=26, color=color, weight=ft.FontWeight.W_800),
            ft.Text(label, size=11, color=TEXT_MUTED, weight=ft.FontWeight.W_500),
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2)

    def _build(self) -> ft.Row:
        s = self._manager.stats()
        bar_pct = s["pct"] / 100

        return ft.Column([
            ft.Row([
                self._stat_box(s["total"],   "Total",   DARK_BROWN),
                ft.VerticalDivider(width=1, color=SHADOW),
                self._stat_box(s["done"],    "Done",    ACCENT_GREEN),
                ft.VerticalDivider(width=1, color=SHADOW),
                self._stat_box(s["pending"], "Pending", COFFEE_BROWN),
                ft.VerticalDivider(width=1, color=SHADOW),
                self._stat_box(s["overdue"], "Overdue", DANGER),
                ft.Container(expand=True),
                ft.Column([
                    ft.Text(f"{s['pct']}%", size=22, color=DARK_BROWN,
                            weight=ft.FontWeight.W_800),
                    ft.Text("complete", size=11, color=TEXT_MUTED),
                ], horizontal_alignment=ft.CrossAxisAlignment.END, spacing=2),
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER, spacing=20),
            ft.Container(height=6),
            ft.Stack([
                ft.Container(height=6, bgcolor=SHADOW, border_radius=6),
                ft.Container(
                    height=6, bgcolor=ACCENT_GREEN,
                    border_radius=6,
                    width=None,
                    animate_size=ft.Animation(300, ft.AnimationCurve.EASE_OUT),
                    expand=bar_pct > 0,
                ),
            ]) if s["total"] > 0 else ft.Container(),
        ], spacing=0)


# ── Main App ──────────────────────────────────────────────────────────────────
def main(page: ft.Page):
    page.title             = APP_NAME
    page.window.width      = WINDOW_W
    page.window.height     = WINDOW_H
    page.window.min_width  = MIN_W
    page.window.min_height = MIN_H
    page.bgcolor           = BACKGROUND
    page.padding           = 0
    page.fonts = {
        "Nunito": "assets/fonts/static/Nunito-Regular.ttf",
        "NunitoBold": "assets/fonts/static/Nunito-Bold.ttf",
        "Playfair": "assets/fonts/static/PlayfairDisplay-Bold.ttf",
    }
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(
        color_scheme_seed=COFFEE_BROWN,
        font_family="Nunito",
    )

    manager       = TaskManager()
    active_filter = "All"
    search_query  = ""

    # ── references ─────────────────────────────────────────────────────────
    cards_col = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
    banner_ref: list = [None]
    sidebar_ref: list = [None]
    empty_state = ft.Container(
        content=ft.Column([
            ft.Text("☕", size=64),
            ft.Text("No tasks here yet!", size=16, color=TEXT_MUTED,
                    weight=ft.FontWeight.W_600),
            ft.Text("Click '＋ New Goal' to get started", size=13, color=TEXT_MUTED),
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8),
        alignment=ft.Alignment(0, 0),
        expand=True,
    )

    snack_bar = ft.SnackBar(content=ft.Text(""), bgcolor=DARK_BROWN)
    page.overlay.append(snack_bar)

    def show_snack(msg: str):
        snack_bar.content = ft.Text(msg, color=WHITE)
        snack_bar.open    = True
        page.update()

    # ── filter & render ────────────────────────────────────────────────────
    def get_tasks() -> list:
        nonlocal active_filter, search_query
        if search_query:
            tasks = manager.search(search_query)
        elif active_filter == "All":
            tasks = manager.all
        elif active_filter == "Pending":
            tasks = manager.pending()
        elif active_filter == "Done":
            tasks = manager.done()
        elif active_filter == "Overdue":
            tasks = manager.overdue()
        else:
            tasks = manager.by_category(active_filter)
        return tasks

    def refresh():
        tasks = get_tasks()
        cards_col.controls.clear()
        if not tasks:
            cards_col.controls.append(empty_state)
        else:
            for t in tasks:
                cards_col.controls.append(
                    TaskCard(t, manager, page, refresh)
                )
        # Rebuild sidebar
        new_sb = Sidebar(
            manager, on_filter, open_add_dialog,
            do_export_csv, do_export_pdf, active_filter,
        )
        sidebar_ref[0].content = new_sb.content
        sidebar_ref[0].update()
        # Rebuild banner
        if banner_ref[0]:
            banner_ref[0].content = StatsBanner(manager).content
            banner_ref[0].update()
        page.update()

    def on_filter(label: str):
        nonlocal active_filter
        active_filter = label
        refresh()

    # ── dialogs ─────────────────────────────────────────────────────────────
    def open_add_dialog():
        dlg = TaskDialog(page, manager, refresh)
        page.overlay.append(dlg)
        dlg.open = True
        page.update()

    # ── exports ─────────────────────────────────────────────────────────────
    def do_export_csv():
        path = export_csv(manager.all)
        show_snack(f"CSV saved → {path}")

    def do_export_pdf():
        path = export_pdf(manager.all)
        if path:
            show_snack(f"PDF saved → {path}")
        else:
            show_snack("Install reportlab for PDF export")

    # ── search bar ──────────────────────────────────────────────────────────
    search_field = ft.TextField(
        hint_text="🔍 Search goals…",
        border_color=SHADOW,
        focused_border_color=COFFEE_BROWN,
        border_radius=20,
        bgcolor=PAPER,
        color=TEXT_DARK,
        cursor_color=COFFEE_BROWN,
        content_padding=ft.Padding(left=16, right=16, top=10, bottom=10),
        text_size=13,
        expand=True,
        on_change=lambda e: _search_changed(e.control.value),
    )

    def _search_changed(q: str):
        nonlocal search_query
        search_query = q.strip()
        refresh()

    # ── header bar ──────────────────────────────────────────────────────────
    header = ft.Container(
        content=ft.Row([
            ft.Column([
                ft.Text(
                    f"Good {_greeting()}! ☕",
                    size=22, color=DARK_BROWN, weight=ft.FontWeight.W_800,
                ),
                ft.Text(
                    datetime.now().strftime("%A, %B %d"),
                    size=12, color=TEXT_MUTED,
                ),
            ], spacing=2),
            ft.Container(expand=True),
            ft.Container(content=search_field, width=280),
            ft.IconButton(
                icon=ft.Icons.ADD_CIRCLE,
                icon_color=COFFEE_BROWN,
                icon_size=28,
                tooltip="New Goal",
                on_click=lambda e: open_add_dialog(),
            ),
        ], vertical_alignment=ft.CrossAxisAlignment.CENTER, spacing=12),
        padding=ft.Padding(left=24, right=24, top=16, bottom=16),
        bgcolor=BACKGROUND,
    )

    # ── stats banner wrapper ─────────────────────────────────────────────────
    stats_banner = StatsBanner(manager)   # define it first
    banner_wrapper = ft.Container(
    content=stats_banner.content,
    bgcolor=SURFACE,
    border_radius=14,
    padding=ft.Padding(left=20, right=20, top=14, bottom=14),
    margin=ft.Margin(left=24, right=24, top=0, bottom=0),
    animate=ft.Animation(300, ft.AnimationCurve.EASE_OUT),   # fixed
    )
    banner_ref[0] = banner_wrapper


    # ── main content ─────────────────────────────────────────────────────────
    content_area = ft.Column([
        header,
        banner_wrapper,
        ft.Container(
            content=cards_col,
            expand=True,
            padding=ft.Padding(left=24, right=24, top=12, bottom=12)
,
        ),
    ], spacing=0, expand=True)

    # ── sidebar wrapper ──────────────────────────────────────────────────────
    sb = Sidebar(
        manager, on_filter, open_add_dialog,
        do_export_csv, do_export_pdf, active_filter,
    )
    sidebar_wrapper = ft.Container(
        content=sb.content,
        width=SIDEBAR_W,
        bgcolor=DARK_BROWN,
        padding=ft.Padding(left=16, right=16, top=24, bottom=24),
    )
    sidebar_ref[0] = sidebar_wrapper

    # ── root layout ─────────────────────────────────────────────────────────
    page.add(
        ft.Row([
            sidebar_wrapper,
            ft.VerticalDivider(width=1, color=SHADOW),
            content_area,
        ], expand=True, spacing=0)
    )

    # Initial render
    refresh()


def _greeting() -> str:
    h = datetime.now().hour
    if h < 12:  return "morning"
    if h < 17:  return "afternoon"
    return "evening"


if __name__ == "__main__":
    ft.run(main)
