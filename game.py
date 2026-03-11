import pygame
import random
import sys
from collections import deque

# Initialize pygame
pygame.init()

# Constants
CELL_SIZE = 60
GRID_SIZE = 10
WIDTH = CELL_SIZE * GRID_SIZE
HEIGHT = CELL_SIZE * GRID_SIZE + 120
FPS = 10

# Colors
WHITE = (255, 255, 255)
BG_COLOR = (240, 248, 255)
GRID_COLOR = (173, 216, 230)
COLORS = {
    'student': (65, 105, 225),
    'teacher': (220, 20, 60),
    'goal': (34, 139, 34),
    'obstacle': (255, 140, 0),
    'text': (25, 25, 112),
    'header': (70, 130, 180),
    'success': (46, 139, 87),
    'failure': (178, 34, 34)
}

# Emojis
STUDENT = "👦"
TEACHER = "👨‍🏫"
CHAIR = "💺"
GOAL = "🎓"
BOOK = "📚"
COFFEE = "☕"

# Fonts
font = pygame.font.SysFont("arial", 22)
emoji_font = pygame.font.SysFont("Segoe UI Emoji", 36)
title_font = pygame.font.SysFont("arial", 28, bold=True)
large_font = pygame.font.SysFont("arial", 42, bold=True)

# Screen setup
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Academic Escape - Extended Path Edition")

# Game variables
level = 1
score = 0
student_pos = [0, 0]
teacher_pos = [GRID_SIZE - 1, 0]
goal_pos = [GRID_SIZE - 1, GRID_SIZE - 1]
obstacles = []
power_ups = []
teacher_speed = 10
teacher_move_counter = 0
jump_used = False
books_collected = 0
coffee_effect = 0
game_state = "playing"
last_obstacles = []
last_powerups = []

def draw_text(text, x, y, color=COLORS['text'], font_obj=font, center=False):
    label = font_obj.render(text, True, color)
    if center:
        x -= label.get_width() // 2
    screen.blit(label, (x, y))

def draw_emoji(emoji, x, y):
    label = emoji_font.render(emoji, True, (0, 0, 0))
    screen.blit(label, (x, y))

