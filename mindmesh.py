#!/usr/bin/env python3

from sfml.graphics import *
from sfml.system import *
from sfml.window import *
from enum import *
from random import *
from abc import *
import math

# TODO: Logger class.
# TODO: Random shape generator class.
# TODO: Arguments handling.
# TODO: Check boundaries (elasticity)
# TODO: CollisionSystem class
# TODO: I need to override operator overloading for compatibility.
# TODO: I have an idea that we can appending computation magnitudes as once.

# class Colors:
#     RED = "\033[31m"
#     GREEN = "\033[32m"
#     YELLOW = "\033[33m"
#     BLUE = "\033[34m"
#     RESET = "\033[0m"


class Vec2(Vector2):
    ZERO: Vec2

    def __init__(self, x=0, y=0) -> None:
        super().__init__(x, y)

    def dot(self, other: Vec2) -> Vec2:
        return Vec2((self.x * other.x) + (self.y * other.y))

    def distance(self) -> float:
        return math.sqrt(self.x**2 + self.y**2)

    def normalized(self) -> Vec2:
        return self / self.distance()


Vector2Like: Vec2 | Vector2 | tuple[int | float, int | float]

Vec2.ZERO = Vec2(0, 0)


class Body:
    elasticity = 0.7
    gravity = 0.8

    def __init__(self, pos: Vec2, vel: Vec2) -> None:
        self.pos = pos
        self.vel = vel
        self.acc = Vec2.ZERO
        self.mass = 100
        self.rad_rot = 24
        self.ang_vel = 1
        self.inv_mass = 1 / self.mass if self.mass > 0 else 0

    def integrate_magnitude(self, dt) -> None:
        self.pos += self.vel * dt
        self.vel += self.acc * dt
        self.acc = Vec2.ZERO

    def apply_force(self, force: Vec2) -> None:
        if self.is_static():
            return
        self.vel += force * self.inv_mass

    def is_static(self) -> bool:
        if self.inv_mass == 0:
            return True


class CircleObject(Body):
    def __init__(self, pos: Vec2, vel: Vec2, radius: float) -> None:
        super().__init__(pos, vel)

        self.shape = CircleShape(radius)
        self.shape.radius = radius
        self.shape.origin = Vec2(radius, radius)
        self.shape.fill_color = Color.BLUE

        self.line = RectangleShape(Vec2(radius, 8))
        self.line.position = pos
        self.line.origin = Vec2(0, 1)
        self.line.fill_color = Color.BLACK

    def update(self, dt) -> None:
        self.integrate_magnitude(dt)
        self.shape.position = self.pos
        self.line.position = self.pos

    def draw(self, target: RenderTarget) -> None:
        target.draw(self.shape)
        target.draw(self.line)


class AABBObject(Body):
    def __init__(self, pos: Vec2, vel: Vec2) -> None:
        super().__init__(pos, vel)

        self.shape = RectangleShape(Vec2(50, 50))
        self.shape.position = pos
        self.shape.origin = Vec2(self.shape.size.x / 2, self.shape.size.y / 2)
        self.shape.fill_color = Color.YELLOW

    def update(self, dt) -> None:
        self.integrate_magnitude(dt)
        self.shape.position = self.pos

    def draw(self, target: RenderTarget) -> None:
        target.draw(self.shape)


class MindMesh:
    font = Font.from_file("font.ttf")
    title = "MindMesh 0.0.01v"
    width = 3000
    height = 1800

    def __init__(self) -> None:
        self.mode = VideoMode(self.width, self.height)
        self.window = RenderWindow(self.mode, self.title)
        self.clock = Clock()
        self.dt = 0
        self.paused = False

        self.bodies: list[Body] = [
            CircleObject(Vec2(100, 100), Vec2(500, 500), 35),
            CircleObject(Vec2(100, 100), Vec2(500, 0), 35),
            AABBObject(Vec2(1000, 100), Vec2(300, 0)),
            AABBObject(Vec2(700, 500), Vec2(300, 0)),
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
        for body in self.bodies:
            body.update(self.dt)

    def render_processing(self) -> None:
        self.window.clear(Color(80, 80, 80))
        for body in self.bodies:
            body.draw(self.window)
        self.window.display()

    def tick_world(self) -> None:
        self.dt = self.clock.restart().seconds
        if self.dt > 0.1:
            self.dt = 0

    def check_boundaries(self) -> None:
        pass


sim = MindMesh()
sim.execute()
