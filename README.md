# MTG Master Suite

A comprehensive Magic: The Gathering application that combines card database management, deck building, collection tracking, and AI-powered assistance into a single, powerful tool.

## 🌟 Features

### Core Functionality
- **📚 Card Database**: Complete MTG card search with Scryfall integration
- **🏗️ Deck Builder**: Visual deck construction with mana curve analysis  
- **💎 Collection Manager**: Track owned cards with real-time value assessment

### AI-Powered Features
- **🤖 AI Assistant**: CLI-style chat for deck analysis and suggestions
- **🎯 Smart Recommendations**: AI-powered card suggestions for deck improvement
- **⚡ Auto-Generation**: Fully autonomous deck creation based on preferences
- **📊 Meta Analysis**: Tournament-ready deck optimization

### Advanced Tools
- **✅ Format Validation**: Support for all major MTG formats
- **💰 Price Tracking**: Real-time collection value monitoring
- **📥 Import/Export**: Support for major deck formats (MTGO, Arena, text lists)
- **📈 Analytics**: Comprehensive deck and collection statistics

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher
- Internet connection for card data and AI features

### Installation

1. **Clone or download this repository**
```bash
git clone <repository-url>
cd MTG
```

2. **Set up virtual environment** (recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure API keys**
```bash
cp env_template.txt .env
# Edit .env file with your API keys
```

5. **Run the application**
```bash
python main.py
```

## 🔧 Configuration

Copy `env_template.txt` to `.env` and configure the following:

### Required for AI Features
- **OpenAI API Key**: For GPT-based assistance
- **Anthropic API Key**: Alternative LLM provider

### Optional
- **TCGPlayer API Key**: For enhanced price data
- **MTGGoldfish API Key**: Additional price sources

### Application Settings
- Debug mode, logging levels, cache sizes
- AI behavior and response limits
- Performance optimizations

## 📖 Development Roadmap

This project follows the [Nebula Framework](https://github.com/JCorellaFSL/Context-Engineering-Protocol) for structured development:

- **Phase 0**: Foundation & Setup ✅
- **Phase 1**: Card Database & Search Engine
- **Phase 2**: Deck Builder & Analyzer  
- **Phase 3**: Collection Manager
- **Phase 4**: LLM Integration & AI Assistant
- **Phase 5**: Autonomous Deck Generation
- **Phase 6**: Polish & Deployment

Each phase has detailed constellation documents (`ROADMAP_PHASE_X_*.md`) with specific tasks and validation criteria.

## 🏗️ Project Structure

```
MTG/
├── backend/                 # Python FastAPI backend
│   ├── app/                # Application code
│   │   ├── api/           # REST API endpoints
│   │   ├── core/          # Configuration and database
│   │   ├── models/        # SQLAlchemy models
│   │   ├── services/      # Business logic
│   │   └── utils/         # Utilities
│   ├── scripts/           # Utility scripts
│   ├── tests/             # Backend tests
│   ├── main.py            # FastAPI entry point
│   └── requirements.txt   # Python dependencies
├── frontend/               # Tauri + React frontend
│   ├── src/               # React application
│   │   ├── components/   # React components
│   │   ├── services/     # API clients
│   │   └── theme.ts      # Chakra UI theme
│   ├── src-tauri/        # Tauri configuration
│   └── package.json      # Node dependencies
├── data/                  # Application data storage
├── docs/                  # Documentation
└── ROADMAP*.md           # Development roadmaps
```

## 🤝 Contributing

This project is designed for AI-assisted development following the Nebula Framework:

1. **Review the current phase** constellation document
2. **Use AI assistance** to implement features according to specifications
3. **Test immediately** after each implementation
4. **Validate** against acceptance criteria
5. **Update** constellation documents with progress

## 📝 Usage Examples

### Basic Deck Building
1. Launch the application
2. Search for cards in the database
3. Drag cards to your deck
4. Analyze mana curve and statistics
5. Export your deck

### AI-Assisted Deck Building
1. Open the AI chat interface
2. Describe your deck concept: "Build an aggressive red deck for Modern"
3. Review AI suggestions and analysis
4. Let the AI auto-generate complete deck lists
5. Refine based on your collection and preferences

### Collection Management  
1. Import your collection from CSV or other apps
2. Track real-time card values
3. Identify collection gaps for specific decks
4. Monitor price trends and investment opportunities

## 🐛 Troubleshooting

### Common Issues

**"Missing required dependencies"**
- Run `pip install -r requirements.txt`
- Ensure you're using Python 3.9+

**"Configuration file not found"**
- Copy `env_template.txt` to `.env`
- Configure your API keys

**"API key invalid"**
- Verify your API keys in the `.env` file
- Check API key permissions and quotas

### Getting Help
- Check the detailed constellation documents for implementation guidance
- Review the troubleshooting sections in each phase document
- Use debug mode: `python main.py --debug`

## 📄 License

This project is open source. See LICENSE file for details.

---

**Ready to revolutionize your MTG experience with AI-powered deck building and collection management!** 🎮✨
