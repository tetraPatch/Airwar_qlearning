import pygame
import torch
import random
import numpy as np
from pygame.math import Vector2
from .aircraft import Aircraft
from .bullet import Bullet

class Enemy(Aircraft):
  def __init__(self, x, y, size=60, speed=4.5, type='enenmy'):
    super().__init__(x, y, size, speed, type)
    self.state_size = 42
    self.action_size = 5 #上-下-左-右-射击
    self.actions = {
        0: Vector2(0, -1),  # 上
        1: Vector2(0, 1),  # 下
        2: Vector2(-1, 0),  # 左
        3: Vector2(1, 0),  # 右
        4: Vector2(0, 0),  # 射击
    }

  def get_state(self, bullets):
    """获取状态向量"""
    state = []
    # 飞机位置坐标
    state.extend([self.position.x / 800, self.position.y / 800])

    bullet_info = []
    for bullet in bullets[:10]:
        # 子弹相对位置
        rel_pos = bullet.position - self.position
        bullet_info.extend([rel_pos.x / 800, rel_pos.y / 800])
        bullet_info.extend([bullet.direction.x, bullet.direction.y])

    # 如果子弹少于10个，用0填充
    while len(bullet_info) < 40:
        bullet_info.extend([0, 0, 0, 0])

    state.extend(bullet_info)
    return np.array(state)

  def isAbleShoot(self,action):
    shoot = False
    if action == 4 and self.cooldown_count <= 0:
      self.cooldown_count = self.shoot_cooldown
      shoot = True
    else:
      self.cooldown_count -=1
    return shoot
  
  def act(self, state, model):
    """根据状态选择动作"""
    if not self.alive:
        return None

    with torch.no_grad():
        state_tensor = torch.FloatTensor(state).unsqueeze(0)
        q_values = model(state_tensor)
        action = q_values.max(1)[1].item()
    
    shoot = self.isAbleShoot(action)
    self.move(self.actions[action],800)
    return action,shoot
  
  
  def update(self, bullets, model=None):
    super().update(800)

    if model is None or not self.alive:
        return None

    state = self.get_state(bullets)
    return self.act(state, model)  # 模型选择的动作