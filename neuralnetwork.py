import json
import math
import os
import random
import tkinter as tk

WEIGHTS_FILE = "model_9x9_weights.json"


# ==============================================================================
# 1. MODULAR DEEP LEARNING BUILDING BLOCKS (PURE PYTHON)
# ==============================================================================
class Module:

  def forward(self, x):
    raise NotImplementedError

  def backward(self, grad_output):
    raise NotImplementedError

  def parameters(self):
    """Returns list of (param_ref, grad_ref) tuples for optimizer updates."""
    return []


class Linear(Module):
  """Fully connected layer: y = W * x + b (stored as row-major [out_dim][in_dim])."""

  def __init__(self, in_features, out_features):
    self.in_features = in_features
    self.out_features = out_features

    # He initialization for ReLU stability
    scale = math.sqrt(2.0 / in_features)
    self.weight = [
        [random.uniform(-1.0, 1.0) * scale for _ in range(in_features)]
        for _ in range(out_features)
    ]
    self.bias = [0.0 for _ in range(out_features)]

    self.grad_weight = [
        [0.0 for _ in range(in_features)] for _ in range(out_features)
    ]
    self.grad_bias = [0.0 for _ in range(out_features)]

    self.last_input = None

  def forward(self, x):
    self.last_input = x
    out = []
    for o in range(self.out_features):
      total = self.bias[o]
      w_row = self.weight[o]
      for i in range(self.in_features):
        total += w_row[i] * x[i]
      out.append(total)
    return out

  def backward(self, grad_output):
    """
        Given dL/dout (grad_output, length out_features):
        - Accumulates dL/dW and dL/db
        - Returns dL/dx (length in_features)
        """
    grad_input = [0.0 for _ in range(self.in_features)]
    x = self.last_input

    for o in range(self.out_features):
      g_out = grad_output[o]
      self.grad_bias[o] += g_out
      w_row = self.weight[o]
      gw_row = self.grad_weight[o]
      for i in range(self.in_features):
        gw_row[i] += g_out * x[i]
        grad_input[i] += g_out * w_row[i]

    return grad_input

  def parameters(self):
    params = []
    for o in range(self.out_features):
      params.append((self.bias, self.grad_bias, o, None))
      for i in range(self.in_features):
        params.append((self.weight, self.grad_weight, o, i))
    return params


class ReLU(Module):
  """Activation layer: f(z) = z if z > 0 else 0."""

  def __init__(self):
    self.last_mask = None

  def forward(self, z):
    self.last_mask = [1.0 if val > 0.0 else 0.0 for val in z]
    return [val if val > 0.0 else 0.0 for val in z]

  def backward(self, grad_output):
    return [
        grad_output[i] * self.last_mask[i] for i in range(len(grad_output))
    ]


class Sequential(Module):
  """Chains modules in sequence and runs forward/backward across all of them."""

  def __init__(self, layers):
    self.layers = layers

  def forward(self, x):
    out = x
    for layer in self.layers:
      out = layer.forward(out)
    return out

  def backward(self, grad_output):
    grad = grad_output
    for layer in reversed(self.layers):
      grad = layer.backward(grad)
    return grad

  def all_layers(self):
    return self.layers


class SoftmaxCrossEntropyLoss:
  """Computes probabilities via stable Softmax and Cross-Entropy loss + gradient."""

  def __init__(self):
    self.last_probs = None
    self.last_target = None

  @staticmethod
  def softmax(logits):
    max_val = max(logits)
    exps = [math.exp(v - max_val) for v in logits]
    denom = sum(exps)
    return [e / denom for e in exps]

  def forward(self, logits, target_index):
    probs = self.softmax(logits)
    self.last_probs = probs
    self.last_target = target_index
    safe_prob = max(probs[target_index], 1e-12)
    loss = -math.log(safe_prob)
    return loss, probs

  def backward(self):
    """Exact gradient dL/d(logits) = probs - one_hot(target)."""
    grad_logits = list(self.last_probs)
    grad_logits[self.last_target] -= 1.0
    return grad_logits


class SGD:
  """Stochastic Gradient Descent optimizer with zero_grad and step."""

  def __init__(self, layers, lr=0.08):
    self.layers = layers
    self.lr = lr

  def zero_grad(self):
    for layer in self.layers:
      if isinstance(layer, Linear):
        for o in range(layer.out_features):
          layer.grad_bias[o] = 0.0
          for i in range(layer.in_features):
            layer.grad_weight[o][i] = 0.0

  def step(self):
    for layer in self.layers:
      if isinstance(layer, Linear):
        for o in range(layer.out_features):
          layer.bias[o] -= self.lr * layer.grad_bias[o]
          for i in range(layer.in_features):
            layer.weight[o][i] -= self.lr * layer.grad_weight[o][i]


