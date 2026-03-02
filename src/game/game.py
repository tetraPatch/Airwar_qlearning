import pygame
import sys
import torch
from pygame.math import Vector2
from src.entities.player import Player
from src.entities.enemy import Enemy
from src.entities.bullet import Bullet
from src.trainer import DQN

class Game:
  def __init__(self, window_size=800):
    self.game_over = None
    self.bullets = None
    self.e_bulls = None
    self.enemy = None
    self.player = None
    self.model = None
    self.ui_display = True
    self.e_shoot_cooldown = 20
    self.WINDOW_SIZE = window_size
    pygame.init()
    self.screen = pygame.display.set_mode((window_size,window_size))
    pygame.display.set_caption("Space Firefight")

    self.clock = pygame.time.Clock()
    self.fps = 60
    self.reset_game()
  
  def load_ai(self, model_path):
    try:
      self.model = DQN(state_size=42,action_size=5)
      self.model.load_state_dict(torch.load(model_path))
      self.model.eval()
      print(f"Successfully loaded model from {model_path}")
    except Exception as e:
      print(f"Error loading model:{e}")
      sys.exit(1)

  def reset_game(self):
    self.enemy = Enemy(self.WINDOW_SIZE/2, 120, type='enemy')
    self.player = Player(self.WINDOW_SIZE/2, self.WINDOW_SIZE-100,type='player')
    self.bullets = []
    self.e_bulls = []
    self.game_over = False
    self.e_shoot_cooldown = 20

  def update(self):
    if self.game_over:
      return
    #更新玩家状态
    bullet = self.player.update(self.WINDOW_SIZE)
    if bullet and isinstance(bullet, list):
      for b in bullet:
        self.bullets.append(b)
    #更新敌人状态
    self.enemy.update(self.bullets,self.model)

    if self.e_shoot_cooldown == 0:
      fire_pos = Vector2(self.enemy.position.x,self.enemy.position.y + self.enemy.size/2)
      self.e_bulls.append(Bullet(fire_pos + self.enemy.direction,
                    self.enemy.direction,
                    type='enemy'))
      self.e_shoot_cooldown = 20
    else:
      self.e_shoot_cooldown -= 1
    #更新子弹位置
    for eb in self.e_bulls:
      eb.update(self.WINDOW_SIZE)
      if self.player.check_collision(eb):
          self.player.hp -= 1
          eb.active = False
          if self.player.hp <= 0:
            self.player.alive = False
            self.game_over = True
      if not eb.active: self.e_bulls.remove(eb)

    for b in self.bullets:
      b.update(self.WINDOW_SIZE)
      #更新子弹碰撞
      if self.enemy.check_collision(b):
        self.enemy.hp -=1
        eb.active = False
        if self.enemy.hp == 0:
          self.enemy.alive = False
          self.game_over = True
      if not b.active: self.bullets.remove(b)

  def draw(self):
    """fill the background"""
    self.screen.fill((255,255,255))
    bgimg = pygame.image.load('src/image/background.png')
    self.screen.blit(bgimg,(0,0))

    """spawn enemy and player"""
    for aircraft in [self.player, self.enemy]:
      aircraft.spawn(self.screen)
    for bullet in self.bullets:
      bullet.draw(self.screen)
    for eb in self.e_bulls:
      eb.draw(self.screen)

    if self.game_over:
      font = pygame.font.Font(None,74)
      text = font.render('Victory !', True, (255,0,0))
      if not self.player.alive:
        text = font.render('Game Over', True, (255,0,0))
      t_rect = text.get_rect(center=(self.WINDOW_SIZE/2,self.WINDOW_SIZE/2))
      self.screen.blit(text,t_rect)
    
    pygame.display.flip()
  
  def run_game(self):
    running = True
    while running:
      for event in pygame.event.get():
        if event.type == pygame.QUIT:
          running = False
        elif event.type == pygame.KEYDOWN:
          if event.key == pygame.K_ESCAPE:
            running = False
          elif event.key == pygame.K_r and self.game_over:
            self.reset_game()
          elif event.key == pygame.K_y:
            self.ui_display = False
      if not self.ui_display:
        self.update()
        self.draw()
      else:
        """draw init ui"""
        self.init_ui()
      self.clock.tick(self.fps)

    pygame.quit()
    sys.exit()

  def init_ui(self):
    self.screen.fill((255,255,255))
    bgimg = pygame.image.load('src/image/background.png')
    self.screen.blit(bgimg,(0,0))
    font = pygame.font.Font(None, 74)
    title = font.render('Space Firefight', True, (255, 255, 255))
    title_rect = title.get_rect(center=(self.WINDOW_SIZE / 2, self.WINDOW_SIZE / 2 -100))
    self.screen.blit(title, title_rect)
    font2 = pygame.font.Font(None, 35)
    description = [
    "Control the space fighter.",
    "Survive and fire for victory!",
    "Start the game [Y]",
    "Restart [R]",
    "Move: WASD",
    "Shoot [SPACE]",
    "Quit the game [ESC]",
      ]
    line_height = font2.get_height()
    for i, line in enumerate(description):
      text = font2.render(line, True, (255, 255, 255))
      text_rect = text.get_rect(center=(self.WINDOW_SIZE / 2, self.WINDOW_SIZE / 2 + i * line_height))
      self.screen.blit(text, text_rect)
    pygame.display.flip()