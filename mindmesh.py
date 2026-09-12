#!/usr/bin/env python3

from sfml.graphics import *
from sfml.system import *
from sfml.window import *
from enum import *
from random import *
import math

# NOTE: Now, the Black formatter extension has been used.
# TODO: Logger class.
# TODO: Random shape generator class.
# TODO: Arguments handling.
# TODO: Check boundaries (elasticity)
# TODO: CollisionSystem class
# TODO: I need to override operator overloading for compatibility.
# TODO: I have an idea that we can appending computation magnitudes as once.


class Colors:
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    RESET = "\033[0m"


# fmt: off
APP_TITLE   = "Skibidi app"
FONT_PATH   = "./font.ttf"
RAND        = Random()
# fmt: on


class V2(Vector2):
    def __init__(self, x=0, y=0) -> None:
        super().__init__(x, y)

    def dot(self, other: V2) -> V2:
        return V2((self.x * other.x) + (self.y * other.y))

    def distance(self) -> float:
        return math.sqrt(self.x**2 + self.y**2)

    def normalized(self) -> V2:
        return self / self.distance()


class Body:

    elasticity = 0.7
    gravity = 0.8

    def __init__(self, pos: V2, vel: V2, m=10, is_static=False) -> None:
        # fmt: off
        self.pos      = pos 
        self.vel      = vel
        self.acc      = V2(0, 0)
        self.mass     = m
        self.rad_rot  = 24
        self.ang_vel  = 1
        self.inv_mass = 1 / m if m > 0 else 0

        if is_static:
            self.inv_mass = 0
        # fmt: on

    def integrate_magnitude(self, dt) -> None:
        self.pos += self.vel * dt
        self.vel += self.acc * dt
        self.acc = V2(0, 0)

    def apply_force(self, force: V2) -> None:
        if self.is_static():
            return
        self.vel += force * self.inv_mass

    def is_static(self) -> bool:
        if self.inv_mass == 0:
            return True


class Entity(Body):
    def __init__(self, pos: V2, vel: V2) -> None:
        super().__init__(pos, vel)

    def draw(self) -> None:
        pass


class CircleObject(Entity):

    radius = 50 / 2  # not like this.

    def __init__(self, pos: V2, vel: V2, m=50) -> None:
        super().__init__(pos, vel)

        self.shape = CircleShape(self.radius)
        self.shape.radius = self.radius
        self.shape.origin = V2(self.radius, self.radius)
        self.shape.fill_color = Color.BLUE

        self.line = RectangleShape(V2(self.radius, 4))
        self.line.position = pos
        self.line.origin = V2(0, 1)
        self.line.fill_color = Color.BLACK

    def apply_state(self, dt) -> None:
        self.integrate_magnitude(dt)
        self.shape.position = self.pos
        self.line.position = self.pos

    def draw(self, target: RenderTarget) -> None:
        target.draw(self.shape)
        target.draw(self.line)


class AABBObject(Entity):
    def __init__(self, pos: V2, vel: V2, m=40, radius=None) -> None:
        super().__init__(pos, vel)

        self.shape = RectangleShape(V2(50, 50))
        self.shape.position = pos
        self.shape.origin = V2(pos.x / 2, pos.y / 2)
        self.shape.fill_color = Color.YELLOW

    def apply_state(self, dt) -> None:
        self.integrate_magnitude(dt)
        self.shape.position = self.pos

    def draw(self, target: RenderTarget) -> None:
        target.draw(self.shape)


class MindMesh:

    font = Font.from_file(FONT_PATH)

    def __init__(self) -> None:

        # fmt: off
        self.title     = APP_TITLE
        self.mode      = VideoMode(3000, 1800) # Screen width height
        self.window    = RenderWindow(self.mode, self.title)
        self.clock     = Clock()
        self.dt        = 0
        self.paused    = False
        # fmt: on

        self.entities: list[Entity] = [
            CircleObject(V2(100, 100), V2(500, 500)),
            CircleObject(V2(100, 100), V2(500, 0)),
            AABBObject(V2(1000, 0), V2(300, 0)),
            AABBObject(V2(700, 500), V2(300, 0)),
        ]

        self.window.set_framerate_limit(144)
        self.window.set_vertical_synchronization_enabled(True)
        self.window.settings.antialiasing_level = 8

    def execute(self) -> None:
        while self.window.is_open:
            self.tick_world()
            self.event_processing()
            if not self.paused:
                self.state_processing()
                self.window.set_title("RUNNING!")
            else:
                self.window.set_title("PAUSED!")
            self.render_processing()

    def event_processing(self) -> None:
        for event in self.window.events:
            if isinstance(event, ClosedEvent):
                self.window.close()
            if isinstance(event, KeyPressedEvent):
                if event.code == Keyboard.PERIOD:
                    self.window.close()
            if isinstance(event, KeyReleasedEvent):
                if event.code == Keyboard.SPACE:
                    self.paused = not self.paused

    def state_processing(self) -> None:
        for entity in self.entities:
            entity.apply_state(self.dt)

    def render_processing(self) -> None:
        self.window.clear(Color(80, 80, 80))
        for entity in self.entities:
            entity.draw(self.window)
        self.window.display()

    def tick_world(self) -> None:
        self.dt = self.clock.restart().seconds
        if self.dt > 0.1:
            self.dt = 0

    def is_reach_time(self, sec) -> bool:
        self.dt_accum += self.dt
        if self.dt_accum > sec:
            self.dt_accum = 0
            return True
        return False

    def check_boundaries(self) -> None:
        pass


sim = MindMesh()
sim.execute()
