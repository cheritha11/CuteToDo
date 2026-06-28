from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Task:
    title     : str
    category  : str  = "Personal"
    priority  : str  = "Medium"
    done      : bool = False
    note      : str  = ""
    due_date  : str  = ""          # ISO date string "YYYY-MM-DD" or ""
    created_at: str  = field(default_factory=lambda: datetime.now().isoformat())
    id        : str  = field(default_factory=lambda: str(uuid.uuid4()))

    # ── serialisation ────────────────────────────────────────────────────────
    def to_dict(self) -> dict:
        return {
            "id"        : self.id,
            "title"     : self.title,
            "category"  : self.category,
            "priority"  : self.priority,
            "done"      : self.done,
            "note"      : self.note,
            "due_date"  : self.due_date,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Task":
        return cls(
            id         = d.get("id", str(uuid.uuid4())),
            title      = d.get("title", ""),
            category   = d.get("category", "Personal"),
            priority   = d.get("priority", "Medium"),
            done       = d.get("done", False),
            note       = d.get("note", ""),
            due_date   = d.get("due_date", ""),
            created_at = d.get("created_at", datetime.now().isoformat()),
        )

    @property
    def is_overdue(self) -> bool:
        if not self.due_date:
            return False
        try:
            due = datetime.fromisoformat(self.due_date)
            return not self.done and due.date() < datetime.today().date()
        except ValueError:
            return False
