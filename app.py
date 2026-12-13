import time
import gradio as gr
import pandas as pd

class Box:
  def __init__(self, label, weight, fragile, priority):
    self.label = label
    self.weight = weight
    self.fragile = fragile
    self.priority = priority

# Calculates the score of boxes (higher score = top of list)
def score(Box):
  if Box.fragile:
    fragile = 15
  else:
    fragile = 0
  score = (Box.priority*10) + fragile - (Box.weight* 0.5)
  return score

# Splits boxes
def merge_sort(boxes, start=0, moves=None):
    if moves is None:
        moves = [] # new list to record placements

    if len(boxes) <= 1: # Base case if list consists of 0 or 1 box
        return boxes, moves

    mid = len(boxes) // 2
    left, _ = merge_sort(boxes[:mid], start, moves)
    right, _ = merge_sort(boxes[mid:], start + mid, moves)
    merged = merge(left, right, start, moves)
    return merged, moves

# Combines two sorted lists
def merge(left, right, start, moves):
  out = []
  i = 0
  j = 0
  slot = start

  # Compare front items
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

  # Take out remaining items from left
  while i < len(left):
    item = left[i]
    moves.append((item.label, slot))
    out.append(item)
    i = i + 1
    slot = slot + 1

  # Take out remaining items from right
  while j < len(right):
    item = right[j]
    moves.append((item.label, slot))
    out.append(item)
    j = j + 1
    slot = slot + 1

  return out

# Turns valid rows into Box objects
def get_boxes(df):
  if df is None or len(df) == 0: # If df has 0 rows, return an empty list
    return []

  boxes = []
  for _, row in df.iterrows(): # Loops over dataframe rows
    label = str(row.get("Label", "")).strip()
    if label == "" or label.lower() == "nan": # If weight or priority is missing
      continue # Skip the row

    raw_weight = row.get("Weight")
    raw_priority = row.get("Priority")
    if pd.isna(raw_weight) or pd.isna(raw_priority):
      continue

    try: # Make sure wrong data types are caught
      weight = float(raw_weight)
      priority = int(float(raw_priority))
    except (ValueError, TypeError):
      continue

    fragile = row.get("Fragile", False)
    
    boxes.append(Box(label, weight, fragile, priority))

  return boxes

sorted_columns = ["Rank", "Label", "Score", "Priority", "Fragile", "Weight"]

# Converts box objects into pandas Dataframe
def build_table_df(box_list):
  rows = []
  rank = 1
  for b in box_list:
    rows.append({
        "Rank": rank,
        "Label": b.label,
        "Weight": b.weight,
        "Fragile": b.fragile,
        "Priority": b.priority,
        "Score": round(score(b), 1),
    })
    rank = rank + 1
  return pd.DataFrame(rows, columns=sorted_columns)

# Builds a frame of where the boxes are after applying active moves
def build_step_boxes(all_boxes, active_moves):
  by_label = {}
  for b in all_boxes:
    by_label[b.label] = b

  slots = [None] * len(all_boxes)
  placed_labels = [] # tracks which labels have been placed

  for moved_label, slot in active_moves:
    # Only place if slot is valid within list bounds and moved label exists
    if slot >= 0 and slot < len(slots) and moved_label in by_label:
      slots[slot] = by_label[moved_label]
      if moved_label not in placed_labels: # Check to avoid adding the same label more than once
        placed_labels.append(moved_label)

  leftovers = [] # Boxes not in a move slot yet
  for b in all_boxes:
    if b.label not in placed_labels: # Add leftovers
      leftovers.append(b)

  leftover_idx = 0
  view = []
  for item in slots: # If a box was not placed in slot, fill from leftovers
    if item is not None:
      view.append(item)
    else:
      view.append(leftovers[leftover_idx])
      leftover_idx = leftover_idx + 1

  return view

# Generator function
def sort_boxes(df):
  boxes = get_boxes(df)
  empty_result = pd.DataFrame(columns=sorted_columns)

  if len(boxes) == 0: # If there are no boxes, end early
    yield empty_result, "No valid boxes to sort."
    return

  yield build_table_df(boxes), "Sorting..." # Send initial table
  time.sleep(1)

  ordered, move_log = merge_sort(boxes)

  idx = 0
  for moved_label, slot in move_log: # Change frame for each move
    current_view = build_step_boxes(boxes, move_log[: idx + 1])
    yield build_table_df(current_view), f"Moving {moved_label}"
    time.sleep(1)
    idx = idx + 1

  yield build_table_df(ordered), "Finished sorting"

# Default beginning row
empty_input_df = pd.DataFrame({
    "Label": ["Box"],
    "Weight": [0.0],
    "Fragile": [False],
    "Priority": [1],
})

with gr.Blocks() as demo:
  gr.Markdown("## Move-In Packing Priority")
  gr.Markdown(
    "Score rule: `(Priority * 10) + (15 if Fragile) - (Weight * 0.5)`. Incomplete or invalid rows are skipped."
)

  table = gr.Dataframe( # Input table
      value=empty_input_df,
      datatype=["str", "number", "bool", "number"],
      interactive=True,
      row_count=(1, "dynamic"),
      column_count=(4, "fixed"),
  )

  sort_btn = gr.Button("Sort") # Sort button
  status_text = gr.Markdown("") # Text that updates
  sorted_table = gr.Dataframe( # Sorted table
      headers=sorted_columns,
      datatype=["number", "str", "number", "bool", "number", "number"],
      interactive=False,
      label="Sorted Packing List",
  )

  # Clicking the button takes table as input and updates outputs
  sort_btn.click(fn=sort_boxes, inputs=table, outputs=[sorted_table, status_text])

if __name__ == "__main__":
  demo.launch(server_name="0.0.0.0", server_port=10000)
