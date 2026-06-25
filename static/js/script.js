/**
 * AI Quiz Generator - Frontend JavaScript
 * Handles all client-side logic for file upload, quiz interaction, and results display.
 */

// ==========================================
// Global State
// ==========================================
let currentQuestion = 0;
let userAnswers = {};
let uploadedFile = null;

// ==========================================
// DOM Ready
// ==========================================
document.addEventListener('DOMContentLoaded', function () {
    initializeApp();
});

// ==========================================
// Initialization
// ==========================================
function initializeApp() {
    // Check which page we're on and initialize accordingly
    const pageType = detectPageType();

    switch (pageType) {
        case 'upload':
            initUploadPage();
            break;
        case 'quiz':
            initQuizPage();
            break;
        case 'results':
            initResultsPage();
            break;
    }
}

/**
 * Detect the current page type based on DOM elements.
 */
function detectPageType() {
    if (document.getElementById('uploadArea')) return 'upload';
    if (document.getElementById('questionCard')) return 'quiz';
    if (document.querySelector('.results-container')) return 'results';
    return 'unknown';
}

// ==========================================
// Upload Page Logic
// ==========================================
function initUploadPage() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const removeBtn = document.getElementById('removeFile');
    const generateBtn = document.getElementById('generateBtn');
    const retryBtn = document.getElementById('retryBtn');

    // Upload area click handler
    uploadArea.addEventListener('click', () => fileInput.click());

    // Drag and drop handlers
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('drag-over');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });

    // File input change handler
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });

    // Remove file handler
    removeBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        resetUpload();
    });

    // Generate quiz handler
    generateBtn.addEventListener('click', generateQuiz);

    // Retry button handler
    retryBtn.addEventListener('click', () => {
        hideElement('errorMessage');
        showElement('quizOptions');
    });
}

/**
 * Handle file selection and upload.
 * @param {File} file - The selected file
 */
function handleFileSelect(file) {
    // Validate file type
    const validTypes = ['.pptx', '.ppt'];
    const fileExtension = '.' + file.name.split('.').pop().toLowerCase();

    if (!validTypes.includes(fileExtension)) {
        showError('Invalid file format. Please upload a .pptx or .ppt file.');
        return;
    }

    // Validate file size (50MB max)
    const maxSize = 50 * 1024 * 1024; // 50MB in bytes
    if (file.size > maxSize) {
        showError('File is too large. Maximum upload size is 50MB.');
        return;
    }

    uploadedFile = file;

    // Upload the file
    uploadFile(file);
}

/**
 * Upload the file to the server for processing.
 * @param {File} file - The file to upload
 */
async function uploadFile(file) {
    const formData = new FormData();
    formData.append('file', file);

    try {
        showElement('loadingSpinner');
        hideElement('errorMessage');
        hideElement('quizOptions');
        hideElement('fileInfo');

        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.success) {
            displayFileInfo(data.ppt_info);
            showElement('quizOptions');
        } else {
            showError(data.error || 'Failed to process file.');
        }
    } catch (error) {
        showError('Network error. Please check your connection and try again.');
    } finally {
        hideElement('loadingSpinner');
    }
}

/**
 * Display uploaded file information.
 * @param {Object} pptInfo - Information about the uploaded PPT
 */
function displayFileInfo(pptInfo) {
    document.getElementById('fileName').textContent = pptInfo.filename;
    document.getElementById('slideCount').textContent = pptInfo.slide_count;
    document.getElementById('wordCount').textContent = pptInfo.word_count;
    document.getElementById('textPreview').textContent = pptInfo.text_preview;

    hideElement('uploadArea');
    showElement('fileInfo');
}

/**
 * Reset the upload area to its initial state.
 */
function resetUpload() {
    uploadedFile = null;
    document.getElementById('fileInput').value = '';
    hideElement('fileInfo');
    hideElement('quizOptions');
    hideElement('errorMessage');
    hideElement('loadingSpinner');
    showElement('uploadArea');

    // Reset generate button
    const generateBtn = document.getElementById('generateBtn');
    generateBtn.disabled = false;
    generateBtn.innerHTML = `
        <span class="btn-text">Generate Quiz</span>
        <span class="btn-icon">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
            </svg>
        </span>
    `;
}

