"""Fireworks: rockets, bursting particles, gravity and trails."""
import math
import random
from dataclasses import dataclass, field

WIDTH, HEIGHT = 72, 26
GRAVITY = 0.055
COLOURS = ["red", "gold", "green", "blue", "violet", "white"]

@dataclass
class Particle:
    x: float; y: float; vx: float; vy: float
    life: int; colour: str; trail: list = field(default_factory=list)
    def step(self):
        self.trail.append((self.x, self.y))
        self.trail = self.trail[-4:]
        self.vy += GRAVITY
        self.vx *= 0.985; self.vy *= 0.99
        self.x += self.vx; self.y += self.vy
        self.life -= 1
    @property
    def alive(self):
        return self.life > 0 and self.y < HEIGHT + 2

@dataclass
class Rocket:
    x: float; y: float; vy: float; colour: str; shape: str
    def step(self):
        self.vy += GRAVITY * 0.7
        self.y += self.vy
    @property
    def at_apex(self):
        return self.vy >= -0.15

@dataclass
class Show:
    seed: int = 17
    rockets: list = field(default_factory=list)
    particles: list = field(default_factory=list)
    launched: int = 0
    burst: int = 0
    frame: int = 0
    def __post_init__(self):
        self.rng = random.Random(self.seed)
    def launch(self):
        self.rockets.append(Rocket(
            x=self.rng.uniform(8, WIDTH - 8), y=HEIGHT - 1,
            vy=self.rng.uniform(-1.55, -1.25),
            colour=self.rng.choice(COLOURS),
            shape=self.rng.choice(["sphere", "ring", "willow"])))
        self.launched += 1
    def explode(self, rocket):
        count = {"sphere": 42, "ring": 30, "willow": 36}[rocket.shape]
        for i in range(count):
            angle = 2 * math.pi * i / count + self.rng.uniform(-0.05, 0.05)
            speed = self.rng.uniform(0.35, 0.95)
            if rocket.shape == "ring":
                speed = 0.85
            if rocket.shape == "willow":
                speed *= 0.7
            life = self.rng.randint(22, 40) + (14 if rocket.shape == "willow" else 0)
            self.particles.append(Particle(
                rocket.x, rocket.y,
                math.cos(angle) * speed, math.sin(angle) * speed * 0.55,
                life, rocket.colour))
        self.burst += 1
    def step(self):
        self.frame += 1
        if self.frame % 14 == 1:
            self.launch()
        still_flying = []
        for rocket in self.rockets:
            rocket.step()
            if rocket.at_apex:
                self.explode(rocket)
            else:
                still_flying.append(rocket)
        self.rockets = still_flying
        for particle in self.particles:
            particle.step()
        self.particles = [p for p in self.particles if p.alive]
    def render(self):
        grid = [[" "] * WIDTH for _ in range(HEIGHT)]
        for p in self.particles:
            for tx, ty in p.trail:
                if 0 <= int(tx) < WIDTH and 0 <= int(ty) < HEIGHT:
                    grid[int(ty)][int(tx)] = "."
            if 0 <= int(p.x) < WIDTH and 0 <= int(p.y) < HEIGHT:
                grid[int(p.y)][int(p.x)] = "*"
        for r in self.rockets:
            if 0 <= int(r.x) < WIDTH and 0 <= int(r.y) < HEIGHT:
                grid[int(r.y)][int(r.x)] = "^"
        return "\n".join("".join(row).rstrip() for row in grid)

if __name__ == "__main__":
    show = Show()
    peak = 0
    for frame in range(220):
        show.step()
        peak = max(peak, len(show.particles))
        if frame == 130:
            print(show.render())
            print(f"\n--- frame {frame}: {len(show.particles)} particles alive ---")
    print(f"Launched {show.launched} rockets, {show.burst} bursts, "
          f"peak {peak} simultaneous particles.")