def draw_colored_rect(x, y, color, size=CELL_SIZE-10):
    pygame.draw.rect(screen, color, (x+5, y+5, size, size), 0, 8)
    pygame.draw.rect(screen, (color[0]//2, color[1]//2, color[2]//2),
                     (x+5, y+5, size, size), 2, 8)

def draw_grid():
    for x in range(0, WIDTH, CELL_SIZE):
        for y in range(100, HEIGHT, CELL_SIZE):
            pygame.draw.rect(screen, GRID_COLOR, (x, y, CELL_SIZE, CELL_SIZE), 1)

def path_exists(start, goal, obs):
    q = deque([tuple(start)])
    visited = set([tuple(start)])
    dirs = [(1,0),(-1,0),(0,1),(0,-1)]
    while q:
        x,y=q.popleft()
        if [x,y]==goal:
            return True
        for dx,dy in dirs:
            nx,ny=x+dx,y+dy
            if 0<=nx<GRID_SIZE and 0<=ny<GRID_SIZE and [nx,ny] not in obs and (nx,ny) not in visited:
                visited.add((nx,ny))
                q.append((nx,ny))
    return False

def generate_valid_obstacles(level):
    """Increase obstacle count progressively to make path longer but still solvable"""
    for _ in range(200):
        obs=[]
        base=8+level*3
        for _ in range(min(base, 45)):
            x=random.randint(0,GRID_SIZE-1)
            y=random.randint(0,GRID_SIZE-1)
            if [x,y] not in [student_pos,teacher_pos,goal_pos]:
                obs.append([x,y])
        if path_exists(student_pos, goal_pos, obs) and path_exists(teacher_pos, student_pos, obs):
            return obs
    return []

def generate_power_ups():
    powerups=[]
    for _ in range(random.randint(2,4)):
        x,y=random.randint(0,GRID_SIZE-1),random.randint(0,GRID_SIZE-1)
        if [x,y] not in obstacles+[student_pos,teacher_pos,goal_pos]:
            powerups.append(('book',[x,y]))
    if level>=2:
        x,y=random.randint(0,GRID_SIZE-1),random.randint(0,GRID_SIZE-1)
        if [x,y] not in obstacles+[student_pos,teacher_pos,goal_pos]:
            powerups.append(('coffee',[x,y]))
    return powerups

def find_path(start, goal, obs):
    q=deque([[start]])
    visited={tuple(start)}
    dirs=[(1,0),(-1,0),(0,1),(0,-1)]
    while q:
        path=q.popleft()
        x,y=path[-1]
        if [x,y]==goal:
            return path
        for dx,dy in dirs:
            nx,ny=x+dx,y+dy
            if 0<=nx<GRID_SIZE and 0<=ny<GRID_SIZE and [nx,ny] not in obs and (nx,ny) not in visited:
                visited.add((nx,ny))
                q.append(path+[[nx,ny]])
    return [start]

def move_teacher():
    global teacher_pos, teacher_move_counter
    teacher_move_counter+=1
    if teacher_move_counter<teacher_speed:
        return
    teacher_move_counter=0
    path=find_path(teacher_pos, student_pos, obstacles)
    if len(path)>1:
        teacher_pos=path[1]

def draw_game():
    screen.fill(BG_COLOR)
    pygame.draw.rect(screen, COLORS['header'], (0,0,WIDTH,100))
    draw_text("ACADEMIC ESCAPE", WIDTH//2, 15, WHITE, title_font, center=True)
    draw_text(f"Level: {level} | Score: {score} | Books: {books_collected}", WIDTH//2, 50, WHITE, center=True)
    draw_grid()

    for ox,oy in obstacles:
        draw_colored_rect(ox*CELL_SIZE, oy*CELL_SIZE+100, COLORS['obstacle'])
        draw_emoji(CHAIR, ox*CELL_SIZE+12, oy*CELL_SIZE+112)

    for typ,(px,py) in power_ups:
        draw_emoji(BOOK if typ=='book' else COFFEE, px*CELL_SIZE+12, py*CELL_SIZE+112)

    draw_colored_rect(goal_pos[0]*CELL_SIZE, goal_pos[1]*CELL_SIZE+100, COLORS['goal'])
    draw_emoji(GOAL, goal_pos[0]*CELL_SIZE+12, goal_pos[1]*CELL_SIZE+112)

    draw_colored_rect(student_pos[0]*CELL_SIZE, student_pos[1]*CELL_SIZE+100, COLORS['student'])
    draw_emoji(STUDENT, student_pos[0]*CELL_SIZE+12, student_pos[1]*CELL_SIZE+112)

    draw_colored_rect(teacher_pos[0]*CELL_SIZE, teacher_pos[1]*CELL_SIZE+100, COLORS['teacher'])
    draw_emoji(TEACHER, teacher_pos[0]*CELL_SIZE+12, teacher_pos[1]*CELL_SIZE+112)

    pygame.display.flip()

def show_message(msg, duration=1200):
    draw_text(msg, WIDTH//2, HEIGHT//2, COLORS['failure'] if "Caught" in msg else COLORS['success'], large_font, center=True)
    pygame.display.flip()
    pygame.time.wait(duration)

def reset_level(next_level=False, keep_layout=False):
    global level, student_pos, teacher_pos, goal_pos, obstacles, power_ups
    global teacher_speed, jump_used, books_collected, coffee_effect, game_state
    global last_obstacles, last_powerups

    game_state="playing"
    if next_level:
        level+=1
        globals()['score']+=100+(books_collected*30)
        keep_layout=False

    student_pos=[0,0]
    teacher_pos=[GRID_SIZE-1,0]
    goal_pos=[GRID_SIZE-1,GRID_SIZE-1]
    jump_used=False
    books_collected=0
    coffee_effect=0

    if not keep_layout:
        obstacles=generate_valid_obstacles(level)
        power_ups=generate_power_ups()
        last_obstacles=obstacles.copy()
        last_powerups=power_ups.copy()
    else:
        obstacles=last_obstacles.copy()
        power_ups=last_powerups.copy()

    teacher_speed=max(10-(level//2),4)

# --- GAME LOOP ---
reset_level()
clock=pygame.time.Clock()
running=True

while running:
    clock.tick(FPS)
    for event in pygame.event.get():
        if event.type==pygame.QUIT:
            running=False

    keys=pygame.key.get_pressed()
    if game_state=="playing":
        x,y=student_pos
        new_pos=student_pos[:]
        moved=False
        if keys[pygame.K_LEFT]:
            new_pos[0]=max(0,x-1); moved=True
        elif keys[pygame.K_RIGHT]:
            new_pos[0]=min(GRID_SIZE-1,x+1); moved=True
        elif keys[pygame.K_UP]:
            new_pos[1]=max(0,y-1); moved=True
        elif keys[pygame.K_DOWN]:
            new_pos[1]=min(GRID_SIZE-1,y+1); moved=True
        elif keys[pygame.K_SPACE] and not jump_used:
            new_pos=[min(GRID_SIZE-1,max(0,x+2)),y]; jump_used=True; moved=True

        if moved and new_pos not in obstacles:
            student_pos=new_pos
            for p in power_ups[:]:
                typ,pos=p
                if student_pos==pos:
                    if typ=="book": books_collected+=1; score+=25
                    elif typ=="coffee": coffee_effect=8
                    power_ups.remove(p)

        move_teacher()

        if student_pos==teacher_pos:
            show_message("Caught by Teacher!")
            reset_level(False, keep_layout=True)
        elif student_pos==goal_pos:
            show_message(f"Level {level} Complete!")
            reset_level(True)

    draw_game()

pygame.quit()
sys.exit()  this is the game whether i add this as a project
