import pygame
import sys
from collections import deque
import random
import os

# 初始化pygame
pygame.init()

# 游戏常量
CELL_SIZE = 20
GRID_WIDTH = 30
GRID_HEIGHT = 20
SCREEN_WIDTH = CELL_SIZE * GRID_WIDTH
SCREEN_HEIGHT = CELL_SIZE * GRID_HEIGHT
FPS = 10

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GRAY = (128, 128, 128)
DARK_GREEN = (0, 200, 0)

# 方向映射
DIRECTIONS = {
    pygame.K_UP: 'up',
    pygame.K_DOWN: 'down',
    pygame.K_LEFT: 'left',
    pygame.K_RIGHT: 'right'
}


class SnakeGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("贪吃蛇游戏")
        self.clock = pygame.time.Clock()

        # 使用字体文件路径（需要先下载字体文件）
        font_path = "C:/Windows/Fonts/msyh.ttc"  # 微软雅黑
        try:
            self.font = pygame.font.Font(font_path, 36)
            self.small_font = pygame.font.Font(font_path, 24)
        except:
            # 如果字体文件不存在，使用系统字体
            self.font = pygame.font.SysFont('arial', 36)
            self.small_font = pygame.font.SysFont('arial', 24)

        # 初始化游戏状态
        self.reset_game()



    def reset_game(self):
        """重置游戏状态"""
        # 初始化蛇（从左侧开始，长度为3）
        start_x = GRID_WIDTH // 4
        start_y = GRID_HEIGHT // 2
        self.snake = deque([
            (start_x, start_y),
            (start_x - 1, start_y),
            (start_x - 2, start_y)
        ])

        # 初始方向
        self.direction = 'right'
        self.next_direction = 'right'

        # 生成第一个食物
        self.food = self.generate_food()

        # 游戏状态
        self.score = 0
        self.game_over = False
        self.paused = False

    def generate_food(self):
        """生成食物位置"""
        while True:
            food_x = random.randint(0, GRID_WIDTH - 1)
            food_y = random.randint(0, GRID_HEIGHT - 1)
            if (food_x, food_y) not in self.snake:
                return (food_x, food_y)

    def handle_input(self):
        """处理用户输入"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                # 退出游戏
                if event.key == pygame.K_ESCAPE:
                    return False

                # 重新开始
                if event.key == pygame.K_r and self.game_over:
                    self.reset_game()

                # 暂停/继续
                if event.key == pygame.K_SPACE:
                    if self.game_over:
                        self.reset_game()
                    else:
                        self.paused = not self.paused

                # 方向控制（防止反向移动）
                if event.key in DIRECTIONS and not self.game_over and not self.paused:
                    new_direction = DIRECTIONS[event.key]
                    opposites = {'up': 'down', 'down': 'up', 'left': 'right', 'right': 'left'}
                    if new_direction != opposites.get(self.direction):
                        self.next_direction = new_direction

        return True

    def update(self):
        """更新游戏状态"""
        if self.game_over or self.paused:
            return

        # 更新方向
        self.direction = self.next_direction

        # 获取当前蛇头
        head = self.snake[0]

        # 计算新蛇头位置
        x, y = head
        if self.direction == 'up':
            new_head = (x, y - 1)
        elif self.direction == 'down':
            new_head = (x, y + 1)
        elif self.direction == 'left':
            new_head = (x - 1, y)
        elif self.direction == 'right':
            new_head = (x + 1, y)

        # 检查碰撞边界
        if (new_head[0] < 0 or new_head[0] >= GRID_WIDTH or
            new_head[1] < 0 or new_head[1] >= GRID_HEIGHT):
            self.game_over = True
            return

        # 检查碰撞自己
        if new_head in self.snake:
            self.game_over = True
            return

        # 移动蛇
        self.snake.appendleft(new_head)

        # 检查是否吃到食物
        if new_head == self.food:
            self.score += 10
            self.food = self.generate_food()
        else:
            # 没吃到食物，移除尾部
            self.snake.pop()

    def draw(self):
        """绘制游戏画面"""
        self.screen.fill(BLACK)

        # 绘制网格线（可选）
        for x in range(0, SCREEN_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, GRAY, (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, GRAY, (0, y), (SCREEN_WIDTH, y))

        # 绘制蛇
        for i, segment in enumerate(self.snake):
            x = segment[0] * CELL_SIZE
            y = segment[1] * CELL_SIZE
            rect = pygame.Rect(x + 1, y + 1, CELL_SIZE - 2, CELL_SIZE - 2)

            # 蛇头用深绿色，身体用浅绿色
            color = DARK_GREEN if i == 0 else GREEN
            pygame.draw.rect(self.screen, color, rect)

        # 绘制食物
        food_x = self.food[0] * CELL_SIZE
        food_y = self.food[1] * CELL_SIZE
        food_rect = pygame.Rect(food_x + 1, food_y + 1, CELL_SIZE - 2, CELL_SIZE - 2)
        pygame.draw.rect(self.screen, RED, food_rect)

        # 绘制分数
        score_text = self.font.render(f"分数: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))

        # 绘制控制提示
        control_text = self.small_font.render("方向键: 控制 | 空格: 暂停/开始 | R: 重新开始 | ESC: 退出", True, WHITE)
        self.screen.blit(control_text, (10, SCREEN_HEIGHT - 30))

        # 游戏结束提示
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(128)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))

            game_over_text = self.font.render("游戏结束!", True, WHITE)
            restart_text = self.font.render("按 R 重新开始或 ESC 退出", True, WHITE)

            text_rect1 = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30))
            text_rect2 = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))

            self.screen.blit(game_over_text, text_rect1)
            self.screen.blit(restart_text, text_rect2)

        # 暂停提示
        if self.paused and not self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(128)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))

            pause_text = self.font.render("游戏暂停", True, WHITE)
            text_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(pause_text, text_rect)

        pygame.display.flip()

    def run(self):
        """运行游戏主循环"""
        running = True

        while running:
            running = self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = SnakeGame()
    game.run()