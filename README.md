# 🚀 AI Quiz Generator

Transform PowerPoint Presentations into AI-Powered Multiple-Choice Quizzes using OpenRouter's DeepSeek model.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.8%2B-brightgreen)
![Flask](https://img.shields.io/badge/flask-3.0.0-lightgrey)

## 📋 Overview

AI Quiz Generator is a production-ready web application that converts uploaded PowerPoint (.pptx) presentations into interactive multiple-choice quizzes. Powered by OpenRouter's DeepSeek AI model, it intelligently analyzes presentation content and generates customized quiz questions based on difficulty level.

### Key Features

- **📄 PPT Upload** - Drag & drop or browse to upload PowerPoint files
- **🤖 AI-Powered Generation** - Uses OpenRouter API with DeepSeek model
- **🎯 Customizable Difficulty** - Simple, Medium, or Complex question levels
- **📊 Interactive Quiz** - User-friendly quiz interface with progress tracking
- **📈 Detailed Results** - Score, percentage, and per-question feedback
- **💡 AI Explanations** - Detailed explanations for every wrong answer
- **🎨 Modern UI** - Dark theme with glassmorphism design

## 🛠️ Tech Stack

### Backend
- **Python** 3.8+
- **Flask** 3.0.0 - Web framework
- **python-pptx** - PowerPoint file parsing
- **python-dotenv** - Environment variable management
- **requests** - HTTP client for OpenRouter API

### Frontend
- **HTML5** - Semantic markup
- **CSS3** - Custom properties, animations, responsive design
- **JavaScript** - ES6+ async/await, fetch API

### AI
- **OpenRouter API** - Access to DeepSeek Chat V3 model
- **Model**: `deepseek/deepseek-chat-v3`

## 📁 Project Structure

```
AI_QUIZ_GENERATOR/
├── .env                  # Environment variables (API keys)
├── .gitignore            # Git ignore rules
├── app.py                # Flask application (routes, error handlers)
├── llm.py                # OpenRouter API integration
├── main.py               # Application entry point
├── README.md             # This file
├── requirements.txt      # Python dependencies
├── spec.md               # Technical specification
│
├── uploads/              # Uploaded PPT files (gitignored)
│
├── static/
│   ├── css/
│   │   └── style.css     # Complete application stylesheet
│   └── js/
│       └── script.js     # Client-side logic
│
├── templates/
│   ├── index.html        # Upload page
│   ├── quiz.html         # Quiz interaction page
│   └── result.html       # Results and feedback page
│
├── utils/
│   ├── __init__.py       # Package init
│   ├── ppt_parser.py     # PPT text extraction
│   ├── quiz_generator.py # Quiz validation & persistence
│   └── scorer.py         # Scoring & performance evaluation
│
└── data/
    └── generated_quizzes.json  # Quiz data storage
```

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- An OpenRouter API key

### Step 1: Clone or Download

```bash
# Navigate to the project directory
cd AI_QUIZ_GENERATOR
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure OpenRouter API

1. Sign up at [OpenRouter](https://openrouter.ai) to get an API key
2. Open the `.env` file in the project root
3. Replace `YOUR_API_KEY` with your actual OpenRouter API key

```
OPENROUTER_API_KEY=sk-or-v1-your-actual-api-key-here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
MODEL_NAME=deepseek/deepseek-chat-v3
```

## 🎮 Usage

### Start the Application

```bash
python main.py
```

The server will start at: **http://localhost:5000**

### How to Use

1. **Upload** - Drag & drop or click to upload a .pptx file
2. **Configure** - Select number of questions (5-30) and difficulty level
3. **Generate** - Click "Generate Quiz" and wait for AI processing
4. **Take Quiz** - Answer questions with Previous/Next navigation
5. **Submit** - Review answers and submit
6. **Results** - View score, per-question feedback, and AI explanations

### Difficulty Levels

| Level    | Focus                                      |
|----------|--------------------------------------------|
| Simple   | Definitions, direct facts, basic recall    |
| Medium   | Understanding concepts, relationships      |
| Complex  | Analysis, scenarios, critical thinking     |

## 🔧 Configuration

### Environment Variables (`.env`)

| Variable               | Description                | Default                                    |
|------------------------|----------------------------|--------------------------------------------|
| OPENROUTER_API_KEY     | OpenRouter API key         | (required)                                 |
| OPENROUTER_BASE_URL    | API base URL               | https://openrouter.ai/api/v1               |
| MODEL_NAME             | AI model to use            | deepseek/deepseek-chat-v3                  |
| FLASK_SECRET_KEY       | Flask session secret       | (auto-generated fallback)                  |

### Application Settings (`app.py`)

- **MAX_CONTENT_LENGTH**: 50MB (maximum upload file size)
- **Allowed Extensions**: .pptx, .ppt
- **Server Port**: 5000
- **Debug Mode**: Enabled by default

## 🌐 API Endpoints

| Route       | Method   | Description                    |
|-------------|----------|--------------------------------|
| `/`         | GET      | Upload page                    |
| `/upload`   | POST     | Upload and parse PPT file      |
| `/generate` | POST     | Generate quiz questions        |
| `/quiz`     | GET      | Interactive quiz page          |
| `/submit`   | POST     | Submit answers and score       |
| `/results`  | GET      | Results and feedback page      |
| `/health`   | GET      | Health check                   |

## ⚠️ Error Handling

The application handles the following error scenarios gracefully:

- **Invalid file format** (non-PPT files)
- **Empty PPT files** (no slides or content)
- **File too large** (>50MB)
- **Missing API key** (OpenRouter not configured)
- **API rate limiting** (429 responses)
- **API connection failures** (network issues)
- **Invalid AI responses** (malformed JSON)
- **Server errors** (500 internal errors)

## 🧪 Testing

```bash
# Run the application in debug mode
python main.py

# Check health endpoint
curl http://localhost:5000/health
```

## 📸 Screenshots

*Upload Screen* - Dark-themed upload interface with drag & drop support
*Quiz Screen* - Interactive quiz with options and progress bar
*Results Screen* - Detailed results with AI-powered explanations

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [OpenRouter](https://openrouter.ai) for providing AI model access
- [Flask](https://flask.palletsprojects.com) web framework
- [python-pptx](https://python-pptx.readthedocs.io) library

## 🐛 Troubleshooting

### Common Issues

**"OpenRouter API key is not configured"**
- Ensure you've set your API key in the `.env` file
- Verify the key is valid on [OpenRouter dashboard](https://openrouter.ai/keys)

**"Failed to parse PowerPoint file"**
- Ensure the file is a valid .pptx format
- Try re-saving the file from PowerPoint

**"Module not found" errors**
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Activate your virtual environment if using one

**"Port 5000 already in use"**
- Change the port in `app.py` or kill the existing process

---

<p align="center">
  Made with ❤️ using Flask and OpenRouter
</p>"# AI-QUIZ-GENERATOR" 
