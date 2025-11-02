import math

# ---------------- CONSTANTES ----------------------------
PIXELS = 64
ROWS = 15
COLS = 30
GAME = 0
SOUND = True
SLIME_IDLE_SPEED = 0.3
SLIME_WALK_SPEED = 0.1
SLIME_DIRECTION = 1
WIDTH = PIXELS * COLS
HEIGHT = PIXELS * ROWS
TITLE = "Platformer Game"
GRAVITY = 0.5
Y_SPEED_START = 0
X_SPEED_START = 0
Y_SPEED = -15
X_SPEED = 5
GOAL_ANIMATION_SPEED = 0.1
GOAL_POSITION = 2 * PIXELS, 2 * PIXELS
SLIME_POSITION = PIXELS, 13 * PIXELS

SAW_WALK_SPEED = 5
SAW_WALK_ANIMATION_SPEED = 0.1
SAW_ANIMATION_SPEED = 0.1

# ----------- CRIAÇÃO DO MENU ---------------------------
menu_options = [
    {"text": "START", "rect": Rect((WIDTH/2 - 2 * PIXELS , HEIGHT / 2 - 1 * PIXELS), (200, 60)), "color": "white"},
    {"text": "OPTIONS", "rect": Rect((WIDTH/2 - 2 * PIXELS, HEIGHT / 2), (200, 60)), "color": "white"},
    {"text": "QUIT", "rect": Rect((WIDTH/2 - 2 * PIXELS, HEIGHT / 2 + 1 * PIXELS), (200, 60)), "color": "white"}
]
music_options = [
    {"text": "MUSIC", "rect": Rect((WIDTH/2 - 2 * PIXELS , HEIGHT / 2 - 1 * PIXELS), (200, 60)), "color": "green"},
    {"text": "SOUND", "rect": Rect((WIDTH/2 - 2 * PIXELS, HEIGHT / 2), (200, 60)), "color": "green"},
    {"text": "BACK", "rect": Rect((WIDTH/2 - 2 * PIXELS, HEIGHT / 2 + 1 * PIXELS), (200, 60)), "color": "white"}
]

music.play("freesoftwaresong_8bit")
mouse_button = False
# ----------- CRIAÇÃO DO HEROI ---------------------------
slime = Actor("slime_right_0")
slime.pos = SLIME_POSITION
slime.vy = Y_SPEED_START
slime.vx = X_SPEED_START

goal = Actor("goal_animation_0")
goal.left, goal.bottom = GOAL_POSITION
goal.frame = 0

# ----------- CRIAÇÃO DOS INIMIGOS -------------------------
enemies_list = []

def create_enemy(enemy_name, enemy_tile_left, enemy_tile_bottom, enemy_vx):
    enemy = Actor(f"{enemy_name}_0")
    enemy.bottom = enemy_tile_bottom * PIXELS
    enemy.left = enemy_tile_left * PIXELS
    enemy.frame = 0
    enemy.vx = enemy_vx
    enemy.startleft = enemy.left
    enemies_list.append(enemy)

create_enemy("saw_sleep", 1, 6, SAW_WALK_SPEED)
create_enemy("saw_sleep", 15, 6, SAW_WALK_SPEED)

# ----------  FUNÇÃO DE CONSTRUÇÃO DA FASE ----------------


def build(filename, tile_size):
    with open(filename, "r") as f:
        contents = f.read().splitlines()
    contents = [c.split(",") for c in contents]
    for row in range(len(contents)):

        for col in range(len(contents[0])):
            val = contents[row][col]
            if val.isdigit() or (val[0] == "-" and val[1:].isdigit()):
                contents[row][col] = int(val)

    items = []

    for row in range(len(contents)):
        for col in range(len(contents[0])):
            tile_num = contents[row][col]
            if tile_num != -1:
                item = Actor(f"tiles/tile_{tile_num:04d}")
                item.topleft = (tile_size * col, tile_size * row)
                items.append(item)
    return items


platforms = build("mapa_plataformas.csv", PIXELS)
obstacles = build("mapa_obstaculos.csv", PIXELS)
jewels = build("mapa_joias.csv", PIXELS)

# ----------------- FUNÇÕES DE COLISÃO -----------------------
def collision_platform_x():

    platform_left = False
    platform_right = False

    for tile in platforms:
        for enemy in enemies_list:
            if enemy.colliderect(tile):
                if enemy.vx < 0:
                    platform_left = True
                    enemy.vx = -enemy.vx
                    enemy.x = enemy.x - enemy.vx
                elif enemy.vx > 0:
                    platform_right = True
                    enemy.vx = -enemy.vx
                    enemy.x = enemy.x - enemy.vx

        if slime.colliderect(tile):
            if slime.vx < 0:
                slime.left = tile.right
                platform_left = True
            elif slime.vx > 0:
                slime.right = tile.left
                platform_right = True
    return platform_left, platform_right


