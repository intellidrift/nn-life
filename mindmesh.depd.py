#!/usr/bin/env python3
# Now, the Black formatter extension has been used.

from sfml.graphics import *
from sfml.system import *
from sfml.window import *
from enum import *
from random import *

import os
import sys
import subprocess
import math

# fmt: off
GRAVITY     = 0.8
ELASTICITY  = 0.7
APP_TITLE   = "Skibidi app"
FONT_PATH   = "./font.ttf"
FRAME_LIMIT = 144
RAND        = Random()
# fmt: on


class ShapeType(Enum):
    AABB = 0
    CIRCLE = 1


class Circle(CircleShape):

    def __init__(self):
        super().__init__()

        self.shape_type = ShapeType.CIRCLE
        self.body = None

    def draw(self, target: RenderTarget, states: RenderStates) -> None:
        self.position = V2(400, 400)
        self.radius = 35
        target.draw(self, states)


class AABB(RectangleShape):

    def __init__(self):
        super().__init__()

    def draw(self, target: RenderTarget, states: RenderStates) -> None:
        target.draw(self, states)


# ==========================================================
class V2(Vector2):

    def __init__(self, x=0, y=0) -> None:
        super().__init__(x, y)

    def dot(self, other: V2) -> V2:
        return (self.x * other.x) + (self.y * other.y)

    def distance(self) -> float:
        return math.sqrt(self.x**2 + self.y**2)

    def normalized(self) -> V2:
        return self / self.distance()


class ScreenInfo(Text):

    def __init__(self, font, string=None, character_size=24) -> None:
        super().__init__(font, string, character_size)
        self.message_pool = []
        self.position = V2(25, 25)
        self.fill_color = Color.MAGENTA

    def update(self, dt, window) -> None:
        try:
            freq = round(1 / dt)
        except ZeroDivisionError as zero:
            zero.add_note("delta time has zero value")

        fps = f"Current fps: {freq} \n"
        mouse_pos = f"Mouse position: {Mouse.get_position(window)} \n"
        self.string = fps + mouse_pos

        for message in self.message_pool:
            self.string += message

    def println(self, message: str) -> None:
        self.message_pool.append(message + "\n")


# ///////////////////////////


class Body:
    """
    - Нужны методы для квадратов полуразмеры для удобства
    - Нужно заставить крутиться круги и все остальное.
    - Создать игрока квадратика с пушкой. Двигаться и крутить ей
    - Покрыть все исключениями, где это возможно.
    - Класс Utils ShapeGenerator
    - Хочется придавать фигурам физические компоненты

    """

    def __init__(self, shape_type: ShapeType, pos: V2, vel: V2, m=100) -> None:

        # fmt: off
        self.position     = pos 
        self.velocity     = vel
        self.acceleration = V2(0, 0)
        self.mass         = m
        self.elasticity   = ELASTICITY
        self.inv_mass     = 1 / m if m > 0 else 0
        self.rad_rotation = 24
        self.angular_vel  = 1
        self.shape_type   = shape_type

        if shape_type == ShapeType.CIRCLE:
            self.radius            = RAND.randint(20, 35)
            self.shape             = CircleShape(self.radius)
            self.shape.position    = self.position
            self.shape.fill_color  = Color.CYAN
            self.shape.origin      = V2(self.radius, self.radius)

            self.line            = RectangleShape(V2(self.radius, 4))
            self.line.origin     = V2(0, 1)
            self.line.fill_color = Color.BLACK
        elif shape_type == ShapeType.AABB:
            x_size = RAND.randint(50, 100)
            y_size = RAND.randint(50, 100)

            self.shape = RectangleShape(V2(x_size, y_size))
            self.shape.position   = self.position
            self.shape.fill_color = Color.BLACK
            self.shape.origin     = V2(x_size / 2, y_size / 2)
        else:
            raise RuntimeError("Unreachable state.")

        # fmt: on

    def update(self, dt) -> None:
        self.position += self.velocity * dt
        self.velocity += self.acceleration

        rads: Angle = radians(self.rad_rotation)

        # NOTE: Apply position
        self.shape.position = self.position

        if self.shape_type == ShapeType.CIRCLE:
            self.shape.rotate(rads * dt)

            self.line.position = self.position
            self.line.rotate(rads * dt)

    def add_velocity(self, velocity: V2) -> None:
        self.velocity += velocity

    def draw(self, target: RenderTarget):
        target.draw(self.shape)
        if self.shape_type == ShapeType.CIRCLE:
            target.draw(self.line)