// ==========================================
// Quiz Generation
// ==========================================
async function generateQuiz() {
    const questionCount = document.getElementById('questionCount').value;
    const difficulty = document.getElementById('difficulty').value;
    const generateBtn = document.getElementById('generateBtn');

    // Disable button and show loading
    generateBtn.disabled = true;
    generateBtn.innerHTML = '<span class="btn-text">Generating...</span>';
    showElement('loadingSpinner');
    hideElement('errorMessage');

    try {
        const response = await fetch('/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                question_count: parseInt(questionCount),
                difficulty: difficulty
            })
        });

        const data = await response.json();

        if (data.success) {
            // Redirect to quiz page
            window.location.href = '/quiz';
        } else {
            showError(data.error || 'Failed to generate quiz. Please try again.');
            generateBtn.disabled = false;
            generateBtn.innerHTML = `
                <span class="btn-text">Generate Quiz</span>
                <span class="btn-icon">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
                    </svg>
                </span>
            `;
        }
    } catch (error) {
        showError('Network error. Please check your connection and try again.');
        generateBtn.disabled = false;
        generateBtn.innerHTML = `
            <span class="btn-text">Generate Quiz</span>
            <span class="btn-icon">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
                </svg>
            </span>
        `;
    } finally {
        hideElement('loadingSpinner');
    }
}

// ==========================================
// Quiz Page Logic
// ==========================================
function initQuizPage() {
    // Quiz data is already available from the template via global QUIZ_DATA
    if (typeof QUIZ_DATA === 'undefined' || !QUIZ_DATA || QUIZ_DATA.length === 0) {
        window.location.href = '/';
        return;
    }

    // Initialize quiz state
    currentQuestion = 0;
    userAnswers = {};

    // Display first question
    displayQuestion(0);

    // Setup event listeners
    setupQuizNavigation();
    setupOptionSelection();
    setupSubmitHandler();
}

/**
 * Display a question at the given index.
 * @param {number} index - The question index
 */
function displayQuestion(index) {
    const question = QUIZ_DATA[index];
    if (!question) return;

    // Update progress
    const progress = ((index + 1) / TOTAL_QUESTIONS) * 100;
    document.getElementById('questionCounter').textContent = `Question ${index + 1} of ${TOTAL_QUESTIONS}`;
    document.getElementById('progressPercentage').textContent = `${Math.round(progress)}%`;
    document.getElementById('progressBarFill').style.width = `${progress}%`;

    // Update question
    document.getElementById('questionNumber').textContent = `Q${index + 1}`;
    document.getElementById('questionText').textContent = question.question;

    // Update options
    const optionsContainer = document.getElementById('optionsContainer');
    optionsContainer.innerHTML = '';

    const letters = ['A', 'B', 'C', 'D'];
    question.options.forEach((option, optIndex) => {
        const optionElement = document.createElement('div');
        optionElement.className = 'option-item';
        if (userAnswers[index] === option) {
            optionElement.classList.add('selected');
        }
        optionElement.dataset.option = option;
        optionElement.innerHTML = `
            <div class="option-radio">
                <div class="option-radio-inner"></div>
            </div>
            <span class="option-letter">${letters[optIndex]}</span>
            <span class="option-text">${escapeHtml(option)}</span>
        `;
        optionElement.addEventListener('click', () => selectOption(index, option));
        optionsContainer.appendChild(optionElement);
    });

    // Update navigation buttons
    document.getElementById('prevBtn').disabled = index === 0;
    document.getElementById('nextBtn').disabled = index === TOTAL_QUESTIONS - 1;

    // Update answered count
    updateAnsweredCount();
}

/**
 * Handle option selection.
 * @param {number} questionIndex - The question index
 * @param {string} option - The selected option text
 */
