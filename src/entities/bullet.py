import pygame
from pygame.math import Vector2

class Bullet:
  def __init__(self, position, direction, speed=9, type='player'):
    self.type = type
    self.position = Vector2(position)
    self.direction = Vector2(direction).normalize()
    self.speed = speed
    self.radius = 4
    self.active = True
    self.rect = pygame.Rect(
      position.x - self.radius,
      position.y - self.radius,
      self.radius * 2,
      self.radius * 2
    )
  """更新子弹位置"""
  def update(self, screen_size):
    firedir = Vector2(0,-1)
    #敌人开火方向调整
    if(self.type == 'enemy'): firedir = Vector2(0,1)
    self.position += firedir *self.speed #self.direction * self.speed
    self.rect.center = self.position
    is_out_of_boundary = self.position.x - self.radius < 0 or self.position.y - self.radius < 0
    if is_out_of_boundary: self.active = False

  """绘制子弹"""
  def draw(self, screen):
    #red:255 0 0  yellow:255 255 0
    b_c = (255, 255, 0)
    if self.type == 'enemy':
      b_c = (255,0,0)
    pygame.draw.circle(screen, b_c, self.position, self.radius)