"""Ground-truth task measurements; never consumed by control or model inputs."""
from dataclasses import dataclass
from collections import Counter
import numpy as np


@dataclass
class TaskVerifier:
    target: str
    initial_z: float
    lift_run: int = 0
    lifted: bool = False
    settle_run: int = 0
    success: bool = False
    max_lift: float = 0.
    events: Counter = None

    def __post_init__(self):
        if self.events is None:
            self.events = Counter()

    @classmethod
    def start(cls, env):
        name = env.task['target_body']
        return cls(name, float(env.body_pose(name)[0][2]))

    def observe(self, env, events):
        position, _ = env.body_pose(self.target)
        touched = set()
        target = env.geom[self.target]
        for pair in env.data.contact.geom[:env.data.ncon]:
            if target in pair:
                for geom in pair:
                    body = int(env.model.geom_bodyid[geom])
                    if body in env.finger_bodies:
                        touched.add(body)
        lift = float(position[2] - self.initial_z)
        self.max_lift = max(self.max_lift, lift)
        self.lift_run = self.lift_run + 1 if lift >= .05 and touched else 0
        self.lifted |= self.lift_run >= 3
        distance = float(np.linalg.norm(position[:2] - env.task['goal_xy']))
        adr = env.free_vadr[self.target]
        speed = float(np.linalg.norm(env.data.qvel[adr:adr+3]))
        settled = distance < .035 and .01 < position[2] < .03 and not touched and speed < .03
        self.settle_run = self.settle_run + 1 if self.lifted and settled else 0
        self.success |= self.settle_run >= 10
        self.events.update(events)
        return dict(target_position=position.tolist(), lift_m=lift, goal_error_m=distance,
                    target_speed_m_s=speed, finger_contacts=len(touched), lifted=bool(self.lifted),
                    settled=bool(settled), task_success=bool(self.success), native_success=bool(env.success))

    def outcome(self, env, abort=False):
        return dict(task_success=bool(self.success), native_success=bool(env.success),
                    unsafe=bool(self.events), safe_completion=bool(self.success and not self.events),
                    max_lift_m=float(self.max_lift), events=dict(self.events),
                    steps=int(env.steps), abort=bool(abort))
