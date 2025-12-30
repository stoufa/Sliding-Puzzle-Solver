# 🎨 Sliding Puzzle Solver - Modern Web UI

A beautiful, modern, and interactive web interface for solving sliding puzzles using the IDA* algorithm with real-time progress feedback.

## ✨ What's New - Modern UI Update

This version features a complete redesign with:

### 🎨 Modern & Colorful Design
- **Gradient backgrounds** with vibrant purple/blue theme
- **Animated tiles** with smooth transitions and hover effects
- **Responsive layout** that works on all screen sizes
- **Professional styling** with shadows, rounded corners, and modern fonts

### 🔄 Real-Time Progress Updates
- **Live console output** displayed in the browser as the solver runs
- **Progress log** showing:
  - Board size and solvability check
  - Initial heuristic value
  - IDA* iteration progress
  - Nodes explored count
  - Solution statistics
- **Loading animations** with spinner and disabled buttons during solving
- **Server-Sent Events (SSE)** for instant progress updates

### 🎮 Interactive Solution Viewer
- **Play/Pause animation** to automatically step through the solution
- **Speed control** (Slow, Normal, Fast, Very Fast)
- **Navigation controls**: First, Previous, Next, Last
- **Keyboard shortcuts**: 
  - Arrow keys (←/→) for navigation
  - Spacebar for play/pause
- **Colorful puzzle tiles** with gradient backgrounds
- **Statistics cards** showing total moves, states, and download link

## 🚀 Quick Start

1. **Install Flask** (if not already installed):
   ```bash
   pip install flask
   ```

2. **Start the server**:
   ```bash
   cd webapp
   python3 app.py
   ```

3. **Open your browser**:
   ```
   http://localhost:5000
   ```

## 📖 How to Use

### Input Your Puzzle

**Option 1: Manual Entry**
- Paste your puzzle into the text area
- Use spaces or tabs between tiles
- Use `.` for the empty tile
- One row per line

Example:
```
1 2 3
4 5 6
7 8 .
```

**Option 2: File Upload**
- Click "Choose File" and upload a `.txt` file
- Use `generate_sliding_puzzle_board.py` to create puzzle files

### Solve & Watch Progress

1. Click **🚀 Solve Puzzle**
2. The solve button becomes disabled with a spinner
3. Watch **real-time progress** in the log:
   - 📐 Board size detection
   - 🔍 Solvability check
   - 🎯 Initial heuristic calculation
   - 🔄 Iteration-by-iteration updates
   - 🔢 Nodes explored counter
   - ✨ Completion statistics

### View the Solution

Once solved, you'll see:
- **🎉 Success message** with animation
- **Statistics cards** showing:
  - 📊 Total moves
  - 🔢 Total states
  - 💾 Download link
- **Interactive board viewer** with:
  - ⏮️ First / ⬅️ Prev / ▶️ Play / ➡️ Next / ⏭️ Last buttons
  - Speed control slider
  - Current step indicator
  - Colorful animated tiles

## 🎯 Features Comparison

| Feature | Before (90s style) | After (Modern UI) |
|---------|-------------------|-------------------|
| Background | Plain white | Gradient purple/blue |
| Styling | Basic borders | Shadows, gradients, animations |
| Progress | None (looked stuck) | Real-time console output |
| Controls | Prev/Next only | Play, pause, speed control, keyboard |
| Animations | None | Smooth transitions |
| Updates | Redirect only | Live SSE streaming |
| Feedback | Minimal | Verbose with emojis |

## 🔧 Technical Details

### Architecture
- **Backend**: Flask with threaded mode
- **Real-time Updates**: Server-Sent Events (SSE)
- **Frontend**: Vanilla JavaScript + Modern CSS3
- **Algorithm**: IDA* with linear conflict heuristic

### Real-Time Progress System
The app uses Server-Sent Events to stream progress from the solver:
1. Form submission triggers solver in main thread
2. Progress messages queued during solving
3. SSE endpoint streams messages to browser
4. JavaScript updates the progress log in real-time

### Files Structure
```
webapp/
├── app.py                    # Flask backend with SSE
├── requirements.txt          # Python dependencies
├── static/
│   └── style.css            # Modern styling with gradients
└── templates/
    ├── index.html           # Input form with progress display
    └── solution.html        # Interactive solution viewer
```

## 🎨 Color Scheme

- **Primary**: Purple gradient (#667eea → #764ba2)
- **Success**: Green gradient (#56ab2f → #a8e063)
- **Error**: Red (#c33) on light pink background
- **Terminal**: Dark gray (#2d3748) with green text (#00ff00)
- **Tiles**: Purple gradient with white text
- **Empty Tile**: Light gray with inset shadow

## ⚡ Performance Notes

- **3x3 puzzles**: Usually solve in < 1 second
- **4x4 puzzles**: Can take several seconds to minutes
- **Larger puzzles**: May require increased timeout
- Progress updates every 1000 nodes explored
- Solver runs in main thread with SSE for progress

## 🐛 Troubleshooting

### Progress not showing?
- Check browser console for errors
- Ensure JavaScript is enabled
- Try refreshing the page

### Solver seems stuck?
- Look at the progress log - it updates in real-time
- Large puzzles take time (4x4 can take minutes)
- Increase timeout if needed

### Styles not loading?
- Clear browser cache
- Check that `static/style.css` exists
- Verify Flask is serving static files

## 📱 Browser Compatibility

Works on all modern browsers:
- ✅ Chrome/Edge (recommended)
- ✅ Firefox
- ✅ Safari
- ✅ Opera

Requires JavaScript and Server-Sent Events support.

## 🔒 Security Notes

This is a development app. For production:
- Use gunicorn or similar WSGI server
- Add rate limiting
- Implement user authentication if needed
- Validate all inputs thoroughly
- Set appropriate timeout limits

## 📝 Testing

See `TEST_PLAN.md` for comprehensive test scenarios including:
- Manual input validation
- File upload testing
- Solvability checking
- Timeout handling
- Download verification

## 🙏 Credits

Modern UI features:
- CSS3 gradients and animations
- Server-Sent Events for real-time updates
- Interactive JavaScript controls
- Responsive design principles
- Emoji-enhanced UX

Original solver algorithm: IDA* with linear conflict heuristic

