#!/usr/bin/env python3

from sfml.graphics import *
from sfml.system import *
from sfml.window import *
from enum import *

import os
import sys
import subprocess
import math
import random
import logging

GRAVITY = 0.8
RESTITUTION = 0.7
APP_TITLE = "Skibidi app"
FONT_PATH = "./font.ttf"
FRAME_LIMIT = 144


# TODO: Need to fix rotation. At the point, I can rewrite line like a primitive.
class LineShape(RectangleShape):

    def __init__(self, start: Vector2, end: Vector2, thickness) -> None:
        super().__init__((0, 0))
        self.update(start, end, thickness)

    def update(self, start: Vector2, end: Vector2, thickness) -> None:
        direction = end - start
        length = math.sqrt(direction.x**2 + direction.y**2)

        self.size = Vector2(length, thickness)
        self.origin = Vector2(0, thickness / 2)
        self.position = start

        angle = math.atan2(direction.y, direction.x) * 180.0 / 3.14
        self.rotation = angle


class ScreenInfo(Text):

    message_pool = []

    def __init__(self, font, string=None, character_size=30):
        super().__init__(font, string, character_size)
        self.position = Vector2(25, 25)
        self.fill_color = Color.MAGENTA

    def update(self, dt, window) -> None:
        fps = f"FPS: {round(1 / dt)} \n"
        mouse_pos = f"Mouse pos {Mouse.get_position(window)} \n"
        sep = f"------\n"
        self.string = fps + mouse_pos + sep

        for _ in self.message_pool:
            self.string += self.message_pool.pop(0)

    def add_message(self, message: str) -> None:
        self.message_pool.append(message + "\n")


class Body(CircleShape):

    def __init__(self, pos, vel, mass=100, radius=40) -> None:
        super().__init__(radius)
        self.position = pos
        self.velocity = vel
        self.acceleration = Vector2(0, 0)
        self.mass = mass
        self.restitution = RESTITUTION
        self.inv_mass = 1 / mass if mass > 0 else 0

        self.fill_color = Color.CYAN

    def update(self, dt) -> None:
        if self.mass == 0:
            return
        self.position += self.velocity * dt
        self.velocity += self.acceleration * dt

    def add_velocity(self, velocity: Vector2) -> None:
        self.velocity += velocity


class World:

    # TODO: Need to move in an utils instance
    logger = logging.getLogger()

    title = APP_TITLE
    mode = VideoMode(3500, 2000)
    window = RenderWindow(mode, APP_TITLE, Style.CLOSE | Style.TITLEBAR)
    clock = Clock()
    dt = 0
    dt_accum = 0
    paused = False

    font = Font.from_file(FONT_PATH)
    screen_info = ScreenInfo(font)

    def __init__(self) -> None:
        self.window.set_framerate_limit(FRAME_LIMIT)
        # TODO: Need to been customized in utils instance
        logging.basicConfig(
            format="%(asctime)s %(message)s", datefmt="[%m/%d/%Y]", level=logging.INFO
        )
        self.logger.info("Starting experimento.")

        self.view_rect = Rect(Vector2(0, 0), Vector2(3500, 2000))
        self.camera = View(self.view_rect)
        self.create_objects()

    def generate_objects(self) -> None:
        """
        Randomize and put onto the screen custom figures
        """
        raise NotImplemented()

    def create_objects(self) -> None:
        self.bodies = [
            Body((500, 500), Vector2(100, 0), 100),
            Body((1000, 500), Vector2(-100, 0), 75),
            Body((750, 100), Vector2(0, 200), 300),
            Body((500, 250), Vector2(100, 100), 1000),
        ]

    def check_boundaries(self) -> None:
        pass

    def execute(self) -> None:

        while self.window.is_open:
            self.tick()
            self.window.view = self.camera

            # Events
            for event in self.window.events:
                if isinstance(event, ClosedEvent):
                    self.window.close()
                if isinstance(event, KeyPressedEvent):
                    if event.code == Keyboard.ESCAPE or event.code == Keyboard.PERIOD:
                        self.window.close()
                if isinstance(event, KeyPressedEvent):
                    if event.code == Keyboard.SPACE:
                        self.paused = not self.paused

            # NOTE: I think, here should simple switch with "separated views",
            # where we would can to choose them.

            # Updating
            self.resolve_CC_collision()
            for body in self.bodies:
                body.update(self.dt)
            self.screen_info.update(self.dt, self.window)
            self.screen_info.add_message("hello")
            self.screen_info.add_message("hello1")

            # Drawing
            self.window.clear(Color(80, 80, 80))

            for body in self.bodies:
                self.window.draw(body)
            self.window.draw(self.screen_info)
            self.window.display()

    def tick(self) -> None:
        self.dt = self.clock.restart().seconds
        if self.dt > 0.1:
            self.dt = 0

    def is_reach_time(self, sec) -> bool:
        self.dt_accum += self.dt
        if self.dt_accum > sec:
            self.dt_accum = 0
            return True
        return False

    def resolve_CC_collision(self) -> None:

        for body_a in self.bodies:
            for body_b in self.bodies:

                if body_a == body_b:  # 85: distance == 0 duplicating logic
                    continue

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
                vel_along_normal = normal.x * rel_vel.x + normal.y * normal.y
                # vel_along_normal == scalar

                if vel_along_normal > 0:
                    self.logger.info("Different direction.")
                    return

                self.logger.info("Starting contact impulse computing.")

                e = min(body_a.restitution, body_b.restitution)

                j = -(1.0 + e) * vel_along_normal
                j /= total_inv_mass

                body_a.velocity = body_a.velocity - normal * (j * body_a.inv_mass)
                body_b.velocity = body_b.velocity + normal * (j * body_b.inv_mass)


def main():
    World().execute()


if __name__ == "__main__":
    main()
