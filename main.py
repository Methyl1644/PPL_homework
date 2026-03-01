# -*- coding: utf-8 -*-
import pygame
import random
import sys
import json
import os
import time

HIGHSCORE_FILE = "highscore.json"
#将最高分放到highscore.json文件里，保证稳定一致性

COLORS = {
    0: (205, 193, 180),
    2: (238, 228, 218),
    4: (237, 224, 200),
    8: (242, 177, 121),
    16: (245, 149, 99),
    32: (246, 124, 95),
    64: (246, 94, 59),
    128: (237, 207, 114),
    256: (237, 204, 97),
    512: (237, 200, 80),
    1024: (237, 197, 63),
    2048: (237, 194, 46),
}
TEXT_COLOR_LIGHT = (249, 246, 242)
TEXT_COLOR_DARK = (119, 110, 101)
FONT_BIG = ("Verdana", 40, "bold")
FONT_MEDIUM = ("Verdana", 30)
FONT_SMALL = ("Verdana", 20)

#明确各个数字的颜色以及字体格式

class Game2048:
    def __init__(self):
        """初始化游戏对象，设置Pygame和游戏状态"""
        pygame.init()
        self.screen = pygame.display.set_mode((650, 550))
        pygame.display.set_caption("2048 Game - Python Project")
        self.clock = pygame.time.Clock()
        self.highscore = self.load_highscore()
        self.reset()
        self.undo_message_time = 0

    def load_highscore(self):
        """加载最高分从JSON文件"""
        if os.path.exists(HIGHSCORE_FILE):
            try:
                with open(HIGHSCORE_FILE, 'r') as f:
                    return json.load(f).get('highscore', 0)
            except:
                return 0
        return 0
    

    def save_highscore(self):
        """保存最高分到JSON文件"""
        if self.score > self.highscore:
            self.highscore = self.score
            with open(HIGHSCORE_FILE, 'w') as f:
                json.dump({'highscore': self.highscore}, f)

    def reset(self):
        """重置游戏状态，初始化棋盘和分数"""
        self.grid = [[0] * 4 for _ in range(4)]
        self.score = 0
        self.history = []
        self.add_new_tile()
        self.add_new_tile()
        self.save_state()

    def save_state(self):
        """保存当前游戏状态到历史记录，用于撤销，使用栈来保存历史状态"""
        self.history.append(([row[:] for row in self.grid], self.score))
        if len(self.history) > 10:
            self.history.pop(0)

    def undo(self):
        """撤销上一步操作，恢复到之前状态"""
        if len(self.history) > 1:
            self.history.pop()
            prev_grid, prev_score = self.history[-1]
            self.grid = [row[:] for row in prev_grid]
            self.score = prev_score
            self.undo_message_time = time.time() + 2
            return True
        return False

    def add_new_tile(self):
        """在随机空位置添加新数字块（2或4）"""
        empty = [(i, j) for i in range(4) for j in range(4) if self.grid[i][j] == 0]
        if empty:
            i, j = random.choice(empty)
            self.grid[i][j] = 4 if random.random() < 0.1 else 2

    def compress_merge(self, line):
        """压缩并合并一行数字块，计算分数增量"""
        new_line = [x for x in line if x != 0]
        score_inc = 0
        i = 0
        while i < len(new_line) - 1:
            if new_line[i] == new_line[i + 1]:
                new_line[i] *= 2
                score_inc += new_line[i]
                new_line.pop(i + 1)
            else:
                i += 1
        new_line += [0] * (4 - len(new_line))
        return new_line, score_inc

    def move(self, direction):
        """执行指定方向的移动，合并数字块并更新分数"""
        moved = False
        old_grid = [row[:] for row in self.grid]
        score_inc_total = 0
        if direction == "left":
            for i in range(4):
                self.grid[i], inc = self.compress_merge(self.grid[i])
                score_inc_total += inc
        elif direction == "right":
            for i in range(4):
                rev = self.grid[i][::-1]
                rev, inc = self.compress_merge(rev)
                self.grid[i] = rev[::-1]
                score_inc_total += inc
        elif direction == "up":
            for j in range(4):
                col = [self.grid[i][j] for i in range(4)]
                col, inc = self.compress_merge(col)
                for i in range(4):
                    self.grid[i][j] = col[i]
                score_inc_total += inc
        elif direction == "down":
            for j in range(4):
                col = [self.grid[i][j] for i in range(4)][::-1]
                col, inc = self.compress_merge(col)
                for i in range(4):
                    self.grid[3-i][j] = col[i]
                score_inc_total += inc

        if self.grid != old_grid:
            moved = True
            self.score += score_inc_total
            self.add_new_tile()
            self.save_state()
        return moved

    def is_game_over(self):
        """检查游戏是否结束（无空位且无法合并）"""
        if any(0 in row for row in self.grid):
            return False
        for di, dj in [(0,1),(1,0)]:
            for i in range(4):
                for j in range(4):
                    ni, nj = i + di, j + dj
                    if ni < 4 and nj < 4 and self.grid[i][j] == self.grid[ni][nj]:
                        return False
        return True

    def draw(self):
        """绘制游戏界面，包括棋盘、分数和状态"""
        self.screen.fill((187, 173, 160))

        font = pygame.font.SysFont(*FONT_MEDIUM)
        self.screen.blit(font.render(f"Score: {self.score}", True, (255, 255, 255)), (20, 20))
        self.screen.blit(font.render(f"  Best: {self.highscore}", True, (255, 255, 255)), (220, 20))

        hint = pygame.font.SysFont(*FONT_SMALL).render("Arrow keys or lowercase wasd to move | u: Undo | r: Restart", True, (255, 255, 255))
        self.screen.blit(hint, (20, 70))

        if self.undo_message_time > time.time():
            undo_text = pygame.font.SysFont("Verdana", 35, bold=True).render("", True, (0, 255, 0))
            self.screen.blit(undo_text, (80, 220))

        for i in range(4):
            for j in range(4):
                value = self.grid[i][j]
                color = COLORS.get(value, (0, 0, 0))
                pygame.draw.rect(self.screen, color, (j*100 + 20, i*100 + 120, 80, 80), border_radius=10)
                if value > 0:
                    text_color = TEXT_COLOR_LIGHT if value > 4 else TEXT_COLOR_DARK
                    text = pygame.font.SysFont(*FONT_BIG).render(str(value), True, text_color)
                    text_rect = text.get_rect(center=(j*100 + 60, i*100 + 160))
                    self.screen.blit(text, text_rect)

        if any(any(cell >= 2048 for cell in row) for row in self.grid):#获胜判断
            win_text = pygame.font.SysFont("Verdana", 60, bold=True).render("YOU WIN!", True, (255, 215, 0))
            self.screen.blit(win_text, (40, 220))
        elif self.is_game_over():#失败判断
            over_text = pygame.font.SysFont("Verdana", 60, bold=True).render("GAME OVER!", True, (255, 0, 0))
            self.screen.blit(over_text, (20, 220))

        pygame.display.flip()

    def run(self):
        """运行游戏主循环，处理事件和绘制"""
        while True:
            self.draw()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.save_highscore()
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:  # 小写 r 重启
                        self.reset()
                    elif event.key == pygame.K_u:  # 小写 u Undo
                        self.undo()
                    elif event.key in (pygame.K_UP, pygame.K_w):
                        self.move("up")
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.move("down")
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        self.move("left")
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        self.move("right")
            self.clock.tick(60)

if __name__ == "__main__":
    game = Game2048()
    game.run()