def collision_platform_y():

    platform_under = False
    platform_over = False

    for tile in platforms:
        if slime.colliderect(tile):
            if slime.vy > 0:
                slime.bottom = tile.top
                slime.vy = 0
                platform_under = True

            elif slime.vy < 0:
                slime.top = tile.bottom
                slime.vy = 0
                platform_over = True
    return platform_under, platform_over


# ----------------- FUNÇÃO DE PROXIMIDADE -----------------------
def distance_calculate(actor1, actor2):
    dx = actor1.x - actor2.x
    dy = actor1.y - actor2.y
    distance = math.sqrt(dx ** 2 + dy ** 2)
    return distance

# ---------- CRIANDO LISTAS DE IMAGENS PARA ANIMAÇÃO ----------

def animation_images_list(actor, animation, list_size):
    images_list = []
    for i in range(list_size):
        images_list.append(f"{actor}_{animation}_{i}")
    return images_list

sleep_slime_right = animation_images_list("slime", "right2", 2)
sleep_slime_left = animation_images_list("slime", "left2", 2)
walk_slime_right = animation_images_list("slime", "right", 2)
walk_slime_left = animation_images_list("slime", "left", 2)
goal_images = animation_images_list("goal", "animation", 2)
saw_move = animation_images_list("saw", "move", 2)
saw_sleep = animation_images_list("saw", "sleep", 2)


# --------------- ANIMAÇÃO DA SLIME --------------------------------
hero_idle_frame = 1
def animate_hero_idle():
    global hero_idle_frame
    if slime.vx == 0 and slime.vy == 0:
        if SLIME_DIRECTION == 1:
            hero_idle_frame = (hero_idle_frame + 1) % len(sleep_slime_right)
            slime.image = sleep_slime_right[hero_idle_frame]
        if SLIME_DIRECTION == -1:
            hero_idle_frame = (hero_idle_frame + 1) % len(sleep_slime_left)
            slime.image = sleep_slime_left[hero_idle_frame]
clock.schedule_interval(animate_hero_idle, SLIME_IDLE_SPEED)

hero_walk_frame = 0
def animate_hero_walk():
    global hero_walk_frame
    if slime.vy == 0 and slime.vx > 0:
        hero_walk_frame = (hero_walk_frame + 1) % len(walk_slime_right)
        slime.image = walk_slime_right[hero_walk_frame]
    elif slime.vy == 0 and slime.vx < 0:
        hero_walk_frame = (hero_walk_frame + 1) % len(walk_slime_left)
        slime.image = walk_slime_left[hero_walk_frame]
clock.schedule_interval(animate_hero_walk, SLIME_WALK_SPEED)

def animate_hero_jump():
    if SLIME_DIRECTION == 1:
        if slime.vy > 0:
            slime.image = walk_slime_right[1]
        elif slime.vy < 0:
            slime.image = walk_slime_right[0]
    if SLIME_DIRECTION == -1:
        if slime.vy > 0:
            slime.image = walk_slime_left[1]
        elif slime.vy < 0:
            slime.image = walk_slime_left[0]
clock.schedule_interval(animate_hero_jump, SLIME_WALK_SPEED)

# ---------- ANIMAÇÃO DO OBJETIVO --------------------------------

def animate_goal():
    goal.frame = (goal.frame + 1) % len(goal_images)
    goal.image = goal_images[goal.frame]


clock.schedule_interval(animate_goal, GOAL_ANIMATION_SPEED)

# ---------- ANIMAÇÃO DO SERROTE --------------------------------
def animate_saw():
    for enemy in enemies_list:
        enemy_filename = str(enemy.image)
        if enemy_filename.startswith("saw"):
            closeness = distance_calculate(slime, enemy)
            if closeness < 15 * PIXELS:
                enemy.frame = (enemy.frame + 1) % len(saw_move)
                enemy.image = saw_move[enemy.frame]
            else:
                enemy.frame = (enemy.frame + 1) % len(saw_sleep)
                enemy.image = saw_sleep[enemy.frame]


clock.schedule_interval(animate_saw, SAW_ANIMATION_SPEED)

# ---------- MOVIMENTO DO SERROTE --------------------------------
def saw_walk():

    for enemy in enemies_list:
        enemy_filename = str(enemy.image)
        if enemy_filename.startswith("saw"):
            closeness = distance_calculate(slime, enemy)
            if closeness < 5 * PIXELS:
                enemy.x = enemy.x - 2 * enemy.vx
                if SOUND:
                    sounds.saw.play()
            elif closeness < 15 * PIXELS:
                enemy.x = enemy.x - enemy.vx
            if enemy.left < 0 or enemy.right > WIDTH:
                enemy.vx = -enemy.vx

