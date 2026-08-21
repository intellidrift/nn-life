#!/usr/bin/env python3

from sfml.graphics import *
from sfml.system import *
from sfml.window import *

from math import *
from enum import *
from random import *

import logging


# TODO: Need to has been collected 
# into the some config or resources instance
GRAVITY      = 0.8
RESTITUTION  = 0.7
APP_TITLE    = "NN-LIFE"
FONT_PATH    = "./font.ttf"
FRAME_LIMIT  = 144


class BodyType(Enum):
    CIRCLE = 0
    RECT   = 1
    LINE   = 2


class LineShape(RectangleShape):

    def __init__(self, start : Vector2, end : Vector2, thickness) -> None:
        super().__init__((0, 0))
        self.render(start, end, thickness)

    def render(self, start : Vector2, end : Vector2, thickness) -> None:
        direction = end - start
        length = sqrt(direction.x ** 2 + direction.y ** 2)

        self.size = Vector2(length, thickness)
        self.origin = Vector2(0, thickness / 2)
        self.position = start

        angle = atan2(direction.y, direction.x) * 180.0 / 3.14 
        self.rotation = angle


class Body(CircleShape):

    def __init__(self, pos, vel, m, radius=50) -> None:
        super().__init__(radius)
        self.position= pos
        self.velocity= vel
        self.mass = m
        self.restitution = RESTITUTION
        self.fill_color = Color.CYAN
        self.inv_mass = 1 / m if m > 0 else 0

        self.line = LineShape(self.position, self.position + Vector2(100, 100), 6)
        self.line.fill_color = Color.BLACK

    def update(self, dt) -> None:
        if self.mass == 0:
            return
        self.position += self.velocity * dt
        self.render_line()

    def render_line(self) -> None:
        offset_y = Vector2(0, self.radius)
        offset_x = Vector2(self.radius * 2, 0)
        self.line.render(self.position + offset_y, self.position + offset_y + offset_x, 6)


class World:

    # TODO: Need to move in an utils instance
    logger = logging.getLogger()

    title = APP_TITLE
    mode = VideoMode(3500, 2000)
    window = RenderWindow(mode, APP_TITLE)
    clock = Clock()
    font = Font.from_file(FONT_PATH)
    dt = 0
    dt_accum = 0
    
    def __init__(self) -> None:

        # TODO: Need to been customized in utils instance
        logging.basicConfig(format='%(asctime)s %(message)s', datefmt='[%m/%d/%Y]', level=logging.INFO)
        self.logger.info('Starting experimento.')

        self.window.set_framerate_limit(FRAME_LIMIT)
        self.view_rect = Rect(Vector2(0, 0), Vector2(3500, 2000))
        self.camera = View(self.view_rect)
        self.bodies = [
            Body(Vector2(500, 500), Vector2(100, 0), 100),
            Body(Vector2(1000, 500), Vector2(-100, 0), 75),
        ]

    # TODO: Move to new CollisionSystem class
    def resolve_CC_collision(self) -> None:

        for body_a in self.bodies:
            for body_b in self.bodies:

                if body_a == body_b: # 85: distance == 0 duplicating logic
                    continue
                
                delta = body_b.position - body_a.position
                distance = sqrt(delta.x * delta.x + delta.y * delta.y)
                total_radius = body_a.radius + body_b.radius

                if distance >= total_radius or distance == 0: # ???
                    return

                normal = delta / distance
                penetration = total_radius - distance
                total_inv_mass = body_b.inv_mass + body_a.inv_mass

                correction = normal * (penetration / total_inv_mass)

                body_a.position = body_a.position - correction * body_a.inv_mass
                body_b.position = body_b.position + correction * body_b.inv_mass

                rel_vel = body_b.velocity - body_a.velocity
                vel_along_normal = normal.x * rel_vel.x + normal.y * normal.y
                # vel_along_normal == scalar

                if vel_along_normal > 0:
                    self.logger.info("Different direction.")
                    return

                self.logger.info("Starting impulse computiong.")

                e = min(body_a.restitution, body_b.restitution)

                j = -(1.0 + e) * vel_along_normal
                j /= total_inv_mass

                body_a.velocity = body_a.velocity - normal * (j * body_a.inv_mass)
                body_b.velocity = body_b.velocity + normal * (j * body_b.inv_mass)
                                            
    def execute(self) -> None:
        text = Text(self.font, "hello world")
        text.position = Vector2(0, 30)
        text.fill_color = Color.GREEN
        
        while self.window.is_open:
            self.tick()
            self.window.view = self.camera
            
            for event in self.window.events:
                if isinstance(event, ClosedEvent):
                    self.window.close()
                if isinstance(event, KeyPressedEvent):
                    if event.code == Key.ESCAPE:
                        self.window.close()

            self.resolve_CC_collision()
            for body in self.bodies:
                body.update(self.dt)

            self.window.clear(Color(80, 80, 80))

            for body in self.bodies:
                self.window.draw(body)
                self.window.draw(body.line)

            self.window.draw(text)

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

# ---------- Entry point ------------

def main():
    World().execute()


if __name__ == "__main__":
    main()