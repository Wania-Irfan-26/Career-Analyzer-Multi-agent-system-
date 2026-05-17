# AI Career Analyzer

An advanced, multi-agent career intelligence platform designed to evaluate professional profiles against target job roles. Using a cooperative multi-agent system powered by CrewAI and OpenAI's large language models, it provides deep suitability assessments, detailed skill gap analyses, and highly focused learning roadmaps to help individuals make informed career transition and growth decisions.

The project offers both a command-line interface (CLI) and a fully interactive, beautifully designed Streamlit web application with professional exporting options.

---

## Key Features

### Cooperative Multi-Agent System
Powered by CrewAI, the analyzer leverages two specialized AI agents that collaborate sequentially:
* **Career Analysis Agent**: Acts as an experienced career counselor. It maps the user's experience level, career goal, and skills against target job roles, identifying matches, gaps, and estimating suitability (Good Fit, Partial Fit, Poor Fit).
* **Documentation Agent**: Acts as a professional technical editor. It takes raw analytical insights from the analysis agent and formats them into a beautifully structured, highly readable career intelligence report.

### Feature-Rich Streamlit Web Application
An interactive interface built to provide an exceptional user experience:
* **Dynamic Theme Toggle**: Instantly switch between custom-designed Light Mode and Dark Mode.
* **Interactive Profile Management**: Add skills and target job roles as dynamic visual tags, with options to add individually or clear lists.
* **Ready-State Indicators**: Smart form validation to check if the user profile, objectives, skills, and target roles are fully configured before initiating analysis.
* **Real-time Progress Trackers**: Visual status bars and loading states while the multi-agent crew executes.
* **Rich Result Visualization**: Renders complex markdown tables, bullet points, and highlight containers directly in the browser.
* **Detailed Statistics Panel**: Displays real-time metrics, including skills evaluated, target roles analyzed, report word counts, and analytical depth.

### Professional PDF and Markdown Exporting
Save and share your career reports with a single click:
* **Automated PDF Compiler**: Generated dynamically using ReportLab, compiling reports into standard A4 documents styled with elegant serif typography, clean spacing, bullet formatting, and center-aligned headers suitable for professional submission or printing.
* **Markdown Downloads**: Download the formatted report in native markdown format (.md) for note-taking apps or integration.
* **Local Caching**: Automatic backup of generated reports to a dedicated local directory.

### Command-Line Script
A lightweight standalone CLI script (`career-analyzer-agent.py`) for users who want to run career analysis directly from their terminal.

---

## Project Structure

```text
├── .env                          # Local environment secrets (OpenAI API key)
├── .gitignore                    # Git ignore file for configuration and outputs
├── career-analyzer-agent.py      # Standalone CLI career analyzer script
├── career_analyzer_app.py        # Feature-rich Streamlit web application
├── output_career_analyzer/       # Local directory where generated reports are saved
└── README.md                     # Project documentation (this file)
```

---

## Technical Stack

* **Core Language**: Python 3.9+
* **Agentic Framework**: CrewAI
* **Large Language Model**: OpenAI GPT-4o-mini
* **Web Frontend**: Streamlit (with custom HTML/CSS injections)
* **Document Compilation**: ReportLab (for high-fidelity PDF compilation)
* **Environment Management**: Python Dotenv

---

## Installation and Setup

### 1. Prerequisites
Ensure you have Python 3.9 or higher installed on your system. You will also need an active OpenAI API Key.

### 2. Clone the Project
Navigate to your desired directory and place the project files.

### 3. Set Up a Virtual Environment (Recommended)
It is recommended to run the project in a virtual environment to manage dependencies cleanly.

On Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

On macOS/Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
Install all required libraries using pip:
```bash
pip install streamlit crewai python-dotenv reportlab
```

### 5. Configure Environment Variables
Create a file named `.env` in the root directory of the project and add your OpenAI API Key:
```env
OPENAI_API_KEY=your_openai_api_key_here
```

---

## Usage Guide

The platform provides two ways to run career evaluations:

### Option A: Running the Streamlit Web Application (GUI)
The web application offers a fully visual, interactive, and feature-rich interface.

1. Start the Streamlit server from your terminal:
   ```bash
   streamlit run career_analyzer_app.py
   ```
2. Open your web browser. Streamlit will automatically launch the app at `http://localhost:8501`.
3. Select your preferred theme (Light or Dark) from the top-right corner.
4. Input your personal details (Full Name, Career Objective, and Experience Level).
5. Add your current skills and target job roles using the input forms. They will display as beautiful tag chips.
6. Click the "Analyze Career Path" button to initiate the multi-agent system.
7. Once complete, view your detailed Career Analysis Report on the screen.
8. Use the download buttons to export your report as a structured Markdown file or a professionally compiled PDF.

### Option B: Running the Command-Line Script (CLI)
For quick, terminal-based interactions:

1. Run the script:
   ```bash
   python career-analyzer-agent.py
   ```
2. Follow the interactive prompts to enter:
   * Your name
   * Your career goal
   * Experience level
   * Skills (you will specify how many skills to enter, then provide them one-by-one)
   * Target job roles (specify quantity and enter each role)
3. The multi-agent system will initialize and print out the analysis directly to your terminal.
4. The output report is saved to `output_career_analyzer/career_analysis.md`.

---

## How the Multi-Agent System Operates

The intelligence of the platform is powered by two specialized roles executing sequentially:

### Step 1: Career Analysis Agent
* **Role**: Career Analysis Agent
* **Inputs**: User profile details (name, experience level, goal, skills) and desired job roles.
* **Execution**: For each target job, it identifies key required skills, performs a direct matching analysis against the user's current skillset, logs matching vs. missing skills, determines suitability, and provides a clear recommendation of the single best job fit with supporting logic and next-step actions.

### Step 2: Documentation Agent
* **Role**: Documentation Agent
* **Inputs**: The raw evaluation results from the analysis agent.
* **Execution**: Re-organizes the findings into a formal report, injecting standardized templates (such as user profile tables, job suitability matrix, recommendation summaries, gap analyses, and step-by-step roadmap guides) and outputting a clean markdown layout.

---

## Outputs and Exports

Generated reports follow a professional standard including:
1. **Application Header**: Identifying the document as a formal output of "CareerFit AI – Career Intelligence System".
2. **User Profile**: A clean table summarizing user details, current experience, and competencies.
3. **Job Suitability Matrix**: A tabular comparison of all evaluated roles, listing required skills, matches, gaps, and fit rating.
4. **Final Recommendation**: Highlighting the single best role and why it offers the highest chance of success.
5. **Skill Gap Analysis**: Highlighting specific missing skills that require attention.
6. **Actionable Roadmap**: A 3-to-5 point structured learning plan to prepare the user for their target role.

All PDF exports use ReportLab to produce styled, printer-ready documents utilizing a clean layout with custom Times New Roman typography.
