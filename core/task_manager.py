from __future__ import annotations
from typing import List, Optional, Callable
from models.task import Task
from core.storage import load_tasks, save_tasks


class TaskManager:
    def __init__(self):
        self._tasks  : List[Task]      = []
        self._on_change: Optional[Callable] = None
        self.load()

    # ── lifecycle ────────────────────────────────────────────────────────────
    def load(self):
        self._tasks = load_tasks()

    def save(self):
        save_tasks(self._tasks)
        if self._on_change:
            self._on_change()

    def on_change(self, fn: Callable):
        self._on_change = fn

    # ── CRUD ─────────────────────────────────────────────────────────────────
    def add(self, task: Task):
        self._tasks.insert(0, task)
        self.save()

    def update(self, task_id: str, **kwargs):
        t = self.get(task_id)
        if t:
            for k, v in kwargs.items():
                if hasattr(t, k):
                    setattr(t, k, v)
            self.save()

    def delete(self, task_id: str):
        self._tasks = [t for t in self._tasks if t.id != task_id]
        self.save()

    def toggle_done(self, task_id: str):
        t = self.get(task_id)
        if t:
            t.done = not t.done
            self.save()

    def get(self, task_id: str) -> Optional[Task]:
        return next((t for t in self._tasks if t.id == task_id), None)

    # ── queries ──────────────────────────────────────────────────────────────
    @property
    def all(self) -> List[Task]:
        return list(self._tasks)

    def by_category(self, cat: str) -> List[Task]:
        return [t for t in self._tasks if t.category == cat]

    def pending(self) -> List[Task]:
        return [t for t in self._tasks if not t.done]

    def done(self) -> List[Task]:
        return [t for t in self._tasks if t.done]

    def overdue(self) -> List[Task]:
        return [t for t in self._tasks if t.is_overdue]

    def search(self, q: str) -> List[Task]:
        q = q.lower()
        return [t for t in self._tasks
                if q in t.title.lower() or q in t.note.lower()]

    # ── stats ────────────────────────────────────────────────────────────────
    def stats(self) -> dict:
        total    = len(self._tasks)
        done_cnt = sum(1 for t in self._tasks if t.done)
        return {
            "total"   : total,
            "done"    : done_cnt,
            "pending" : total - done_cnt,
            "overdue" : len(self.overdue()),
            "pct"     : round(done_cnt / total * 100) if total else 0,
            "by_cat"  : {c: sum(1 for t in self._tasks if t.category == c)
                         for c in set(t.category for t in self._tasks)},
            "by_pri"  : {p: sum(1 for t in self._tasks if t.priority == p)
                         for p in ["High", "Medium", "Low"]},
        }
