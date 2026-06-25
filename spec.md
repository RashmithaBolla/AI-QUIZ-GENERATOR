# AI Quiz Generator - Technical Specification

## 1. Architecture Overview

### 1.1 System Design
```
┌─────────────────────────────────────────────────────────────┐
│                      Client Browser                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                  │
│  │ Upload   │  │ Quiz     │  │ Results  │                  │
│  │ Page     │  │ Page     │  │ Page     │                  │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘                  │
│       │              │              │                        │
│  ┌────┴──────────────┴──────────────┴─────┐                 │
│  │         JavaScript (script.js)          │                 │
│  │  - Fetch API for AJAX calls             │                 │
│  │  - DOM manipulation for dynamic UI      │                 │
│  │  - Client-side state management         │                 │
│  └────────────────┬────────────────────────┘                 │
└───────────────────┼─────────────────────────────────────────┘
                    │ HTTP/HTTPS
┌───────────────────┼─────────────────────────────────────────┐
│                   ▼                                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              Flask Web Server (app.py)                │   │
│  │  Routes: /, /upload, /generate, /quiz, /submit,     │   │
│  │          /results, /api/quiz-data, /health           │   │
│  └──────────┬───────────────┬───────────────────────────┘   │
│             │               │                                │
│  ┌──────────▼───┐  ┌───────▼────────────┐                   │
│  │   llm.py     │  │  utils/            │                   │
│  │  OpenRouter  │  │  - ppt_parser.py   │                   │
│  │  Integration │  │  - quiz_generator  │                   │
│  └──────┬───────┘  │  - scorer.py       │                   │
│         │          └────────────────────┘                   │
│         ▼                                                   │
│  ┌────────────────┐                                         │
│  │  OpenRouter    │                                         │
│  │  API           │                                         │
│  │  deepseek/     │                                         │
│  │  deepseek-     │                                         │
│  │  chat-v3       │                                         │
│  └────────────────┘                                         │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 Data Flow
1. User uploads PPT → Flask receives & saves file
2. python-pptx extracts text content
3. Extracted text sent to OpenRouter API with prompt
4. AI returns JSON array of questions
5. Questions validated and stored in data/generated_quizzes.json
6. User takes quiz → answers stored client-side
7. Answers submitted → scored server-side
8. Results rendered with detailed feedback

## 2. Component Specifications

### 2.1 Backend Components

#### 2.1.1 app.py - Main Application
- **Purpose**: Flask application with route handlers
- **Routes**: 8 routes (5 GET, 3 POST)
- **Error Handlers**: 404, 413, 500
- **Configurations**:
  - Max upload: 50MB
  - Allowed extensions: pptx, ppt
  - Session-based state management
  - File cleanup not implemented (uploads persist)

#### 2.1.2 llm.py - OpenRouter Integration
- **Purpose**: AI communication layer
- **Functions**:
  - `generate_mcqs(text, difficulty, question_count)` → dict
  - `build_prompt(text, difficulty, question_count)` → str
  - `test_api_connection()` → dict
- **Error Handling**:
  - Missing/invalid API key
  - HTTP errors (401, 429, 5xx)
  - Timeout (60s)
  - Connection errors
  - Invalid JSON responses

#### 2.1.3 utils/ppt_parser.py
- **Purpose**: PowerPoint text extraction
- **Functions**:
  - `extract_text_from_ppt(file_path)` → dict
  - `get_text_preview(text, max_length)` → str
- **Extraction**: slide titles, text boxes, bullet points, tables
- **Validation**: file existence, extension, content presence

#### 2.1.4 utils/quiz_generator.py
- **Purpose**: Quiz data management
- **Functions**:
  - `save_quiz(quiz_id, ppt_info, difficulty, question_count, questions)`
  - `load_quiz(quiz_id)` → dict | None
  - `validate_quiz_data(questions, expected_count)` → tuple
  - `clean_ai_response(response_text)` → str
- **Validation Fields**: question, options (4), correctAnswer, explanation

#### 2.1.5 utils/scorer.py
- **Purpose**: Answer scoring and evaluation
- **Functions**:
  - `calculate_score(user_answers, questions)` → dict
  - `get_performance_message(percentage)` → str
  - `generate_feedback_for_wrong_answers(wrong_details)` → list
- **Performance Tiers**:
  - ≥90%: Excellent
  - ≥75%: Good
  - ≥50%: Fair
  - <50%: Needs Improvement

### 2.2 Frontend Components

#### 2.2.1 Upload Page (index.html)
- **Purpose**: File upload and quiz configuration
- **States**: idle, uploading, processing, generating, error
- **Features**:
  - Drag & drop upload area
  - File type/size validation
  - Content preview
  - Question count selector (5-30)
  - Difficulty selector (Simple/Medium/Complex)
  - Loading animation during generation
  - Error display with retry

#### 2.2.2 Quiz Page (quiz.html)
- **Purpose**: Interactive quiz taking
- **States**: loading, active, submitting
- **Features**:
  - Progress bar with percentage
  - Question counter (X of Y)
  - 4 selectable options per question
  - Previous/Next navigation
  - Answer tracking
  - Submit with confirmation
  - Answered count display
  - Submit button disabled until all answered

#### 2.2.3 Results Page (result.html)
- **Purpose**: Score display and feedback
- **Sections**:
  - Score circle with percentage
  - Correct/Wrong/Total breakdown
  - Performance message
  - Stats grid (correct, wrong, difficulty, questions)
  - Detailed feedback for wrong answers
  - Correct answers overview
  - Action buttons (new quiz, retake)

#### 2.2.4 CSS (style.css)
- **Design System**: CSS custom properties
- **Theme**: Dark modern with glassmorphism
- **Animations**: fadeIn, slideUp, scaleIn, pulse, spin, scoreIn
- **Responsive**: Desktop, tablet (≤768px), mobile (≤480px)
- **Components**: cards, buttons, forms, progress bars, spinners

#### 2.2.5 JavaScript (script.js)
- **Pattern**: Modular, event-driven
- **State Management**: Global variables per page type
- **Key Functions**:
  - File handling with validation
  - Async API calls with error handling
  - DOM manipulation for dynamic content
  - Quiz navigation and answer tracking
  - Submission with user confirmation

## 3. API Specifications

### 3.1 OpenRouter API

**Endpoint**: `https://openrouter.ai/api/v1/chat/completions`

