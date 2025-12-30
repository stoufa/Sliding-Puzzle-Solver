# 🚀 Constrained Solver Webapp - Quick Start

## Get Started in 30 Seconds!

### 1. Start the Server

```bash
cd sliding_puzzle_solver/webapp
python3 app.py
```

You should see:
```
 * Running on http://0.0.0.0:5000
```

### 2. Open Your Browser

Navigate to: **http://localhost:5000**

### 3. Use the Interface

**Visual Guide:**
```
Step 1: Click a piece (e.g., "8")
   → Piece glows yellow

Step 2: Click target position
   → Position turns green

Step 3: (Optional) Check frozen pieces
   → Checked pieces turn gray

Step 4: Click "🚀 Solve"
   → Solution appears in seconds!

Step 5: Click "▶️ Play"
   → Watch the animation!
```

---

## Example Session

**Goal**: Move piece "8" to the middle

1. **Click the "8" tile**
   - Bottom-right piece
   - Glows yellow

2. **Click the middle tile** (position 1,1)
   - Center of the grid
   - Turns green

3. **Click "🚀 Solve"**
   - Wait ~20ms
   - Solution appears!

4. **Result**:
   ```
   ✅ Solution Found!
   Moves: 4
   States: 8
   Time: 22ms
   ```

5. **Click "▶️ Play"**
   - Piece moves: Right → Up → Left → Down
   - Now at target!

---

## Features at a Glance

| Feature | How To Use |
|---------|------------|
| **Select piece** | Click any numbered tile |
| **Set target** | Click any position after selecting piece |
| **Freeze pieces** | Check boxes on the right panel |
| **Solve** | Click "🚀 Solve" button |
| **Animate** | Click "▶️ Play" after solving |
| **Step through** | Use ⏮️ Prev / ⏭️ Next buttons |
| **Reset** | Click "🔄 Reset" to start over |
| **Clear all** | Click "❌ Clear All" to reset puzzle |

---

## Color Code

- 🟣 **Purple** = Normal piece (can move)
- 🟡 **Yellow glow** = Selected piece
- 🟢 **Green** = Target position
- ⚫ **Gray dimmed** = Frozen piece (won't move)

---

## Common Tasks

### Move a Piece Without Constraints

1. Click piece
2. Click target
3. Solve
4. Done!

### Move a Piece With Frozen Pieces

1. Click piece
2. Click target
3. Check boxes to freeze pieces
4. Solve
5. Watch solution avoid frozen pieces!

### See Step-by-Step Solution

1. After solving, use the slider
2. Or click Prev/Next buttons
3. Or click Play for auto-animation

---

## Troubleshooting

**"No solution found"**
- Too many frozen pieces blocking the path
- Try unchecking some frozen pieces

**Nothing happens when clicking Solve**
- Make sure you selected a piece (yellow glow)
- Make sure you set a target (green position)

**Server won't start**
```bash
pip install flask
```

---

## What You Can Learn

This webapp demonstrates:
- **Constrained search** algorithms
- **State space reduction** via frozen pieces
- **A* pathfinding** with heuristics
- **Interactive visualization** of AI algorithms

Perfect for:
- 🎓 Teaching AI concepts
- 🧪 Experimenting with constraints
- 📊 Understanding search efficiency
- 🎮 Just having fun!

---

## Performance

- **Typical solve time**: 10-20ms
- **States explored**: 8-50 (vs 1000+ for full solving!)
- **Animation speed**: 500ms per step (adjustable)

---

## Access

**Local**: http://localhost:5000  
**Network**: http://YOUR_IP:5000

---

**Need help?** Check `README_WEBAPP.md` for full documentation!

**Want CLI version?** See `../solve_constrained_piece.py`

---

Enjoy exploring constrained piece movement! 🎯