class PhysicsSimulation:

    # fmt: off
    title     = APP_TITLE
    mode      = VideoMode(3000, 1800)
    window    = RenderWindow(mode, APP_TITLE)
    clock     = Clock()
    dt        = 0
    dt_accum  = 0
    paused    = False
    # fmt: on

    font = Font.from_file(FONT_PATH)
    screen_info = ScreenInfo(font)

    def __init__(self) -> None:
        self.window.set_framerate_limit(FRAME_LIMIT)
        self.window.settings.antialiasing_level = 8
        self.window.set_vertical_synchronization_enabled(True)

        self.camera_rect = Rect(V2(0, 0), V2(3000, 1800))
        self.camera = View(self.camera_rect)
        self.create_objects()

    def create_objects(self) -> None:
        self.bodies = [
            Body(ShapeType.CIRCLE, V2(500, 500), V2(300, 0)),
            Body(ShapeType.CIRCLE, V2(1000, 500), V2(-300, 0)),
            Body(ShapeType.CIRCLE, V2(750, 100), V2(100, 200)),
            Body(ShapeType.CIRCLE, V2(500, 250), V2(200, 400)),
            Body(ShapeType.AABB, V2(2000, 1500), V2(300, 0)),
            Body(ShapeType.AABB, V2(1500, 700), V2(-300, 0)),
        ]

    def execute(self) -> None:
        while self.window.is_open:
            self.tick_world()

            self.event_processing()
            if not self.paused:
                self.update_processing()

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

    def update_processing(self) -> None:
        self.resolve_cc_collision()
        self.check_boundaries()
        self.screen_info.update(self.dt, self.window)

        for body in self.bodies:
            body.update(self.dt)

    def render_processing(self) -> None:
        self.window.clear(Color(80, 80, 80))
        self.window.draw(self.screen_info)

        for body in self.bodies:
            body.draw(self.window)

        self.window.display()

    # TODO: Outside of the class needed!
    def gen_body(self, shape_type: ShapeType) -> None:
        raise NotImplemented()

    # TODO: Outside of the class needed!
    def gen_color(self) -> None:
        # fmt: off
        red     = self.rand.randint(0, 255)
        green   = self.rand.randint(0, 255)
        blue    = self.rand.randint(0, 255)
        # fmt: on
        return Color(red, green, blue)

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

    # NOTE: Need some CollisionSystem
    def resolve_cc_collision(self) -> None:
        for body_a in self.bodies:
            for body_b in self.bodies[1::]:
                delta = body_b.position - body_a.position
                distance = math.sqrt(delta.x**2 + delta.y**2)
                total_radius = body_a.radius + body_b.radius

                if distance >= total_radius or distance == 0:  # ???
                    return

                normal = delta / distance
                overlap = total_radius - distance
                total_inv_mass = body_b.inv_mass + body_a.inv_mass

                correction = normal * (overlap / total_inv_mass)

                body_a.position = body_a.position - correction * body_a.inv_mass
                body_b.position = body_b.position + correction * body_b.inv_mass

                rel_vel = body_b.velocity - body_a.velocity
                vel_along_norm = normal.x * rel_vel.x + normal.y * normal.y

                if vel_along_norm > 0:
                    return

                e = min(body_a.elasticity, body_b.elasticity)

                imp_scalar = -(1.0 + e) * vel_along_norm
                imp_scalar /= total_inv_mass

                body_a.add_velocity(-normal * (imp_scalar * body_a.inv_mass))
                body_b.add_velocity(normal * (imp_scalar * body_a.inv_mass))


def main():
    PhysicsSimulation().execute()
    # rand = Random().randint(100, 400)
    # print(rand)


if __name__ == "__main__":
    main()
