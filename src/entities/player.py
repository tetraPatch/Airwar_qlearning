from pygame.math import Vector2
import pygame
from .aircraft import Aircraft

class Player(Aircraft):
    """player aircraft"""

    def update(self, screen_size):
        """handeling input and update status"""
        super().update(screen_size)

        if not self.alive:
            return None

        # 处理移动输入
        direction = Vector2(0, 0)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            direction.y -= 1  # upward
        if keys[pygame.K_s]:
            direction.y += 1  # downward
        if keys[pygame.K_a]:
            direction.x -= 1  # left
        if keys[pygame.K_d]:
            direction.x += 1  # right

        if direction.length() > 0:
            self.move(direction, screen_size)

        # 处理射击
        return self.shoot() if keys[pygame.K_SPACE] else None