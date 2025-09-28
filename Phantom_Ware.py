import pygame
import math
import sys
import serial

# Adjust port name to your system
ser = serial.Serial("COM3", 115200, timeout=1)

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Gyroscope Simulation - MPU6050 Controlled Cube")
clock = pygame.time.Clock()

cube_vertices = [
    [-1, -1, -1],
    [-1, -1,  1],
    [-1,  1, -1],
    [-1,  1,  1],
    [ 1, -1, -1],
    [ 1, -1,  1],
    [ 1,  1, -1],
    [ 1,  1,  1]
]

cube_faces = [
    (0,1,3,2),
    (4,5,7,6),
    (0,1,5,4),
    (2,3,7,6),
    (0,2,6,4),
    (1,3,7,5)
]

face_colors = [
    (255, 0, 0),
    (0, 255, 0),
    (0, 0, 255),
    (255, 255, 0),
    (255, 165, 0),
    (128, 0, 128)
]

def rotate_x(point, angle):
    x, y, z = point
    cos_theta = math.cos(angle)
    sin_theta = math.sin(angle)
    y, z = y * cos_theta - z * sin_theta, y * sin_theta + z * cos_theta
    return x, y, z

def rotate_y(point, angle):
    x, y, z = point
    cos_theta = math.cos(angle)
    sin_theta = math.sin(angle)
    x, z = x * cos_theta + z * sin_theta, -x * sin_theta + z * cos_theta
    return x, y, z

def rotate_z(point, angle):
    x, y, z = point
    cos_theta = math.cos(angle)
    sin_theta = math.sin(angle)
    x, y = x * cos_theta - y * sin_theta, x * sin_theta + y * cos_theta
    return x, y, z

def project(point):
    scale = 200 / (point[2] + 5)
    x = int(point[0] * scale + WIDTH // 2)
    y = int(point[1] * scale + HEIGHT // 2)
    return x, y

pitch, yaw, roll = 0, 0, 0

while True:
    screen.fill((10, 10, 30))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    try:
        line = ser.readline().decode().strip()
        if line:
            vals = line.split(",")
            if len(vals) == 3:
                pitch = float(vals[0]) * math.pi / 180
                yaw   = float(vals[1]) * math.pi / 180
                roll  = float(vals[2]) * math.pi / 180
    except:
        pass

    transformed_vertices = []
    for v in cube_vertices:
        x, y, z = v
        x, y, z = rotate_x((x, y, z), pitch)
        x, y, z = rotate_y((x, y, z), yaw)
        x, y, z = rotate_z((x, y, z), roll)
        transformed_vertices.append((x, y, z))

    face_depths = []
    for i, face in enumerate(cube_faces):
        z_avg = sum(transformed_vertices[v][2] for v in face) / 4
        face_depths.append((z_avg, i))
    face_depths.sort(reverse=True)

    for _, i in face_depths:
        face = cube_faces[i]
        points = [project(transformed_vertices[v]) for v in face]
        pygame.draw.polygon(screen, face_colors[i], points)
        pygame.draw.polygon(screen, (0, 0, 0), points, 2)

    font = pygame.font.SysFont("Arial", 24)
    info = font.render(f"Pitch: {pitch:.2f}  Yaw: {yaw:.2f}  Roll: {roll:.2f}", True, (255, 255, 255))
    screen.blit(info, (20, 20))

    pygame.display.flip()
    clock.tick(60)
