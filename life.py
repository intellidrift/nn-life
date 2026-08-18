from sfml.graphics import *
from sfml.system import *
from sfml.window import *
from math import *


class Body(CircleShape):

    def __init__(self, pos, vel, m, radius=25) -> None:
        super().__init__(radius)
        self.position= pos
        self.velocity= vel
        self.mass = m
        self.restitution = 0.7
        self.fill_color = Color.CYAN
        self.inv_mass = 1 / m if m > 0 else 0

    def update(self, dt):
        self.position += self.velocity * dt
        

class World:  
    title = "Experimento app"
    mode = VideoMode(3500, 2000)
    window = RenderWindow(mode, title)
    clock = Clock()
    font = Font.from_file("font.ttf")
    dt = 0
    
    def __init__(self) -> None:
        self.window.set_framerate_limit(144)
        self.view_rect = Rect(Vector2(0, 0), Vector2(3500, 2000))
        self.camera = View(self.view_rect)
        self.bodies = [
            Body(Vector2(500, 500), Vector2(100, 0), 1000),
            Body(Vector2(1000, 500), Vector2(100, 0), 1000),
        ]

    def tick(self) -> None:
        self.dt = self.clock.restart().seconds
        if self.dt > 0.1:
            self.dt = 0

    def resolve_collision(self, body_a: Body, body_b: Body) -> None:
        delta = body_b.position - body_a.position
        distance = sqrt(delta.x * delta.x + delta.y * delta.y)
        print(distance)

        total_radius = body_a.radius + body_b.radius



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

            # self.resolve_collision(self.bodies[0], self.bodies[1])
            for body in self.bodies:
                body.update(self.dt)

            self.window.clear(Color(80, 80, 80))
            for body in self.bodies:
                self.window.draw(body)
            self.window.draw(text)
            self.window.display()


# ---------- Entry point ------------

def main():
    World().execute()


if __name__ == "__main__":
    main()