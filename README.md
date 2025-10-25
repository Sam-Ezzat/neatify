# 🧠 Neatify - AI Folder Organizer

An intelligent web application that automatically scans your storage drives, analyzes folders and files, and recommends smart organization strategies using AI-powered similarity detection with a modern responsive web interface.

## 🚀 Features

### Core Features ✅
- **Smart Directory Scanning**: Recursively scan directories with configurable depth and filters
- **Fuzzy Matching**: Advanced name similarity using multiple algorithms
- **Intelligent Clustering**: Groups similar items using K-means, DBSCAN, and hierarchical clustering
- **Command-line Interface**: Professional CLI with progress tracking

### AI Enhancements ✅ 🤖
- **Semantic Similarity**: Uses sentence transformers for deep content understanding
- **GPT-Powered Naming**: Intelligent folder name suggestions using OpenAI's GPT
- **Content Analysis**: Analyzes file content, images, and documents for better grouping
- **Advanced Duplicate Detection**: File hash comparison and perceptual image hashing
- **Enhanced Clustering**: AI-informed similarity scoring with confidence metrics

### Web Interface ✅ 🌐
- **Responsive Design**: Mobile-first interface optimized for desktop, tablet, and mobile
- **Real-time Progress**: WebSocket-based live updates for scan operations
- **File Browser**: Navigate and organize files with drag-and-drop functionality
- **Group Visualization**: Create and manage file groups with visual organization tools
- **AI Dashboard**: Monitor AI services, configure settings, and view performance metrics
- **Comprehensive Settings**: Detailed configuration for scanning, analysis, and performance

### Additional Features
- **Multiple Interfaces**: Command-line interface and modern web dashboard
- **Safe Operations**: Never modifies files without explicit user confirmation
- **Configurable**: Extensive configuration options for different use cases
- **Graceful Fallbacks**: Works without AI dependencies with reduced functionality

## 📋 Project Status

This project follows a phased development approach:

- ✅ **Phase 1** - CLI Prototype (COMPLETED)
- ✅ **Phase 2** - AI Enhancements (COMPLETED) 🎉
- ✅ **Phase 3** - Web Interface (COMPLETED) 🎉
- 📅 **Phase 4** - Optimization & Testing (In Progress)
- 📅 **Phase 5** - Deployment (Planned)

### 🎯 Phase 3 Achievements
- ✅ FastAPI backend with WebSocket support
- ✅ React + TypeScript frontend with TailwindCSS
- ✅ Responsive design system for all device sizes
- ✅ Real-time progress tracking via WebSocket
- ✅ File browser with drag-and-drop organization
- ✅ Group visualization and management
- ✅ AI features dashboard with configuration
- ✅ Comprehensive settings panel
- ✅ Navigation and routing system

## 🏗️ Architecture

```
neatify/
├── backend/                # Backend logic and APIs
│   ├── core/               # Core scanning and clustering
│   │   ├── __init__.py
│   │   ├── config.py       # Configuration management
│   │   ├── scanner.py      # File scanning engine
│   │   ├── analyzer.py     # Similarity analysis
│   │   └── cluster.py      # Clustering algorithms
│   ├── ai/                 # AI and similarity analysis
│   │   └── similarity.py   # Fuzzy matching and AI
│   └── api/                # FastAPI web server
│       └── main.py         # REST API endpoints with WebSocket
├── frontend/               # User interfaces
│   ├── cli/                # Command-line interface
│   │   └── main.py         # CLI application
│   └── web/                # React web application
│       ├── src/
│       │   ├── components/ # React components
│       │   │   ├── ResponsiveLayout.tsx
│       │   │   ├── LoadingSpinner.tsx
│       │   │   ├── ProgressBar.tsx
│       │   │   ├── FileBrowser.tsx
│       │   │   ├── GroupVisualization.tsx
│       │   │   ├── FileOrganizer.tsx
│       │   │   ├── AIFeaturesDashboard.tsx
│       │   │   └── SettingsPanel.tsx
│       │   ├── contexts/   # React contexts
│       │   │   └── ProgressContext.tsx
│       │   ├── hooks/      # Custom hooks
│       │   │   └── useWebSocket.ts
│       │   ├── App.tsx     # Main application
│       │   └── main.tsx    # Entry point
│       ├── package.json    # Dependencies
│       ├── tailwind.config.js
│       └── vite.config.ts
├── shared/                 # Shared models and utilities
│   └── models.py           # Data models
├── tests/                  # Test suites
├── config.json            # Configuration
├── requirements.txt       # Python dependencies
└── main.py                # Main entry point
```

