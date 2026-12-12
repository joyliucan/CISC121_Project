import time
import gradio as gr
import pandas as pd

class Box:
  def __init__(self, label, weight, fragile, priority):
    self.label = label
    self.weight = weight
    self.fragile = fragile
    self.priority = priority

def score(Box):
  if Box.fragile:
    fragile = 15
  else:
    fragile = 0
  score = (Box.priority*10) + fragile - (Box.weight* 0.5)
  return score

def merge_sort(boxes, start=0, moves=None):
    if moves is None:
        moves = []

    if len(boxes) <= 1:
        return boxes, moves

    mid = len(boxes) // 2
    left, _ = merge_sort(boxes[:mid], start, moves)
    right, _ = merge_sort(boxes[mid:], start + mid, moves)
    merged = merge(left, right, start, moves)
    return merged, moves

def merge(left, right, start, moves):
  out = []
  i = 0
  j = 0
  slot = start

  while i < len(left) and j < len(right):
    if score(left[i]) >= score(right[j]):
      item = left[i]
      i = i + 1
    else:
      item = right[j]
      j = j + 1
    moves.append((item.label, slot))
    out.append(item)
    slot = slot + 1

  while i < len(left):
    item = left[i]
    moves.append((item.label, slot))
    out.append(item)
    i = i + 1
    slot = slot + 1

  while j < len(right):
    item = right[j]
    moves.append((item.label, slot))
    out.append(item)
    j = j + 1
    slot = slot + 1

  return out

def get_boxes(df):
  if df is None or len(df) == 0:
    return []

  boxes = []
  for idx, row in df.iterrows():
    label = str(row.get("Label", "")).strip()
    if label == "" or label.lower() == "nan":
      continue

    raw_weight = row.get("Weight")
    raw_priority = row.get("Priority")
    if raw_weight is None or raw_priority is None or pd.isna(raw_weight) or pd.isna(raw_priority):
      continue

    try:
      weight = float(raw_weight)
      priority = int(float(raw_priority))
    except (ValueError, TypeError):
      continue

    fragile_val = row.get("Fragile", False)
    if isinstance(fragile_val, bool):
      fragile = fragile_val
    else:
      fragile = str(fragile_val).strip().lower() in {"true", "1", "yes"}

    boxes.append(Box(label, weight, fragile, priority))

  return boxes


sorted_columns = ["Rank", "Label", "Score", "Priority", "Fragile", "Weight"]


def build_table_df(box_list):
  rows = []
  for rank, b in enumerate(box_list, start=1):
    rows.append({
        "Rank": rank,
        "Label": b.label,
        "Score": round(score(b), 1),
        "Priority": b.priority,
        "Fragile": b.fragile,
        "Weight": b.weight,
    })
  return pd.DataFrame(rows, columns=sorted_columns)


def build_step_boxes(all_boxes, active_moves):
  by_label = {}
  for b in all_boxes:
    by_label[b.label] = b

  slots = [None] * len(all_boxes)
  placed_labels = set()

  for moved_label, slot in active_moves:
    if 0 <= slot < len(slots) and moved_label in by_label:
      slots[slot] = by_label[moved_label]
      placed_labels.add(moved_label)

  leftovers = [b for b in all_boxes if b.label not in placed_labels]
  leftover_idx = 0
  view = []
  for item in slots:
    if item is not None:
      view.append(item)
    else:
      view.append(leftovers[leftover_idx])
      leftover_idx = leftover_idx + 1

  return view


def sort_boxes(df):
  boxes = get_boxes(df)
  empty_result = pd.DataFrame(columns=sorted_columns)

  if not boxes:
    yield empty_result, "No valid boxes to sort."
    return

  yield build_table_df(boxes), "Sorting..."
  time.sleep(0.4)

  ordered, move_log = merge_sort(boxes)

  for idx, (moved_label, slot) in enumerate(move_log):
    current_view = build_step_boxes(boxes, move_log[: idx + 1])
    yield build_table_df(current_view), f"Sorting... moving {moved_label}"
    time.sleep(1)

  yield build_table_df(ordered), "Sorted"


empty_input_df = pd.DataFrame({
    "Label": [""],
    "Weight": [0.0],
    "Fragile": [False],
    "Priority": [1],
})

with gr.Blocks() as demo:
  gr.Markdown("### Move-In Packing Priority")

  table = gr.Dataframe(
      value=empty_input_df,
      datatype=["str", "number", "bool", "number"],
      interactive=True,
      row_count=(1, "dynamic"),
      column_count=(4, "fixed"),
  )

  sort_btn = gr.Button("Sort")
  status_text = gr.Markdown("")
  sorted_table = gr.Dataframe(
      headers=sorted_columns,
      datatype=["number", "str", "number", "number", "bool", "number"],
      interactive=False,
      label="Sorted Packing List",
  )

  sort_btn.click(fn=sort_boxes, inputs=table, outputs=[sorted_table, status_text])

import os

if __name__ == "__main__":
  port = int(os.environ.get("PORT", 10000))
  demo.launch(server_name="0.0.0.0", server_port=port)
