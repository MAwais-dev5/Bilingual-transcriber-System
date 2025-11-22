# Project Setup and Running Instructions

Welcome! Follow these steps to get the project up and running smoothly.

## Project Files Overview

* **setup.bat**
  Installs all dependencies and required libraries.

* **start.bat**
  Runs both the backend and frontend servers.

---

## First-Time Setup

1. **Install frontend dependencies**
   Navigate to the frontend folder called `transcribing-system`:

   ```bash
   cd transcribing-system
   ```

   Then, install all necessary frontend packages by running:

   ```bash
   npm install
   ```

   > This step is required only once when running the project for the first time.

2. **Install backend and other dependencies**
   Run the `setup.bat` file from the project root folder. This will install all backend libraries and dependencies:

   ```bash
   setup.bat
   ```

---

## Running the Project

1. Start both frontend and backend by running:

   ```bash
   start.bat
   ```

2. **Backend initialization**
   The backend will take a few seconds to load the required models and check for necessary libraries. Wait until you see the message:

   ```
   Bilingual transcriber initialized successfully
   ```

3. **Accessing the frontend**
   Once the backend is initialized, open your web browser and go to the local host address for the React frontend application (usually `http://localhost:5173`) where you can perform all tasks.

---

If you face any issues, please ensure you have the required environment (Node.js, npm, etc.) installed and your internet connection is active during installations.