## 📦 Installation

### Backend Setup

```bash
# Clone the repository
git clone <repository-url>
cd neatify

# Install Python dependencies
pip install -r requirements.txt

# Install AI enhancements (optional)
pip install sentence-transformers openai torch Pillow imagehash

# Start the FastAPI server
cd backend/api
python main.py
```

### Frontend Setup

```bash
# Navigate to web frontend
cd frontend/web

# Install Node.js dependencies  
npm install

# Start development server
npm run dev
```

### Full Setup with AI Features

```bash

# Configure OpenAI API key in config.json
# Set "use_openai": true and add your API key

# Test AI features
python main.py ai-status
```

### Web Interface Installation (Phase 3)

```bash
# Install with web dependencies
pip install fastapi uvicorn pydantic

# Start web server
python main.py server
```

## 🖥️ Usage

### Command Line Interface

```bash
# Scan a directory
python main.py scan /path/to/directory

# Analyze and get AI-powered suggestions
python main.py analyze /path/to/directory --output suggestions.json

# Show detailed analysis with AI enhancements
python main.py analyze /path/to/directory --details

# Find duplicate files using advanced AI detection
python main.py duplicates /path/to/directory --output duplicates.json

# Check AI enhancement status
python main.py ai-status

# Custom similarity threshold
python main.py analyze /path/to/directory --threshold 0.8

# Show configuration
python main.py config-show
```

### Web Interface

```bash
# Start the web server
python main.py server

# Open browser to http://localhost:8000
# API documentation: http://localhost:8000/docs
```

### API Endpoints

- `POST /scan` - Start directory scan
- `GET /scan/{scan_id}/status` - Check scan status
- `GET /scan/{scan_id}/results` - Get scan results
- `POST /analyze/{scan_id}` - Start similarity analysis
- `GET /analyze/{scan_id}/groups` - Get grouping suggestions

## ⚙️ Configuration

Edit `config.json` to customize behavior:

```json
{
  "scan_settings": {
    "max_depth": 10,
    "include_hidden_files": false,
    "excluded_directories": ["node_modules", "__pycache__"]
  },
  "similarity_settings": {
    "name_similarity_threshold": 0.7,
    "clustering_algorithm": "kmeans"
  }
}
```

## 🧪 Examples

### Basic Scan
```bash
python main.py scan ./test_directory
```

### Advanced Analysis
```bash
python main.py analyze ./Documents --threshold 0.8 --details --output analysis.json
```

## 🔧 Development

### Project Structure
- **Backend**: Core logic, AI processing, API server
- **Frontend**: CLI and web interfaces
- **Shared**: Common data models and utilities

### Adding New Features
1. Implement core logic in `backend/`
2. Add data models in `shared/models.py`
3. Create CLI commands in `frontend/cli/`
4. Add API endpoints in `backend/api/`

### Testing
```bash
# Install development dependencies
pip install pytest pytest-cov black flake8

# Run tests
pytest tests/

# Code formatting
black .

# Linting
flake8 .
```

## 🎯 Roadmap

### Phase 2 - AI Enhancements
- [ ] Sentence transformer embeddings
- [ ] GPT-powered name suggestions  
- [ ] Content-based similarity (images, documents)
- [ ] Duplicate detection

### Phase 3 - Web Interface
- [ ] React dashboard
- [ ] Drag-and-drop interface
- [ ] Real-time progress updates
- [ ] Visual clustering display

### Phase 4 - Advanced Features
- [ ] Cloud storage integration
- [ ] Automated organization
- [ ] Backup simulation
- [ ] Performance optimization

## 📄 License

This project is open source. See LICENSE file for details.

## 🤝 Contributing

Contributions welcome! Please read the contributing guidelines and submit pull requests.

## 📞 Support

For questions or issues, please create an issue in the repository.

---

**Built with ❤️ for better file organization**