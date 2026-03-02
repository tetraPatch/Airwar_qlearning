import pygame
import random
from pygame.math import Vector2
from .bullet import Bullet

class Aircraft:
  def __init__(self, x, y, size=50, speed=5, type='player'):
    """
    img:飞机外观
    position:位置
    size:体积
    speed:移动速度
    direction:朝向
    alive:存活判定
    hp:血量
    shoot_cooldown:射击冷却
    cooldown_count:冷却计数
    rect:碰撞箱
    type:单位类型
    """
    self.img = None
    self.position = Vector2(x, y)
    self.size = size
    self.speed = speed
    self.direction = Vector2(0, -1)
    self.alive = True
    self.hp = 3
    self.shoot_cooldown = 10
    self.cooldown_count = 0
    self.rect = pygame.Rect(x - size / 2, y - size / 2, size-15, size)
    self.type = type
    """根据type设置玩家与敌人飞机外观"""
    player_img = pygame.image.load('src/image/player.png')
    enemy_img = pygame.image.load('src/image/spaceship.png')
    if(type == 'enemy'):
      self.img = enemy_img
      self.hp = 10
      self.direction = Vector2(0, 1)
      self.shoot_cooldown = 20
    else:
      self.img = player_img
  
  """移动"""
  def move(self, direction, screen_size):
    if not self.alive or direction.length()==0:
      return
    update_pos = self.position + direction.normalize() * self.speed
    half_size = self.size / 2
    #玩家边界判定 x:screen_size y:screen_size to 300
    #敌人边界判定 x:screen_size y:0 to 350
    if (update_pos.x - half_size < 0 or
        update_pos.x + half_size > screen_size):
      return
    if self.type == 'player':
      if (update_pos.y - half_size < 300 or
          update_pos.y + half_size > screen_size):
        return
    else:
      if (update_pos.y - half_size < 0 or
          update_pos.y + half_size > 350):
        return

    self.position = update_pos
    #self.direction = direction.normalize()
    self.rect.center = self.position

  """射击"""
  def shoot(self):
    if not self.alive or self.cooldown_count > 0:
      return None
    
    self.cooldown_count = self.shoot_cooldown
    fire_pos = Vector2(self.position.x,self.position.y + self.size/2)
    Bullets = []
    Bullets.append(Bullet(fire_pos + self.direction * self.size, self.direction, type=self.type))
    return Bullets

  """更新射击冷却"""
  def update(self, screen_size):
    if self.cooldown_count > 0:
      self.cooldown_count -= 1
    return None

  """子弹命中检测"""
  def check_collision(self, bullet):
    return self.alive and self.rect.colliderect(bullet.rect)

  """生成"""
  def spawn(self, screen):
    #透明长方形碰撞箱
    shape_sur = pygame.Surface(pygame.Rect(self.rect).size, pygame.SRCALPHA)
    if self.alive:
      """绘制飞机"""
      pygame.draw.rect(shape_sur, (255,255,255,0), shape_sur.get_rect())
      screen.blit(shape_sur, self.rect)
      screen.blit(self.img, (self.position.x-self.rect.width/2-5,self.position.y-self.rect.height/2))