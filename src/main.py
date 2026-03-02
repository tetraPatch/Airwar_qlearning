from src.game.game import Game
from src.trainer import Trainer
from src.test import Testing_ENV

"""cd assignment1"""
if __name__ == "__main__":
  mode = input(print("Select game mode [game/test/train]:"))
  model_path = "src/models/model_episode_200.pth"
  if mode == 'game':
    game = Game()
    game.load_ai(model_path)
    game.run_game()
  elif mode == 'train':
    train_mode = Trainer(window_size=800)
    train_mode.train(episodes=300)
  elif mode == 'test':
    test_game = Testing_ENV()
    test_game.load_test_model(model_path)
    test_game.run_test_gameMode()