function selectOption(questionIndex, option) {
    userAnswers[questionIndex] = option;

    // Update visual selection
    const options = document.querySelectorAll('.option-item');
    options.forEach(opt => {
        if (opt.dataset.option === option) {
            opt.classList.add('selected');
        } else {
            opt.classList.remove('selected');
        }
    });

    updateAnsweredCount();
}

/**
 * Setup quiz navigation event listeners.
 */
function setupQuizNavigation() {
    document.getElementById('prevBtn').addEventListener('click', () => {
        if (currentQuestion > 0) {
            currentQuestion--;
            displayQuestion(currentQuestion);
        }
    });

    document.getElementById('nextBtn').addEventListener('click', () => {
        if (currentQuestion < TOTAL_QUESTIONS - 1) {
            currentQuestion++;
            displayQuestion(currentQuestion);
        }
    });
}

/**
 * Setup option selection event delegation.
 */
function setupOptionSelection() {
    // Options are dynamically created, so delegation is handled in displayQuestion
}

/**
 * Update the answered count display.
 */
function updateAnsweredCount() {
    const answered = Object.keys(userAnswers).length;
    document.getElementById('answeredCount').textContent = `${answered} of ${TOTAL_QUESTIONS} answered`;

    // Enable submit button if all questions are answered
    const submitBtn = document.getElementById('submitBtn');
    if (submitBtn) {
        submitBtn.disabled = answered < TOTAL_QUESTIONS;
    }
}

/**
 * Setup quiz submit handler.
 */
function setupSubmitHandler() {
    const submitBtn = document.getElementById('submitBtn');
    if (!submitBtn) return;

    submitBtn.addEventListener('click', async () => {
        // Confirm submission
        const unanswered = TOTAL_QUESTIONS - Object.keys(userAnswers).length;
        if (unanswered > 0) {
            if (!confirm(`You have ${unanswered} unanswered question(s). Are you sure you want to submit?`)) {
                return;
            }
        } else {
            if (!confirm('Are you sure you want to submit your answers?')) {
                return;
            }
        }

        // Disable button and show loading
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<span class="btn-text">Submitting...</span>';

        try {
            const response = await fetch('/submit', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    answers: userAnswers
                })
            });

            const data = await response.json();

            if (data.success) {
                window.location.href = '/results';
            } else {
                alert(data.error || 'Failed to submit quiz. Please try again.');
                submitBtn.disabled = false;
                submitBtn.innerHTML = `
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                        <polyline points="22 4 12 14.01 9 11.01"></polyline>
                    </svg>
                    Submit Quiz
                `;
            }
        } catch (error) {
            alert('Network error. Please check your connection and try again.');
            submitBtn.disabled = false;
            submitBtn.innerHTML = `
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                    <polyline points="22 4 12 14.01 9 11.01"></polyline>
                </svg>
                Submit Quiz
            `;
        }
    });
}

// ==========================================
// Results Page Logic
// ==========================================
function initResultsPage() {
    // Results page is server-rendered, but add any client-side enhancements here
    // Smooth scroll to feedback sections on load
    if (window.location.hash) {
        setTimeout(() => {
            document.querySelector(window.location.hash)?.scrollIntoView({
                behavior: 'smooth'
            });
        }, 500);
    }
}

// ==========================================
// Utility Functions
// ==========================================

/**
 * Show an element by its ID.
 * @param {string} elementId - The element ID
 */
function showElement(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.style.display = 'block';
    }
}

/**
 * Hide an element by its ID.
 * @param {string} elementId - The element ID
 */
function hideElement(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.style.display = 'none';
    }
}

/**
 * Show an error message.
 * @param {string} message - The error message to display
 */
function showError(message) {
    const errorText = document.getElementById('errorText');
    const errorMessage = document.getElementById('errorMessage');

    if (errorText && errorMessage) {
        errorText.textContent = message;
        errorMessage.style.display = 'block';
    } else {
        alert(message);
    }
}

/**
 * Escape HTML special characters to prevent XSS.
 * @param {string} text - The text to escape
 * @returns {string} Escaped HTML
 */
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * Format a number with commas.
 * @param {number} num - The number to format
 * @returns {string} Formatted number
 */
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}