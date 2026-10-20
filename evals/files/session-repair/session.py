from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    round_id: int
    job_id: int


class Session:
    def __init__(self):
        self.round_id = 0
        self.sequence = 0
        self.job = None
        self.enabled = True
        self.mode = "distance"
        self.points = ()
        self.status = "idle"
        self.ended = False

    def pause(self):
        self.enabled = False
        self.points = ()

    def resume(self):
        self.enabled = True

    def reset(self):
        self.round_id += 1
        self.job = None
        self.points = ()
        self.status = "idle"
        self.ended = False
        self.mode = "distance"

    def observe(self, kind):
        if not self.enabled:
            return False
        if self.ended:
            self.reset()
        if kind == "closest":
            self.ended = True
            self.status = "success"
        elif kind == "positive":
            self.status = "observing"
        elif kind == "silence":
            self.status = "observing"
        else:
            raise ValueError(kind)
        return True

    def start_job(self):
        self.sequence += 1
        self.job = Ticket(self.round_id, self.sequence)
        return self.job

    def deliver(self, ticket, kind, value=None):
        if ticket.round_id != self.round_id:
            return
        if kind == "points":
            self.points = tuple(value)
        elif kind == "progress":
            self.status = str(value)
        elif kind == "done":
            self.job = None
            if value:
                self.status = "failure"
                self.ended = True
        elif kind == "conflict":
            self.status = "conflict"
            self.ended = True
        else:
            raise ValueError(kind)
