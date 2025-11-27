import pygame
from pygame.locals import *
import random

pygame.init()

# creacion de la ventana del juego
width = 500
height = 500
screen_size = (width, height)
screen = pygame.display.set_mode(screen_size)
pygame.display.set_caption('Mi carrera')

# colores
gray = (100, 100, 100)
green = (76, 208, 56)
red = (200, 0, 0)
white = (255, 255, 255)
yellow = (255, 232, 0)

# tamaño de calle y señales
road_width = 300
marker_width = 10
marker_height = 50

# coordenadas de los carriles
left_lane = 150
center_lane = 250
right_lane = 350
lanes = [left_lane, center_lane, right_lane]

# marcadores de la calle y los bordes
road = (100, 0, road_width, height)
left_edge_marker = (95, 0, marker_width, height)
right_edge_marker = (395, 0, marker_width, height)

# animacion de moviemiento de las lineas
lane_marker_move_y = 0

# coordenadas iniciales del jugador
player_x = 250
player_y = 400

# configuaracion del marco
clock = pygame.time.Clock()
fps = 120

# configuracion del juego
gameover = False
speed = 2
score = 0

class Vehicle(pygame.sprite.Sprite):
    
    def __init__(self, image, x, y):
        pygame.sprite.Sprite.__init__(self)
        
        # reduce el tamaño de la imagen del vehiculo para que no sea mas ancho q la calle
        image_scale = 45 / image.get_rect().width
        new_width = image.get_rect().width * image_scale
        new_height = image.get_rect().height * image_scale
        self.image = pygame.transform.scale(image, (new_width, new_height))
        
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]
        
class PlayerVehicle(Vehicle):
    
    def __init__(self, x, y):
        image = pygame.image.load('images/car.png')
        super().__init__(image, x, y)
        
# grupos de sprites
player_group = pygame.sprite.Group()
vehicle_group = pygame.sprite.Group()

# crea el vehiculo del jugador
player = PlayerVehicle(player_x, player_y)
player_group.add(player)

# carga de las imagenes de los vehiculos para cargar
image_filenames = ['pickup_truck.png', 'semi_trailer.png', 'taxi.png', 'van.png']
vehicle_images = []
for image_filename in image_filenames:
    image = pygame.image.load('images/' + image_filename)
    vehicle_images.append(image)
    
# carga de la imagen del choque
crash = pygame.image.load('images/crash.png')
crash_rect = crash.get_rect()

# bucle del juego
running = True
while running:
    
    clock.tick(fps)
    
    for event in pygame.event.get():
        if event.type == QUIT:
            running = False
            
        # mueve el coche del jugador usando las teclas de izquierda y derecha
        if event.type == KEYDOWN:
            
            if event.key == K_LEFT and player.rect.center[0] > left_lane:
                player.rect.x -= 100
            elif event.key == K_RIGHT and player.rect.center[0] < right_lane:
                player.rect.x += 100
                
            # comprueba si hay una colision lateral
            for vehicle in vehicle_group:
                if pygame.sprite.collide_rect(player, vehicle):
                    
                    gameover = True
                    
                    # determina donde colocar la imagen de la colision
                    if event.key == K_LEFT:
                        player.rect.left = vehicle.rect.right
                        crash_rect.center = [player.rect.left, (player.rect.center[1] + vehicle.rect.center[1]) / 2]
                    elif event.key == K_RIGHT:
                        player.rect.right = vehicle.rect.left
                        crash_rect.center = [player.rect.right, (player.rect.center[1] + vehicle.rect.center[1]) / 2]
            
            
    # dibujo del pasto
    screen.fill(green)
    
    # dibujo de la calle
    pygame.draw.rect(screen, gray, road)
    
    # dibujo de los bordes de la calle
    pygame.draw.rect(screen, yellow, left_edge_marker)
    pygame.draw.rect(screen, yellow, right_edge_marker)
    
    # dibujo de las lineas de la calle
    lane_marker_move_y += speed * 2
    if lane_marker_move_y >= marker_height * 2:
        lane_marker_move_y = 0
    for y in range(marker_height * -2, height, marker_height * 2):
        pygame.draw.rect(screen, white, (left_lane + 45, y + lane_marker_move_y, marker_width, marker_height))
        pygame.draw.rect(screen, white, (center_lane + 45, y + lane_marker_move_y, marker_width, marker_height))
        
    # dibujo del vehiculo del jugador
    player_group.draw(screen)
    
    # agrega nuevos vehiculos
    if len(vehicle_group) < 2:
        
        # asegura que no se agreguen vehiculos muy cerca uno del otro
        add_vehicle = True
        for vehicle in vehicle_group:
            if vehicle.rect.top < vehicle.rect.height * 1.5:
                add_vehicle = False
                
        if add_vehicle:
            
            # selecciona una linea aleatoria
            lane = random.choice(lanes)
            
            # selecciona un vehiculo aleatorio
            image = random.choice(vehicle_images)
            vehicle = Vehicle(image, lane, height / -2)
            vehicle_group.add(vehicle)
    
    # movimiento de los vehiculos
    for vehicle in vehicle_group:
        vehicle.rect.y += speed
        
        # retira los vehiculos que han salido de la pantalla
        if vehicle.rect.top >= height:
            vehicle.kill()
            
            # añade a la puntuacion
            score += 1
            
            # acelera el juego despues de pasar a 5 vehiculos
            if score > 0 and score % 5 == 0:
                speed += 1
    
    # dibuja los vehiculos
    vehicle_group.draw(screen)
    
    # muestra la puntuacion
    font = pygame.font.Font(pygame.font.get_default_font(), 16)
    text = font.render('Score: ' + str(score), True, white)
    text_rect = text.get_rect()
    text_rect.center = (50, 400)
    screen.blit(text, text_rect)
    
    # comprueba colision frontal
    if pygame.sprite.spritecollide(player, vehicle_group, True):
        gameover = True
        crash_rect.center = [player.rect.center[0], player.rect.top]
            
    # muestra el juego terminado
    if gameover:
        screen.blit(crash, crash_rect)
        
        pygame.draw.rect(screen, red, (0, 50, width, 100))
        
        font = pygame.font.Font(pygame.font.get_default_font(), 16)
        text = font.render('Juego terminado. juegas otra vez ? (Ingresa S o N)', True, white)
        text_rect = text.get_rect()
        text_rect.center = (width / 2, 100)
        screen.blit(text, text_rect)
            
    pygame.display.update()

    # espera la entrada del usuario para reiniciar o salir
    while gameover:
        
        clock.tick(fps)
        
        for event in pygame.event.get():
            
            if event.type == QUIT:
                gameover = False
                running = False
                
            # obtiene la entrada del usuario (s o n)
            if event.type == KEYDOWN:
                if event.key == K_s:
                    #reinicia el juego
                    gameover = False
                    speed = 2
                    score = 0
                    vehicle_group.empty()
                    player.rect.center = [player_x, player_y]
                elif event.key == K_n:
                    # sale del juego
                    gameover = False
                    running = False

pygame.quit()