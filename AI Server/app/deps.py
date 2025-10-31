import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MODEL_PATH_EASY: str = "./weights/caro_cnn_best.h5"
    MODEL_PATH_MEDIUM: str = "./weights/caro_cnn_best.h5"
    MODEL_PATH_HARD: str = "./weights/caro_cnn_best.h5"
    BOARD_N: int = 15
    class Config:
        env_file = ".env"

settings = Settings()