**Request**:
```json
{
  "model": "deepseek/deepseek-chat-v3",
  "messages": [
    {
      "role": "system",
      "content": "You are an expert quiz generator..."
    },
    {
      "role": "user",
      "content": "Based on the following text..."
    }
  ],
  "temperature": 0.7,
  "max_tokens": 4000,
  "top_p": 0.9
}
```

**Expected Response Format**:
```json
[
  {
    "question": "What is...?",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correctAnswer": "Option A",
    "explanation": "Detailed explanation..."
  }
]
```

### 3.2 Internal API Endpoints

#### POST /upload
**Request**: multipart/form-data with 'file' field
**Response Success**:
```json
{
  "success": true,
  "quiz_id": "hex-string",
  "ppt_info": {
    "filename": "example.pptx",
    "slide_count": 10,
    "word_count": 1500,
    "text_preview": "First 800 chars..."
  }
}
```

#### POST /generate
**Request**:
```json
{
  "question_count": 10,
  "difficulty": "Medium"
}
```
**Response Success**:
```json
{
  "success": true,
  "quiz_id": "hex-string",
  "question_count": 10,
  "message": "Generated 10 Medium questions!"
}
```

#### POST /submit
**Request**:
```json
{
  "answers": {
    "0": "Option text",
    "1": "Option text"
  }
}
```
**Response Success**:
```json
{
  "success": true,
  "score": 7,
  "total": 10,
  "percentage": 70.0,
  "performance_message": "Good job!..."
}
```

## 4. Security Considerations

### 4.1 Input Validation
- File type restricted to .pptx/.ppt
- File size limited to 50MB
- Question count bounded (5-30)
- Difficulty restricted to predefined options
- HTML escaping for user-facing text
- Session-based quiz access control

### 4.2 API Security
- API key stored in .env (not in code)
- No API key exposed to frontend
- Session secret key configurable
- Rate limiting handled at OpenRouter level

### 4.3 File Security
- Filename sanitization with secure_filename()
- Upload directory separated from application code
- No direct file access from web (no static serving of uploads)

## 5. Performance Considerations

### 5.1 Optimization
- PPT parsing: O(n) where n = number of shapes
- AI response timeout: 60 seconds
- Question validation: O(n) where n = question count
- Session-based storage for current quiz
- JSON file-based persistence (not database)

### 5.2 Bottlenecks
- OpenRouter API latency (3-15 seconds typical)
- Large PPT files (>100 slides) may slow parsing
- Multiple concurrent users not handled (single JSON file)
- Session data not persisted across server restarts

## 6. Future Enhancements

### 6.1 Planned Features
- User authentication system
- Quiz history and analytics dashboard
- Export quizzes to PDF/print
- Multiple file upload (batch processing)
- Custom question editing before quiz
- Timer/ timed quizzes
- Share quiz links
- Database storage (SQLite/PostgreSQL)
- Docker containerization
- CI/CD pipeline

### 6.2 Scalability Improvements
- Replace JSON file with database
- Implement caching for AI responses
- Add background task queue for generation
- WebSocket for real-time progress updates
- CDN for static assets

## 7. Dependencies

### 7.1 Python Packages
```
Flask==3.0.0           # Web framework
python-pptx==0.6.23    # PPT parsing
python-dotenv==1.0.0   # Environment variables
requests==2.31.0       # HTTP client
gunicorn==21.2.0       # Production WSGI server
```

### 7.2 External Services
- OpenRouter API (AI model access)
- Google Fonts (Inter font family)

## 8. Environment Requirements

### 8.1 Development
- Python 3.8+
- pip package manager
- Git for version control
- VS Code (recommended)

### 8.2 Production
- Python 3.8+
- Gunicorn or similar WSGI server
- Reverse proxy (nginx recommended)
- SSL certificate for HTTPS
- Process manager (systemd/supervisor)

## 9. Testing Strategy

### 9.1 Unit Tests Needed
- Text extraction with sample PPT files
- Question validation logic
- Score calculation accuracy
- Performance message thresholds
- AI response cleaning/parsing

### 9.2 Integration Tests Needed
- File upload flow
- Quiz generation flow
- Quiz submission and scoring
- Error handling scenarios

### 9.3 Manual Testing Checklist
- [ ] Upload valid .pptx file
- [ ] Upload invalid file type
- [ ] Generate quiz at each difficulty
- [ ] Navigate quiz questions
- [ ] Submit with all answers correct
- [ ] Submit with mixed answers
- [ ] Submit with no answers selected
- [ ] View results page
- [ ] View wrong answer feedback
- [ ] Generate new quiz from results
- [ ] Test responsive layout at breakpoints