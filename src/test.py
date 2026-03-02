import time
import pygame
import torch
import os
import random
from pygame.math import Vector2
from src.entities.bullet import Bullet
from src.entities.enemy import Enemy
from src.trainer import DQN

class Testing_ENV:
  def __init__(self, window_size=800):
    self.start = None
    self.model = None
    pygame.init()
    self.WINDOW_SIZE = window_size
    self.screen = pygame.display.set_mode((window_size, window_size))
    pygame.display.set_caption("Testing AI Space Fighter")
    self.clock = pygame.time.Clock()
    self.FPS = 60

    self.enemy = Enemy(window_size / 2, 60, type='enemy')
    self.simu_player = Enemy(
      random.randint(200,window_size-200),
      random.randint(330,600),
      size=50,
      speed=5,
      type='player'
      )
    self.bullets = []
    self.firebulls = []
    self.generate_randb_simup()
  
  def load_test_model(self, path):
    try:
      self.model = DQN(state_size=42, action_size=5)
      self.model.load_state_dict(torch.load(path))
      self.model.eval()
    except Exception as e:
      print(f"Error loading model: {e}")

  def generate_randb_simup(self):
    shoot_signal = random.randint(0,10)
    if shoot_signal <= 7:
      self.simu_player.cooldown_count = self.simu_player.shoot_cooldown
      sp_pos = Vector2(self.simu_player.position.x, self.simu_player.position.y)

      dir = Vector2(random.uniform(-1,1), 1)
      self.bullets.append(Bullet(sp_pos, dir,type='player'))
  
  def run_test_gameMode(self):
    running = True
    flag = True
    bgimg = pygame.image.load('src/image/simu.jpg')
    sp_shoot_cooddown = 50
    e_shoot_cooldown = 20
    while running:
      for event in pygame.event.get():
        if event.type == pygame.QUIT:
          running = False
        if event.type == pygame.KEYDOWN:
          if event.key == pygame.K_ESCAPE:
            running = False
      if flag:
        self.start = time.time()
        flag = False
      if sp_shoot_cooddown <= 0:
        self.generate_randb_simup()
        sp_shoot_cooddown = 50
      else: sp_shoot_cooddown -= 1
      self.simu_player.move(Vector2(random.randint(-10,10),random.randint(-10,10)),800)
      
      #state = self.enemy.get_state(self.bullets)
      #action,shoot = self.enemy.act(state, self.model)
      #self.enemy.move(self.enemy.actions[action],800)
      self.enemy.update(self.bullets,model=self.model)
      if e_shoot_cooldown == 0:
        fire_pos = Vector2(self.enemy.position.x,self.enemy.position.y + self.enemy.size/2)
        self.firebulls.append(Bullet(fire_pos + self.enemy.direction,
                    self.enemy.direction,
                    type='enemy'))
        e_shoot_cooldown = 20
      else:
        e_shoot_cooldown -= 1
      #if bullet and isinstance(bullet, list):  # 检查返回值是否为列表
        #for bulls in bullet:
          #self.bullets.append(bulls)
      for bullet in self.bullets:
        bullet.update(self.WINDOW_SIZE)
        if self.enemy.check_collision(bullet):
            self.enemy.hp -= 1
            bullet.active = False
            if self.enemy.hp <= 0:
              self.enemy.alive = False
        if not bullet.active: self.bullets.remove(bullet)

      for eb in self.firebulls:
        eb.update(self.WINDOW_SIZE)
        if self.simu_player.check_collision(eb):
            self.simu_player.hp -= 1
            eb.active = False
            if self.simu_player.hp <= 0:
              self.simu_player.alive = False
        if not eb.active: self.firebulls.remove(eb)

      if not self.enemy.alive or not self.simu_player.alive:
        print("AI space fighter is destroyed!")
        self.enemy.hp = 10
        self.enemy.alive = True
        self.simu_player.hp = 5
        self.simu_player.alive = True
        flag = True
      # generate visible testing process
      self.screen.fill((255,255,255))
      self.screen.blit(bgimg,(0,0))
      self.enemy.spawn(self.screen)
      self.simu_player.spawn(self.screen)
      for b in self.bullets:
        b.draw(self.screen)
      for eb in self.firebulls:
        eb.draw(self.screen)
      
      font = pygame.font.Font(None, 36)
      text = font.render(f"HP: {self.enemy.hp}  time: {int(time.time()-self.start)}  Simu-player HP: {self.simu_player.hp}",
                          True,
                          (255, 255, 255)
                          )
      self.screen.blit(text, (10, 10))

      pygame.display.flip()
      self.clock.tick(self.FPS)
    
    pygame.quit()