# ==============================================================================
# 2. INTERACTIVE 9x9 TRAINER WITH USER FEEDBACK & MEMORY REPLAY
# ==============================================================================
class InteractiveLearner:

  def __init__(self, lr=0.08):
    random.seed()
    self.model = Sequential(
        [Linear(81, 24), ReLU(), Linear(24, 12), ReLU(), Linear(12, 5)]
    )
    self.criterion = SoftmaxCrossEntropyLoss()
    self.optimizer = SGD(self.model.all_layers(), lr=lr)

    # Stores user-taught examples: list of (grid_list, label_int)
    self.memory = []
    self.feedback_count = 0
    self.last_loss = None

  def predict_probs(self, grid):
    logits = self.model.forward(grid)
    return self.criterion.softmax(logits)

  def _train_single(self, grid, target_digit, epochs=12):
    total_loss = 0.0
    for _ in range(epochs):
      self.optimizer.zero_grad()
      logits = self.model.forward(grid)
      loss, _ = self.criterion.forward(logits, target_digit)
      grad_logits = self.criterion.backward()
      self.model.backward(grad_logits)
      self.optimizer.step()
      total_loss += loss
    return total_loss / epochs

  def teach(self, grid, true_digit):
    """Learns from a user-labeled sample + replays past examples to prevent forgetting."""
    sample_copy = list(grid)
    self.memory.append((sample_copy, true_digit))
    self.feedback_count += 1

    # Train directly on the new drawing
    loss = self._train_single(sample_copy, true_digit, epochs=15)

    # Replay up to 8 random past examples so earlier digits stay sharp
    if len(self.memory) > 1:
      replay_samples = random.sample(
          self.memory[:-1], k=min(8, len(self.memory) - 1)
      )
      for past_grid, past_digit in replay_samples:
        self._train_single(past_grid, past_digit, epochs=5)

    self.last_loss = loss
    return loss

  def reset(self):
    self.__init__(lr=self.optimizer.lr)

  def save_weights(self, filepath=WEIGHTS_FILE):
    linear_layers = [
        layer for layer in self.model.all_layers() if isinstance(layer, Linear)
    ]
    payload = {
        "feedback_count": self.feedback_count,
        "memory": self.memory,
        "layers": [
            {"weight": lyr.weight, "bias": lyr.bias} for lyr in linear_layers
        ],
    }
    with open(filepath, "w", encoding="utf-8") as f:
      json.dump(payload, f)

  def load_weights(self, filepath=WEIGHTS_FILE):
    if not os.path.exists(filepath):
      return False
    with open(filepath, "r", encoding="utf-8") as f:
      payload = json.load(f)

    linear_layers = [
        layer for layer in self.model.all_layers() if isinstance(layer, Linear)
    ]
    saved_layers = payload.get("layers", [])
    if len(saved_layers) != len(linear_layers):
      return False

    for lyr, saved in zip(linear_layers, saved_layers):
      lyr.weight = saved["weight"]
      lyr.bias = saved["bias"]

    self.memory = [
        (item[0], int(item[1])) for item in payload.get("memory", [])
    ]
    self.feedback_count = int(payload.get("feedback_count", len(self.memory)))
    return True


