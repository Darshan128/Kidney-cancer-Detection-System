# Kidney Cancer Detection using Deep Learning

This project implements a deep learning-based system for kidney cancer detection using medical images and numerical data.

## Prerequisites

1. Python 3.10.9 or higher
2. Visual C++ Redistributable (x64)
   - Download from: https://support.microsoft.com/en-us/topic/the-latest-supported-visual-c-downloads-2647da03-1eea-4433-9aff-95f26a218cc0
   - Install the x64 version: vc_redist.x64.exe

## Installation

1. Clone the repository
2. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

1. Start the Flask application:
   ```bash
   python app.py
   ```

2. Open your web browser and navigate to:
   ```
   http://localhost:5000
   ```

## Features

- User authentication (register/login)
- Image-based kidney cancer detection
- Numerical data analysis
- Prediction history tracking
- Secure password storage
- User session management

## Project Structure

- `app.py`: Main Flask application
- `database.py`: Database configuration and functions
- `kidney.h5`: Image-based prediction model
- `kidneys.h5`: Numerical data prediction model
- `StandardScaler.pk`: Data scaler for numerical predictions
- `templates/`: HTML templates
- `static/`: Static files (CSS, JS, images)
- `static/tests/`: Directory for uploaded test images

## Security Features

- Password hashing using Werkzeug
- Session-based authentication
- Secure file upload handling
- SQLite database with proper parameterization

## Contributing

Feel free to submit issues and enhancement requests. 