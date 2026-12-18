import random
import sys
import pygame

pygame.init()

# --- Настройки ---
CELL = 20                    # размер клетки
COLS, ROWS = 20, 20          # размер поля в клетках
WIDTH, HEIGHT = COLS * CELL, ROWS * CELL
PANEL = 40                   # высота панели со счётом
FPS = 8                      # скорость игры (больше = быстрее)

# Цвета
BG = (22, 33, 62)
PANEL_BG = (26, 26, 46)
HEAD = (124, 252, 0)
BODY = (76, 175, 80)
FOOD = (233, 69, 96)
WHITE = (255, 255, 255)

screen = pygame.display.set_mode((WIDTH, HEIGHT + PANEL))
pygame.display.set_caption("Змейка")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 24)
big_font = pygame.font.SysFont("arial", 40, bold=True)


def place_food(snake):
    """Ставит еду в случайную свободную клетку."""
    while True:
        pos = (random.randrange(COLS), random.randrange(ROWS))
        if pos not in snake:
            return pos


def new_game():
    snake = [(10, 10), (9, 10), (8, 10)]
    direction = (1, 0)
    food = place_food(snake)
    return snake, direction, food, 0


def draw_text_center(text, fnt, y):
    surf = fnt.render(text, True, WHITE)
    rect = surf.get_rect(center=(WIDTH // 2, y))
    screen.blit(surf, rect)


snake, direction, food, score = new_game()
next_direction = direction
best = 0
game_over = False
paused = False

while True:
    # --- Обработка клавиш ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            key = event.key

            if game_over:
                if key == pygame.K_r:        # R — начать заново
                    snake, direction, food, score = new_game()
                    next_direction = direction
                    game_over = False
                continue

            if key == pygame.K_SPACE:        # пробел — пауза
                paused = not paused

            # Нельзя разворачиваться на 180°
            if key in (pygame.K_UP, pygame.K_w) and direction != (0, 1):
                next_direction = (0, -1)
            elif key in (pygame.K_DOWN, pygame.K_s) and direction != (0, -1):
                next_direction = (0, 1)
            elif key in (pygame.K_LEFT, pygame.K_a) and direction != (1, 0):
                next_direction = (-1, 0)
            elif key in (pygame.K_RIGHT, pygame.K_d) and direction != (-1, 0):
                next_direction = (1, 0)

    # --- Логика игры ---
    if not game_over and not paused:
        direction = next_direction
        head = (snake[0][0] + direction[0], snake[0][1] + direction[1])

        hit_wall = not (0 <= head[0] < COLS and 0 <= head[1] < ROWS)
        hit_self = head in snake

        if hit_wall or hit_self:
            game_over = True
            best = max(best, score)
        else:
            snake.insert(0, head)
            if head == food:
                score += 1
                food = place_food(snake)
            else:
                snake.pop()                  # еду не съели — хвост убираем

    # --- Отрисовка ---
    screen.fill(PANEL_BG)
    pygame.draw.rect(screen, BG, (0, PANEL, WIDTH, HEIGHT))

    # Панель со счётом
    info = font.render(f"Счёт: {score}   Рекорд: {best}", True, WHITE)
    screen.blit(info, (10, 8))

    # Еда
    pygame.draw.circle(
        screen, FOOD,
        (food[0] * CELL + CELL // 2, food[1] * CELL + CELL // 2 + PANEL),
        CELL // 2 - 2,
    )

    # Змейка
    for i, (x, y) in enumerate(snake):
        color = HEAD if i == 0 else BODY
        pygame.draw.rect(
            screen, color,
            (x * CELL + 1, y * CELL + 1 + PANEL, CELL - 2, CELL - 2),
        )

    # Надписи
    if game_over:
        draw_text_center("Игра окончена", big_font, PANEL + HEIGHT // 2 - 20)
        draw_text_center("Нажми R, чтобы начать заново", font, PANEL + HEIGHT // 2 + 25)
    elif paused:
        draw_text_center("Пауза", big_font, PANEL + HEIGHT // 2)

    pygame.display.flip()
    clock.tick(FPS)