# ==============================================================================
# 3. DESKTOP GUI FOR LIVE PREDICTION & USER GRADING
# ==============================================================================
class InteractiveGridApp:

  def __init__(self, root):
    self.root = root
    self.root.title("Interactive 9x9 Self-Teaching Neural Network (Digits 0–4)")
    self.root.configure(bg="#111827")

    self.learner = InteractiveLearner(lr=0.08)
    loaded = self.learner.load_weights()

    self.grid = [0.0] * 81
    self.current_guess = None

    container = tk.Frame(root, bg="#111827", padx=20, pady=20)
    container.pack()

    left = tk.Frame(container, bg="#111827")
    left.grid(row=0, column=0, padx=(0, 24), sticky="n")

    right = tk.Frame(container, bg="#111827")
    right.grid(row=0, column=1, sticky="n")

    # --- 9x9 Drawing Canvas ---
    tk.Label(
        left,
        text="1. Draw a Digit (0–4) on the 9×9 Grid",
        fg="#f9fafb",
        bg="#111827",
        font=("Segoe UI", 12, "bold"),
    ).pack(anchor="w")

    tk.Label(
        left,
        text="Left-drag: draw  |  Right-drag: erase",
        fg="#9ca3af",
        bg="#111827",
        font=("Segoe UI", 9),
    ).pack(anchor="w", pady=(2, 8))

    self.cell_size = 40
    size_px = self.cell_size * 9
    self.canvas = tk.Canvas(
        left,
        width=size_px,
        height=size_px,
        bg="#1f2937",
        highlightthickness=2,
        highlightbackground="#374151",
    )
    self.canvas.pack()

    self.rects = []
    for r in range(9):
      for c in range(9):
        x1, y1 = c * self.cell_size, r * self.cell_size
        x2, y2 = x1 + self.cell_size, y1 + self.cell_size
        rect = self.canvas.create_rectangle(
            x1, y1, x2, y2, fill="#1f2937", outline="#374151"
        )
        self.rects.append(rect)

    self.canvas.bind("<Button-1>", lambda e: self.paint(e, 1.0))
    self.canvas.bind("<B1-Motion>", lambda e: self.paint(e, 1.0))
    self.canvas.bind("<Button-3>", lambda e: self.paint(e, 0.0))
    self.canvas.bind("<B3-Motion>", lambda e: self.paint(e, 0.0))

    # Canvas actions
    row_btn = tk.Frame(left, bg="#111827")
    row_btn.pack(fill="x", pady=(10, 0))

    tk.Button(
        row_btn,
        text="Clear Grid",
        command=self.clear_grid,
        bg="#374151",
        fg="#f9fafb",
        relief="flat",
        padx=10,
        pady=5,
    ).pack(side="left")

    tk.Button(
        row_btn,
        text="Save Model",
        command=self.save_model,
        bg="#1d4ed8",
        fg="#ffffff",
        relief="flat",
        padx=10,
        pady=5,
    ).pack(side="left", padx=6)

    tk.Button(
        row_btn,
        text="Reset Fresh",
        command=self.reset_model,
        bg="#7f1d1d",
        fg="#ffffff",
        relief="flat",
        padx=10,
        pady=5,
    ).pack(side="left")

    # --- Right Panel: Guess + User Feedback Controls ---
    self.guess_label = tk.Label(
        right,
        text="Model Guess: Draw something",
        fg="#38bdf8",
        bg="#111827",
        font=("Segoe UI", 15, "bold"),
    )
    self.guess_label.pack(anchor="w")

    init_msg = (
        f"Loaded saved weights ({self.learner.feedback_count} lessons)"
        if loaded
        else "Fresh untrained weights (0 lessons)"
    )
    self.stats_label = tk.Label(
        right,
        text=init_msg,
        fg="#9ca3af",
        bg="#111827",
        font=("Segoe UI", 9),
    )
    self.stats_label.pack(anchor="w", pady=(2, 12))

    # Step 2: Tell model if right or wrong
    tk.Label(
        right,
        text="2. Tell the Model If It Was Right or Wrong",
        fg="#f9fafb",
        bg="#111827",
        font=("Segoe UI", 11, "bold"),
    ).pack(anchor="w", pady=(0, 6))

    self.btn_right = tk.Button(
        right,
        text="Yes, Right! (Reinforce Guess)",
        command=self.mark_right,
        bg="#15803d",
        fg="#ffffff",
        relief="flat",
        padx=12,
        pady=6,
    )
    self.btn_right.pack(anchor="w", pady=(0, 8))

    wrong_box = tk.Frame(right, bg="#1f2937", padx=10, pady=8)
    wrong_box.pack(anchor="w", fill="x")

    tk.Label(
        wrong_box,
        text="Wrong — True digit is:",
        fg="#fca5a5",
        bg="#1f2937",
        font=("Segoe UI", 9, "bold"),
    ).pack(side="left")

    self.true_digit_var = tk.IntVar(value=0)
    self.digit_menu = tk.OptionMenu(wrong_box, self.true_digit_var, 0, 1, 2, 3, 4)
    self.digit_menu.config(
        bg="#374151",
        fg="#ffffff",
        highlightthickness=0,
        relief="flat",
        width=3,
    )
    self.digit_menu.pack(side="left", padx=6)

    self.btn_wrong = tk.Button(
        wrong_box,
        text="Teach True Digit",
        command=self.mark_wrong,
        bg="#b91c1c",
        fg="#ffffff",
        relief="flat",
        padx=10,
        pady=4,
    )
    self.btn_wrong.pack(side="left")

    self.feedback_msg = tk.Label(
        right,
        text="",
        fg="#fde047",
        bg="#111827",
        font=("Segoe UI", 9),
    )
    self.feedback_msg.pack(anchor="w", pady=(6, 12))

    # Probability bars
    tk.Label(
        right,
        text="Softmax Probabilities (0–4)",
        fg="#e5e7eb",
        bg="#111827",
        font=("Segoe UI", 10, "bold"),
    ).pack(anchor="w", pady=(0, 4))

    self.bars = []
    self.pct_labels = []
    for d in range(5):
      row = tk.Frame(right, bg="#111827")
      row.pack(fill="x", pady=2)

      tk.Label(
          row,
          text=f"Digit {d}:",
          fg="#d1d5db",
          bg="#111827",
          width=7,
          anchor="w",
          font=("Consolas", 10),
      ).pack(side="left")

      c_bar = tk.Canvas(
          row, width=170, height=16, bg="#1f2937", highlightthickness=0
      )
      c_bar.pack(side="left", padx=(4, 8))
      rect = c_bar.create_rectangle(0, 0, 0, 16, fill="#38bdf8", outline="")

      lbl = tk.Label(
          row,
          text="0.0%",
          fg="#e5e7eb",
          bg="#111827",
          width=6,
          anchor="e",
          font=("Consolas", 10),
      )
      lbl.pack(side="left")

      self.bars.append((c_bar, rect))
      self.pct_labels.append(lbl)

    self.update_display()

  def paint(self, event, val):
    col = event.x // self.cell_size
    row = event.y // self.cell_size
    if 0 <= row < 9 and 0 <= col < 9:
      idx = row * 9 + col
      if self.grid[idx] != val:
        self.grid[idx] = val
        self.update_display()

  def clear_grid(self):
    self.grid = [0.0] * 81
    self.feedback_msg.config(text="")
    self.update_display()

  def mark_right(self):
    if sum(self.grid) == 0 or self.current_guess is None:
      self.feedback_msg.config(text="Draw a digit first before grading.")
      return
    loss = self.learner.teach(self.grid, self.current_guess)
    self.feedback_msg.config(
        text=f"Reinforced as digit {self.current_guess} (loss: {loss:.4f})"
    )
    self.update_display()

  def mark_wrong(self):
    if sum(self.grid) == 0:
      self.feedback_msg.config(text="Draw a digit first before teaching.")
      return
    actual = self.true_digit_var.get()
    loss = self.learner.teach(self.grid, actual)
    self.feedback_msg.config(
        text=f"Corrected to digit {actual} (loss: {loss:.4f})"
    )
    self.update_display()

  def save_model(self):
    self.learner.save_weights()
    self.feedback_msg.config(text=f"Saved weights to {WEIGHTS_FILE}")

  def reset_model(self):
    self.learner.reset()
    self.grid = [0.0] * 81
    self.feedback_msg.config(text="Reset to fresh random weights.")
    self.update_display()

  def update_display(self):
    for i, val in enumerate(self.grid):
      fill = "#38bdf8" if val > 0.5 else "#1f2937"
      self.canvas.itemconfig(self.rects[i], fill=fill)

    active = int(sum(self.grid))
    probs = self.learner.predict_probs(self.grid)

    if active == 0:
      self.current_guess = None
      self.guess_label.config(text="Model Guess: Draw something", fg="#9ca3af")
    else:
      best = max(range(5), key=lambda d: probs[d])
      self.current_guess = best
      self.true_digit_var.set(best)  # Pre-select guess as convenient starting point
      self.guess_label.config(
          text=f"Model Guess: {best}  ({probs[best] * 100:.1f}%)", fg="#38bdf8"
      )

    for d in range(5):
      c_bar, rect = self.bars[d]
      w = int(probs[d] * 170)
      color = (
          "#22c55e"
          if (active > 0 and d == self.current_guess)
          else "#38bdf8"
      )
      c_bar.coords(rect, 0, 0, w, 16)
      c_bar.itemconfig(rect, fill=color)
      self.pct_labels[d].config(text=f"{probs[d] * 100:5.1f}%")

    loss_str = (
        f" | Last Loss: {self.learner.last_loss:.4f}"
        if self.learner.last_loss is not None
        else ""
    )
    self.stats_label.config(
        text=(
            f"Lessons: {self.learner.feedback_count} | Saved samples:"
            f" {len(self.learner.memory)}{loss_str}"
        )
    )


if __name__ == "__main__":
  root = tk.Tk()
  app = InteractiveGridApp(root)
  root.mainloop()
  ##nararouter    :sk-nry-NligZ0ePhF8VGIIz9qy-0GY6XS8cppwYdK82_7Uny1Y
  ##ollama  : f675960e2f884572a7f0bdd643fdce8e.GbRVSc9T6dZ3KEfehLODtB0p