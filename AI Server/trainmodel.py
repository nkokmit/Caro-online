# ==== 1. Mount Google Drive ====
from google.colab import drive
drive.mount('/content/drive')

# ==== 2. Load dataset JSON ====
import json
json_path = "/content/drive/MyDrive/renju_games.json"  # chỉnh lại nếu để chỗ khác
with open(json_path, "r", encoding="utf-8") as f:
    games = json.load(f)
print("Số ván:", len(games))

# ==== 3. Hàm xử lý ====
import numpy as np, tensorflow as tf

BOARD_N = 15
BOARD_SIZE = BOARD_N * BOARD_N

def make_channels(board, current_player):
    ch0 = (board == current_player).astype(np.float32)
    ch1 = (board == -current_player).astype(np.float32)
    return np.stack([ch0, ch1], axis=-1)

def game_to_samples(game):
    xs, os = game["board"]["x"], game["board"]["o"]
    board = np.zeros((BOARD_N, BOARD_N), dtype=np.int8)
    X_samples, y_idx = [], []
    ix = io = 0
    total = len(xs)+len(os)
    for t in range(total):
        if t%2==0:
            if ix>=len(xs): break
            move, player = xs[ix], 1; ix+=1
        else:
            if io>=len(os): break
            move, player = os[io], -1; io+=1
        X_samples.append(make_channels(board, player))
        y_idx.append(move)
        r,c = divmod(move, BOARD_N)
        if board[r,c]!=0: break
        board[r,c] = player
    return X_samples, y_idx

def data_generator(games, batch_size=128):
    Xb, yb = [], []
    while True:
        for g in games:
            Xs, ys = game_to_samples(g)
            for state, move in zip(Xs, ys):
                Xb.append(state)
                yb.append(tf.keras.utils.to_categorical(move, num_classes=BOARD_SIZE))
                if len(Xb) >= batch_size:
                    yield np.array(Xb), np.array(yb)
                    Xb, yb = [], []

# ==== 4. Chia train/val ====
split_idx = int(len(games)*0.9)
train_games, val_games = games[:split_idx], games[split_idx:]
train_gen = data_generator(train_games, 128)
val_gen   = data_generator(val_games, 128)

# ==== 5. Model CNN ====
from tensorflow.keras import layers, models
def build_model():
    m = models.Sequential([
        layers.Conv2D(64,3,padding='same',activation='relu',input_shape=(15,15,2)),
        layers.BatchNormalization(),
        layers.Conv2D(128,3,padding='same',activation='relu'),
        layers.BatchNormalization(),
        layers.Flatten(),
        layers.Dense(256,activation='relu'),
        layers.Dropout(0.3),
        layers.Dense(225,activation='softmax')
    ])
    m.compile(optimizer='adam', loss='categorical_crossentropy',
              metrics=['accuracy',
                       tf.keras.metrics.TopKCategoricalAccuracy(k=3,name="top3"),
                       tf.keras.metrics.TopKCategoricalAccuracy(k=5,name="top5")])
    return m

model = build_model()
model.summary()

# ==== 6. Train ====
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau
ckpt = ModelCheckpoint("/content/drive/MyDrive/caro_cnn_best.h5", monitor="val_top3",mode="max", save_best_only=True, verbose=1)
es   = EarlyStopping(monitor="val_top3", mode="max", patience=5, restore_best_weights=True)
rlr  = ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=2, verbose=1)

history = model.fit(
    train_gen, validation_data=val_gen,
    steps_per_epoch=1000, validation_steps=200,
    epochs=40, callbacks=[ckpt, es, rlr]
)

# ==== 7. Save model ====
model.save("/content/drive/MyDrive/caro_cnn_final.h5")

# ==== 8. Test nhanh ====
board = np.zeros((15,15), dtype=np.int8)
def ai_pick_move(board, current_player, model):
    ch = make_channels(board, current_player)
    probs = model.predict(ch[None,...], verbose=0)[0]
    occupied = (board.reshape(-1)!=0)
    probs[occupied] = 0.0
    idx = np.argmax(probs)
    return divmod(idx, BOARD_N)

print("AI chọn:", ai_pick_move(board,1,model))