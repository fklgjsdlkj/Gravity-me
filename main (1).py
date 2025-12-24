import math
import pygame
import os 

pygame.init()

WIDTH, HEIGHT = 800, 600
PLANET_MASS = 1000  
SHIP_MASS = 5
GRAVITY = 0.5  
FPS = 60
PLANET_SIZE = 50
OBJ_SIZE = 5
VEL_S = 100 

ASTEROID_MASS = 100 
ASTEROID_SIZE = 10
SHIELD_RADIUS = 75  
ASTEROID_COLOR = (150, 150, 150)
SHIELD_COLOR = (150, 200, 255) 

win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Gravitational N-Body Simulation with Shielding")

WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
TRAIL_COLOR = (200, 200, 200)

try:
    BG = pygame.transform.scale(pygame.image.load("spacee.jpeg").convert(), (WIDTH, HEIGHT))
    PLANET_IMG = pygame.transform.scale(pygame.image.load("planet.png").convert_alpha(), (PLANET_SIZE * 2, PLANET_SIZE * 2))
except pygame.error:
    print("Warning: Image files not found. Using solid colors.")
    BG = pygame.Surface((WIDTH, HEIGHT))
    BG.fill((0, 0, 0))
    PLANET_IMG = None

try:
    FONT = pygame.font.SysFont("consolas", 16)
except:
    FONT = pygame.font.Font(None, 24)

def draw_text(text, font, color, x, y):
    """Renders and draws text to the screen."""
    text_surface = font.render(text, True, color)
    win.blit(text_surface, (x, y))


class Planet: 
    def __init__(self, x, y, mass):
        self.x = x
        self.y = y
        self.mass = mass
    
    def draw(self):
        if PLANET_IMG:
            win.blit(PLANET_IMG, (self.x - PLANET_SIZE, self.y - PLANET_SIZE))
        else:
            pygame.draw.circle(win, BLUE, (int(self.x), int(self.y)), PLANET_SIZE) 

class Asteroid:
    def __init__(self, x, y, mass, shield_radius):
        self.x = x 
        self.y = y
        self.mass = mass
        self.shield_radius = shield_radius
    
    def draw(self):
        shield_surface = pygame.Surface((self.shield_radius * 2, self.shield_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(shield_surface, SHIELD_COLOR + (50,), (self.shield_radius, self.shield_radius), self.shield_radius)
        win.blit(shield_surface, (self.x - self.shield_radius, self.y - self.shield_radius))
        
        pygame.draw.circle(win, ASTEROID_COLOR, (int(self.x), int(self.y)), ASTEROID_SIZE)

class Spacecraft:
    def __init__(self, x, y, vel_x, vel_y, mass):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.mass = mass
        self.trail = [] 

    def move(self, central_planet, asteroids):
        
        total_accel_x = 0
        total_accel_y = 0

        for body in [central_planet] + asteroids: 
            
            distance_x = body.x - self.x
            distance_y = body.y - self.y
            distance = math.sqrt(distance_x**2 + distance_y**2)
            
            is_shielded = isinstance(body, Asteroid) and distance > body.shield_radius

            if distance > 1 and not is_shielded:
                force = (GRAVITY * self.mass * body.mass) / distance**2
                
                acceleration = force / self.mass 
                
                angle = math.atan2(distance_y, distance_x)
                
                total_accel_x += acceleration * math.cos(angle)
                total_accel_y += acceleration * math.sin(angle)
            
            if isinstance(body, Asteroid) and distance < ASTEROID_SIZE + OBJ_SIZE:
                return True 

        self.vel_x += total_accel_x
        self.vel_y += total_accel_y

        self.x += self.vel_x
        self.y += self.vel_y
        
        self.trail.append((self.x, self.y))
        if len(self.trail) > 100:
            self.trail.pop(0)
            
        return False 

    def draw(self):
        if len(self.trail) > 1:
            for i, pos in enumerate(self.trail):
                point_size = max(1, OBJ_SIZE * (i / len(self.trail)) * 0.5) 
                pygame.draw.circle(win, TRAIL_COLOR, (int(pos[0]), int(pos[1])), int(point_size))
        pygame.draw.circle(win, RED, (int(self.x), int(self.y)), OBJ_SIZE) 

def create_ship(Location, mouse):
    t_x, t_y = Location
    m_x, m_y = mouse
    vel_x = (m_x - t_x) / VEL_S
    vel_y = (m_y - t_y) / VEL_S
    obj = Spacecraft(t_x, t_y, vel_x, vel_y, SHIP_MASS)
    return obj

def main():
    running = True
    clock = pygame.time.Clock()
    
    central_planet = Planet(WIDTH // 2, HEIGHT // 2, PLANET_MASS) 
    objects = []
    asteroids = [] 
    temp_obj_pos = None

    while running:
        clock.tick(FPS) 

        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: 
                    if temp_obj_pos:
                        obj = create_ship(temp_obj_pos, mouse_pos)
                        objects.append(obj)
                        temp_obj_pos = None
                    else:
                        temp_obj_pos = mouse_pos
                
                if event.button == 3: 
                    dist_to_planet = math.sqrt((mouse_pos[0] - central_planet.x)**2 + (mouse_pos[1] - central_planet.y)**2)
                    if dist_to_planet > PLANET_SIZE + ASTEROID_SIZE:
                        new_asteroid = Asteroid(mouse_pos[0], mouse_pos[1], ASTEROID_MASS, SHIELD_RADIUS)
                        asteroids.append(new_asteroid)


        win.blit(BG, (0, 0)) 
        central_planet.draw() 
        for asteroid in asteroids:
            asteroid.draw()


        if temp_obj_pos:
            pygame.draw.circle(win, YELLOW, temp_obj_pos, OBJ_SIZE +2, 2)
            pygame.draw.line(win, WHITE, temp_obj_pos, mouse_pos, 2)

            dx = mouse_pos[0] - temp_obj_pos[0]
            dy = mouse_pos[1] - temp_obj_pos[1]
            launch_angle_rad = math.atan2(-dy, dx)
            launch_angle_deg = math.degrees(launch_angle_rad)

            projected_vel_x = dx / VEL_S
            projected_vel_y = dy / VEL_S
            vel_mag = math.sqrt(projected_vel_x**2 + projected_vel_y**2)

            draw_text(f"Launch speed: {vel_mag: .2f}", FONT, WHITE, 10, 50)
            draw_text(f"launch Angle: {launch_angle_deg:.1f}°", FONT, YELLOW, 10, 70)



        for obj in objects[:]:
            collided_with_asteroid = obj.move(central_planet, asteroids) 
            

            obj.draw()
            

            off_screen = obj.x < 0 or obj.x > WIDTH or obj.y < 0 or obj.y > HEIGHT
            

            dist_to_planet = math.sqrt((obj.x - central_planet.x)**2 + (obj.y - central_planet.y)**2)
            collided_with_planet = dist_to_planet < PLANET_SIZE
            
            if off_screen or collided_with_planet or collided_with_asteroid:
                objects.remove(obj)


        draw_text(f"FPS: {clock.get_fps():.0f}", FONT, WHITE, 10, 10)
        draw_text(f"Ships: {len(objects)}", FONT, WHITE, 10, 30)
        draw_text(f"Asteroids: {len(asteroids)}", FONT, WHITE, 10, 90)
        draw_text("        Left-Click twice to launch ship.", FONT, YELLOW, WIDTH - 450, 10)
            
        pygame.display.update() 
        
    pygame.quit()

if __name__ == "__main__":
    main()  













