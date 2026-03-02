import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pygame
import random
from collections import deque
from src.entities.enemy import Enemy
from src.entities.bullet import Bullet
from pygame.math import Vector2

class DQN(nn.Module):
  def __init__(self, state_size, action_size):
      super(DQN, self).__init__()
      self.fc1 = nn.Linear(state_size, 256)
      self.fc2 = nn.Linear(256, 128)
      self.fc3 = nn.Linear(128, 64)
      self.fc4 = nn.Linear(64, action_size)

  def forward(self, x):
      x = torch.relu(self.fc1(x))
      x = torch.relu(self.fc2(x))
      x = torch.relu(self.fc3(x))
      return self.fc4(x)

class Trainer():
  def __init__(self, window_size=800):
      pygame.init()
      self.window_size = window_size
      self.screen = pygame.display.set_mode((window_size, window_size))
      self.clock = pygame.time.Clock()

      # 训练参数
      self.memory = deque(maxlen=20000)
      self.gamma = 0.95
      self.epsilon = 1.0
      self.epsilon_min = 0.05
      self.epsilon_decay = 0.995
      self.batch_size = 32
      self.train_start = 1000

      # 创建模型
      self.enemy = Enemy(window_size/2, 60, type='enemy')
      self.simu_player = Enemy(
         random.randint(100,window_size-100),
         random.randint(300,800),
         size=50,
         speed=5,
         type='player'
         )
      self.model = DQN(self.enemy.state_size, self.enemy.action_size)
      self.optimizer = optim.Adam(self.model.parameters())
      # 随机生成子弹存储
      self.bullets = []
      # 开火子弹存储
      self.fire_bulls = []
      self.episode_rewards = []
  
  def generate_simuPlayer_Bullet(self):
    """生成随机子弹"""
    """模拟玩家可能射击位置生成子弹"""
    #x_distance = abs(self.enemy.position.x - self.simu_player.position.x)
    shoot_signal = random.randint(0,10)
    if shoot_signal <= 4:
      #玩家活动范围 x:0-800 y:300-800
      #pos = Vector2(random.randint(50, 750),random.randint(650, self.window_size))
      sp_pos = Vector2(self.simu_player.position.x, self.simu_player.position.y)
      #模拟玩家移动
      simu_player_dir = Vector2(random.uniform(-1, 1), random.uniform(-1, 1))
      dir = Vector2(random.uniform(-1,1), 1)
      self.simu_player.move(simu_player_dir,800)
      self.bullets.append(Bullet(sp_pos, dir,type='player'))
      #self.bullets.append(Bullet(pos, dir,type='player'))

  def get_reward(self):
    """calculate reward"""
    reward = 0
    # too close or far away from simu_player ----> penalty
    player_position = Vector2(self.simu_player.position.x, self.simu_player.position.y)
    dist_to_player = (self.enemy.position - player_position).length()
    if dist_to_player > 400 or dist_to_player < 100:
        reward -= 2

    # distance between enemy and simu_player on x-Asix
    # being too far away or too close will have deduction 
    x_distance = abs(self.enemy.position.x - self.simu_player.position.x)
    y_distance = abs(self.enemy.position.y - self.simu_player.position.y)
    if x_distance >= 30:
      reward -= 2
    if y_distance <= 120:
      reward -= 2
    """
    躲避子弹和射击玩家都有奖励
    且距离子弹/命中玩家距离越远，奖励越多
    x轴上与模拟玩家接近，获得奖励
    被模拟玩家子弹命中给予处罚
    """
    for bullet in self.bullets:
      # 检查是否在子弹前进方向上
      # get the distance between aircraft and bullet line
      x1, y1 = self.enemy.position.x, self.enemy.position.y
      a = bullet.direction.y
      b = -bullet.direction.x
      c = bullet.direction.x * bullet.position.y - bullet.direction.y * bullet.position.x
      distance = abs(a * x1 + b * y1 + c) / ((a * a + b * b) ** 0.5)

      dx = x1 - bullet.position.x
      dy = y1 - bullet.position.y
      in_front = (dx * bullet.direction.x + dy * bullet.direction.y) >= 0

      if in_front:  # on the bullet direction
        if distance < 20:
          reward -= 2.0
        else:
          reward += 1
    
    for eb in self.fire_bulls:
      e_to_sp = abs(self.enemy.position.x - self.simu_player.position.x)
      if e_to_sp < 20:
        reward +=  2
      if self.simu_player.check_collision(eb):
      # higher reward with hitting the simu_player from longer distance
        reward += dist_to_player*0.1
        if self.simu_player.hp <= 3:
          reward += 10

    return reward
  
  def train_step(self):
    if len(self.memory) < self.train_start:
        return

    batch = random.sample(self.memory, self.batch_size)
    states = torch.FloatTensor([transition[0] for transition in batch])
    actions = torch.LongTensor([transition[1] for transition in batch])
    rewards = torch.FloatTensor([transition[2] for transition in batch])
    next_states = torch.FloatTensor([transition[3] for transition in batch])
    dones = torch.FloatTensor([transition[4] for transition in batch])

    current_q = self.model(states).gather(1, actions.unsqueeze(1))
    next_q = self.model(next_states).max(1)[0].detach()
    target_q = rewards + (1 - dones) * self.gamma * next_q

    loss = nn.MSELoss()(current_q.squeeze(), target_q)

    self.optimizer.zero_grad()
    loss.backward()
    self.optimizer.step()

  def train(self, episodes=1000):
    """训练模型"""
    bgimg = pygame.image.load('src/image/trainbg.jpg')
    for episode in range(episodes):
      self.enemy = Enemy(random.randrange(400,600), 150, type='enemy')
      self.simu_player = Enemy(
        random.randint(200,self.window_size-200),
        random.randint(330,600),
        size=50,
        speed=5,
        type='player'
        )
      episode_reward = 0
      for step in range(1000):
          # 处理pygame事件
          for event in pygame.event.get():
              if event.type == pygame.QUIT:
                  pygame.quit()
                  return
          #generate random bullect and player every 50 steps
          if step % 50 == 0:
            self.generate_simuPlayer_Bullet()
          # 获取当前状态
          state = self.enemy.get_state(self.bullets)

          # epsilon-greedy策略选择动作
          # 模拟玩家同步进行随机移动
          if random.random() < self.epsilon:
            action = random.randrange(self.enemy.action_size)
            self.enemy.move(self.enemy.actions[action], self.window_size)
            #self.simu_player.move(self.simu_player.actions[random.randint(0,3)],self.window_size)
            if self.enemy.isAbleShoot(action):
              fire_pos = Vector2(self.enemy.position.x,self.enemy.position.y + self.enemy.size/2)
              self.fire_bulls.append(Bullet(fire_pos + self.enemy.direction,
                          self.enemy.direction,
                          type='enemy'
                          ))
          else:
            action,shoot_signal = self.enemy.act(state, self.model)
            if shoot_signal:
              fire_pos = Vector2(self.enemy.position.x,self.enemy.position.y + self.enemy.size/2)
              self.fire_bulls.append(Bullet(fire_pos + self.enemy.direction,
                          self.enemy.direction,
                          type='enemy'
                          ))
          
          self.simu_player.move(self.simu_player.actions[random.randint(0,3)],self.window_size)

          # 更新子弹和状态
          for bullet in self.bullets:
              bullet.update(self.window_size)
              if self.enemy.check_collision(bullet):
                  self.enemy.hp -= 1
                  bullet.active = False
                  if self.enemy.hp <= 0:
                      self.enemy.alive = False
              if not bullet.active: self.bullets.remove(bullet)
          for eb in self.fire_bulls:
              eb.update(self.window_size)
              if self.simu_player.check_collision(eb):
                 self.simu_player.hp -= 1
                 eb.active = False
                 if self.simu_player.hp <= 0:
                  self.simu_player.alive = False
              if not eb.active: self.fire_bulls.remove(eb)

          # 获取奖励和下一个状态
          reward = self.get_reward()
          next_state = self.enemy.get_state(self.bullets)
          done = not self.enemy.alive or not self.simu_player.alive

          # 存储经验
          self.memory.append((state, action, reward, next_state, done))

          # 训练网络
          self.train_step()

          self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)

          episode_reward += reward

          # 渲染训练过程：子弹和ai
          self.screen.blit(bgimg,(0,0))
          self.enemy.spawn(self.screen)
          self.simu_player.spawn(self.screen)
          for bullet in self.bullets:
              bullet.draw(self.screen)
          for eb in self.fire_bulls:
             eb.draw(self.screen)

          # 显示训练信息
          font = pygame.font.Font(None, 24)
          info_text = f"Episode: {episode + 1}, Step: {step}, Reward: {episode_reward:.2f}"
          text_surface = font.render(info_text, True, (255, 255, 255))
          self.screen.blit(text_surface, (10, 10))

          pygame.display.flip()
          self.clock.tick(60)  # 控制帧率

          if done:
              break

      self.episode_rewards.append(episode_reward)
      print(f"Episode: {episode + 1}, Reward: {episode_reward:.2f}, Epsilon: {self.epsilon:.2f}")
      # 每100个episode保存一次模型
      if (episode + 1) % 100 == 0:
        torch.save(self.model.state_dict(), f'src/models/model_episode_{episode + 1}.pth')

  def load_model(self, path):
      """加载训练好的模型"""
      self.model.load_state_dict(torch.load(path))
      self.model.eval()