# ---------- DESENHANDO ELEMENTOS NA TELA --------------------------------
def draw():

    if GAME == 1:
        screen.clear()
        screen.fill((230, 130, 180))
        for platform in platforms:
            platform.draw()
        for obstacle in obstacles:
            obstacle.draw()
        for jewel in jewels:
            jewel.draw()
        slime.draw()
        goal.draw()
        for enemy in enemies_list:
            enemy.draw()

    elif GAME == 2:
        screen.clear()
        screen.fill((0,0,0))
        screen.draw.text("VICTORY", (WIDTH /2 - 2 * PIXELS, HEIGHT/2), fontsize=48, color="green")

    elif GAME == 3:
        screen.clear()
        screen.fill((0,0,0))
        for i, option in enumerate(music_options):
            screen.draw.filled_rect(option["rect"], option["color"])
            screen.draw.text(option["text"], center=option["rect"].center, color="black", fontsize=40)
    else:
        screen.clear()
        screen.fill((0,0,0))
        for i, option in enumerate(menu_options):
            screen.draw.filled_rect(option["rect"], option["color"])
            screen.draw.text(option["text"], center=option["rect"].center, color="black", fontsize=40)

# ---------- ATUALIZANDO ELEMENTOS NA TELA --------------------------------

def update():
    global GAME
    if GAME == 1:
        global SLIME_DIRECTION
        saw_walk()

        slime.vy = slime.vy + GRAVITY
        slime.y = slime.y + slime.vy
        platform_under, platform_over = collision_platform_y()

        if keyboard.space:
            if platform_under:
                slime.vy = Y_SPEED
                if SOUND:
                    sounds.slime.play()
        slime.vx = 0

        if keyboard.left:
            slime.vx = -X_SPEED
            SLIME_DIRECTION = -1
        if keyboard.right:
            slime.vx = X_SPEED
            SLIME_DIRECTION = 1
        slime.x = slime.x + slime.vx
        platform_left, platform_right = collision_platform_x()

        for obstacle in obstacles:
            if slime.colliderect(obstacle):
                slime.pos = SLIME_POSITION
                GAME = 0
                break

        for jewel in jewels:
            if slime.colliderect(jewel):
                jewels.remove(jewel)
                if SOUND:
                    sounds.jewel.play()
                break

        for enemy in enemies_list:
            # Se a colisão ocorrer
            if slime.colliderect(enemy):
                slime.pos = SLIME_POSITION
                GAME = 0
                break

        if slime.left < 0:
            slime.left = 0
        if slime.right > WIDTH:
            slime.right = WIDTH

        if slime.colliderect(goal):
            if len(jewels) == 0:
                GAME = 2
                slime.pos = SLIME_POSITION

# ---------- FUNÇÕES DO MOUSE --------------------------------

def on_mouse_move(pos):
    if GAME == 0:
        for i, option in enumerate(menu_options):
            if option["rect"].collidepoint(pos):
                option["color"] = "yellow"
            else:
                option["color"] = "white"
    if GAME == 3:
        for i, option in enumerate(music_options):
            if option["text"] == "BACK":
                if option["rect"].collidepoint(pos):
                    option["color"] = "yellow"
                else:
                    option["color"] = "white"

def on_mouse_down(pos):
    global GAME
    global mouse_button
    global SOUND

    if GAME == 0:
        if not mouse_button:
            mouse_button = True
            for i, option in enumerate(menu_options):
                if option["rect"].collidepoint(pos):
                    if option["text"] == "START":
                        GAME = 1
                    elif option["text"] == "OPTIONS":
                        GAME = 3
                    elif option["text"] == "QUIT":
                        exit()
    if GAME == 3:
        if not mouse_button:
            mouse_button = True
            for i, option in enumerate(music_options):
                if option["rect"].collidepoint(pos):
                    if option["text"] == "MUSIC":
                        if option["color"] == "green":
                            option["color"] = "red"
                            music.pause()
                        elif option["color"] == "red":
                            option["color"] = "green"
                            music.unpause()
                    elif option["text"] == "SOUND":
                        if option["color"] == "green":
                            option["color"] = "red"
                            SOUND = False
                        elif option["color"] == "red":
                            option["color"] = "green"
                            SOUND = True
                    elif option["text"] == "BACK":
                        GAME = 0

def on_mouse_up(pos):
    global mouse_button
    mouse_button = False




