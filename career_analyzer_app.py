import streamlit as st
import os
from datetime import datetime
from crewai import Task, Agent, Crew, LLM
from dotenv import load_dotenv
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from io import BytesIO
import re

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Career Analyzer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'analysis_complete' not in st.session_state:
    st.session_state.analysis_complete = False
if 'analysis_result' not in st.session_state:
    st.session_state.analysis_result = None
if 'user_data' not in st.session_state:
    st.session_state.user_data = {}
if 'theme' not in st.session_state:
    st.session_state.theme = 'Light'

# Theme configurations
THEMES = {
    'Light': {
        'primary': '#1E3A8A',        # Deep blue
        'secondary': '#3B82F6',      # Medium blue
        'accent': '#2563EB',         # Blue for buttons
        'background': '#FFFFFF',     # White background
        'surface': '#F8FAFC',        # Light gray surface
        'text': '#000000',           # Black text
        'text_secondary': '#4B5563', # Gray secondary text
        'border': '#E5E7EB',         # Light border
        'button_text': '#FFFFFF',    # White text on buttons
        'button_bg': '#2563EB',      # Blue button background
        'button_hover': '#1D4ED8'    # Darker blue on hover
    },
    'Dark': {
        'primary': '#60A5FA',        # Light blue for dark theme
        'secondary': '#93C5FD',      # Lighter blue
        'accent': '#3B82F6',         # Blue accent
        'background': '#111827',     # Dark background
        'surface': '#1F2937',        # Dark surface
        'text': '#FFFFFF',           # White text
        'text_secondary': '#D1D5DB', # Light gray secondary text
        'border': '#374151',         # Dark border
        'button_text': '#FFFFFF',    # White text on buttons
        'button_bg': '#3B82F6',      # Blue button background
        'button_hover': '#2563EB'    # Darker blue on hover
    }
}

def get_theme_css(theme_name):
    """Generate CSS based on selected theme"""
    theme = THEMES[theme_name]
    
    if theme_name == 'Light':
        return f"""
        <style>
            /* Global styling */
            .stApp {{
                background-color: {theme['background']};
                color: {theme['text']};
            }}
            
            .main .block-container {{
                padding-top: 2rem;
                padding-bottom: 2rem;
                max-width: 1200px;
            }}
            
            /* Header styling */
            .main-header {{
                font-size: 2.5rem;
                font-weight: 700;
                color: {theme['primary']};
                text-align: center;
                margin-bottom: 0.5rem;
                letter-spacing: -0.02em;
            }}
            
            .main-subtitle {{
                font-size: 1.1rem;
                color: {theme['text_secondary']};
                text-align: center;
                margin-bottom: 3rem;
                font-weight: 400;
            }}
            
            /* Section headers */
            .section-header {{
                font-size: 1.3rem;
                font-weight: 600;
                color: {theme['primary']};
                margin: 2rem 0 1rem 0;
                padding-bottom: 0.5rem;
                border-bottom: 2px solid {theme['border']};
            }}
            
            /* Cards */
            .info-card {{
                background-color: {theme['surface']};
                padding: 1.5rem;
                border-radius: 12px;
                border: 1px solid {theme['border']};
                margin: 1rem 0;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            }}
            
            .summary-card {{
                background-color: {theme['button_bg']};
                color: {theme['button_text']};
                padding: 1.2rem;
                border-radius: 8px;
                border-left: 4px solid {theme['primary']};
                margin: 0.5rem 0;
            }}
            
            /* All Buttons - Primary and Secondary */
            .stButton > button {{
                background-color: {theme['button_bg']} !important;
                color: {theme['button_text']} !important;
                border: none !important;
                border-radius: 8px !important;
                padding: 0.75rem 2rem !important;
                font-size: 1rem !important;
                font-weight: 600 !important;
                transition: all 0.3s ease !important;
                box-shadow: 0 4px 6px -1px rgba(59, 130, 246, 0.3) !important;
            }}
            
            .stButton > button:hover {{
                background-color: {theme['button_hover']} !important;
                color: {theme['button_text']} !important;
                transform: translateY(-2px) !important;
                box-shadow: 0 8px 15px -3px rgba(59, 130, 246, 0.4) !important;
            }}
            
            /* Form Submit Buttons (Add Skill, Add Role) */
            .stForm button {{
                background-color: {theme['button_bg']} !important;
                color: {theme['button_text']} !important;
                border: none !important;
                border-radius: 6px !important;
                padding: 0.5rem 1rem !important;
                font-size: 0.9rem !important;
                font-weight: 600 !important;
            }}
            
            .stForm button:hover {{
                background-color: {theme['button_hover']} !important;
                color: {theme['button_text']} !important;
            }}
            
            /* Theme Dropdown */
            .stSelectbox > div > div > div {{
                background-color: {theme['button_bg']} !important;
                color: {theme['button_text']} !important;
                border: 2px solid {theme['button_bg']} !important;
                border-radius: 6px !important;
            }}
            
            .stSelectbox > div > div > div > div {{
                color: {theme['button_text']} !important;
            }}
            
            /* Theme Dropdown Arrow */
            .stSelectbox > div > div > svg {{
                fill: {theme['button_text']} !important;
            }}
            
            /* Input styling */
            .stTextInput > div > div > input,
            .stTextArea > div > div > textarea {{
                background-color: {theme['background']} !important;
                color: {theme['text']} !important;
                border: 2px solid {theme['border']} !important;
                border-radius: 8px !important;
                padding: 0.75rem !important;
                font-size: 0.95rem !important;
            }}
            
            .stTextInput > div > div > input:focus,
            .stTextArea > div > div > textarea:focus {{
                border-color: {theme['accent']} !important;
                box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
            }}
            
            /* Labels */
            .stTextInput label, .stTextArea label {{
                color: {theme['text']} !important;
                font-weight: 500 !important;
            }}
            
            .stSelectbox label {{
                color: {theme['text']} !important;
                font-weight: 600 !important;
            }}
            
            /* Skills and roles display */
            .skill-tag, .role-tag {{
                display: inline-block;
                background-color: {theme['accent']};
                color: {theme['button_text']};
                padding: 0.4rem 0.8rem;
                margin: 0.2rem;
                border-radius: 20px;
                font-size: 0.85rem;
                font-weight: 500;
                border: 1px solid {theme['border']};
            }}
            
            /* Results section */
            .results-container {{
                background-color: {theme['surface']};
                color: {theme['text']};
                border-radius: 12px;
                padding: 2rem;
                margin: 2rem 0;
                border: 1px solid {theme['border']};
                box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
            }}
            
            /* Progress indicator */
            .progress-step {{
                display: flex;
                align-items: center;
                margin: 1rem 0;
                padding: 1rem;
                background-color: {theme['surface']};
                color: {theme['text']};
                border-radius: 8px;
                border-left: 4px solid #10b981;
            }}
            
            /* Sidebar styling */
            .css-1d391kg {{
                background-color: {theme['button_bg']} !important;
                border-right: 1px solid {theme['border']} !important;
            }}
            
            .css-1d391kg .stMarkdown {{
                color: {theme['button_text']} !important;
            }}
            
            .css-1d391kg h3 {{
                color: {theme['button_text']} !important;
            }}
            
            .css-1d391kg p {{
                color: {theme['button_text']} !important;
            }}
            
            .css-1d391kg li {{
                color: {theme['button_text']} !important;
            }}
            
            .css-1d391kg strong {{
                color: {theme['button_text']} !important;
            }}
            
            /* Radio buttons */
            .stRadio > div {{
                color: {theme['text']} !important;
            }}
            
            /* Success/Warning/Error messages */
            .stSuccess {{
                background-color: rgba(34, 197, 94, 0.1) !important;
                color: {theme['text']} !important;
                border: 1px solid rgba(34, 197, 94, 0.3) !important;
            }}
            
            .stWarning {{
                background-color: rgba(251, 191, 36, 0.1) !important;
                color: {theme['text']} !important;
                border: 1px solid rgba(251, 191, 36, 0.3) !important;
            }}
            
            .stError {{
                background-color: rgba(239, 68, 68, 0.1) !important;
                color: {theme['text']} !important;
                border: 1px solid rgba(239, 68, 68, 0.3) !important;
            }}
            
            /* Hide Streamlit elements */
            #MainMenu {{visibility: hidden;}}
            footer {{visibility: hidden;}}
            header {{visibility: hidden;}}
        </style>
        """
    else:
        # Dark theme CSS (unchanged)
        return f"""
        <style>
            /* Global styling */
            .stApp {{
                background-color: {theme['background']};
                color: {theme['text']};
            }}
            
            .main .block-container {{
                padding-top: 2rem;
                padding-bottom: 2rem;
                max-width: 1200px;
            }}
            
            /* Header styling */
            .main-header {{
                font-size: 2.5rem;
                font-weight: 700;
                color: {theme['primary']};
                text-align: center;
                margin-bottom: 0.5rem;
                letter-spacing: -0.02em;
            }}
            
            .main-subtitle {{
                font-size: 1.1rem;
                color: {theme['text_secondary']};
                text-align: center;
                margin-bottom: 3rem;
                font-weight: 400;
            }}
            
            /* Section headers */
            .section-header {{
                font-size: 1.3rem;
                font-weight: 600;
                color: {theme['primary']};
                margin: 2rem 0 1rem 0;
                padding-bottom: 0.5rem;
                border-bottom: 2px solid {theme['border']};
            }}
            
            /* Cards */
            .info-card {{
                background-color: {theme['surface']};
                padding: 1.5rem;
                border-radius: 12px;
                border: 1px solid {theme['border']};
                margin: 1rem 0;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            }}
            
            .summary-card {{
                background-color: {theme['surface']};
                color: {theme['text']};
                padding: 1.2rem;
                border-radius: 8px;
                border-left: 4px solid {theme['accent']};
                margin: 0.5rem 0;
            }}
            
            /* Buttons */
            .stButton > button {{
                background-color: {theme['button_bg']} !important;
                color: {theme['button_text']} !important;
                border: none !important;
                border-radius: 8px !important;
                padding: 0.75rem 2rem !important;
                font-size: 1rem !important;
                font-weight: 600 !important;
                transition: all 0.3s ease !important;
                box-shadow: 0 4px 6px -1px rgba(59, 130, 246, 0.3) !important;
            }}
            
            .stButton > button:hover {{
                background-color: {theme['button_hover']} !important;
                color: {theme['button_text']} !important;
                transform: translateY(-2px) !important;
                box-shadow: 0 8px 15px -3px rgba(59, 130, 246, 0.4) !important;
            }}
            
            /* Form Submit Buttons */
            .stForm button {{
                background-color: {theme['button_bg']} !important;
                color: {theme['button_text']} !important;
                border: none !important;
                border-radius: 6px !important;
                padding: 0.5rem 1rem !important;
                font-size: 0.9rem !important;
                font-weight: 600 !important;
            }}
            
            .stForm button:hover {{
                background-color: {theme['button_hover']} !important;
                color: {theme['button_text']} !important;
            }}
            
            /* Input styling */
            .stTextInput > div > div > input,
            .stTextArea > div > div > textarea,
            .stSelectbox > div > div > select {{
                background-color: {theme['background']} !important;
                color: {theme['text']} !important;
                border: 2px solid {theme['border']} !important;
                border-radius: 8px !important;
                padding: 0.75rem !important;
                font-size: 0.95rem !important;
            }}
            
            .stTextInput > div > div > input:focus,
            .stTextArea > div > div > textarea:focus {{
                border-color: {theme['accent']} !important;
                box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
            }}
            
            /* Labels */
            .stTextInput label, .stTextArea label, .stSelectbox label {{
                color: {theme['text']} !important;
                font-weight: 500 !important;
            }}
            
            /* Skills and roles display */
            .skill-tag, .role-tag {{
                display: inline-block;
                background-color: {theme['accent']};
                color: {theme['button_text']};
                padding: 0.4rem 0.8rem;
                margin: 0.2rem;
                border-radius: 20px;
                font-size: 0.85rem;
                font-weight: 500;
                border: 1px solid {theme['border']};
            }}
            
            /* Results section */
            .results-container {{
                background-color: {theme['surface']};
                color: {theme['text']};
                border-radius: 12px;
                padding: 2rem;
                margin: 2rem 0;
                border: 1px solid {theme['border']};
                box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
            }}
            
            /* Progress indicator */
            .progress-step {{
                display: flex;
                align-items: center;
                margin: 1rem 0;
                padding: 1rem;
                background-color: {theme['surface']};
                color: {theme['text']};
                border-radius: 8px;
                border-left: 4px solid #10b981;
            }}
            
            /* Sidebar styling */
            .css-1d391kg {{
                background-color: {theme['surface']} !important;
                border-right: 1px solid {theme['border']} !important;
            }}
            
            .css-1d391kg .stMarkdown {{
                color: {theme['text']} !important;
            }}
            
            .css-1d391kg h3 {{
                color: {theme['primary']} !important;
            }}
            
            /* Radio buttons */
            .stRadio > div {{
                color: {theme['text']} !important;
            }}
            
            /* Success/Warning/Error messages */
            .stSuccess {{
                background-color: rgba(34, 197, 94, 0.1) !important;
                color: {theme['text']} !important;
                border: 1px solid rgba(34, 197, 94, 0.3) !important;
            }}
            
            .stWarning {{
                background-color: rgba(251, 191, 36, 0.1) !important;
                color: {theme['text']} !important;
                border: 1px solid rgba(251, 191, 36, 0.3) !important;
            }}
            
            .stError {{
                background-color: rgba(239, 68, 68, 0.1) !important;
                color: {theme['text']} !important;
                border: 1px solid rgba(239, 68, 68, 0.3) !important;
            }}
            
            /* Hide Streamlit elements */
            #MainMenu {{visibility: hidden;}}
            footer {{visibility: hidden;}}
            header {{visibility: hidden;}}
        </style>
        """

def initialize_llm():
    """Initialize the LLM with API key from environment"""
    try:
        return LLM(
            model="openai/gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY")
        )
    except Exception as e:
        st.error(f"Failed to initialize AI model: {str(e)}")
        return None

def create_agents(llm):
    """Create the CrewAI agents"""
    analysis_agent = Agent(
        role="Career Analysis Agent",
        goal=(
            "Evaluate job roles against a person's profile and determine "
            "which roles are most suitable, realistic, and beneficial long-term."
        ),
        backstory=(
            "You are a professional career analyst. You evaluate jobs based on:\n"
            "- The person's current skills and their depth\n"
            "- Experience level (entry, intermediate, expert)\n"
            "- Career goal and direction\n"
            "- Learning curve and risk level\n"
            "- Long-term growth potential\n\n"
            "You do NOT blindly recommend jobs. "
            "You may reject roles that are unrealistic for now."
        ),
        llm=llm
    )

    doc_agent = Agent(
        role="Documentation Agent",
        goal="Transform raw career analysis into a clean, structured, professional report.",
        backstory=(
            "You specialize in organizing information clearly. Your responsibility is to:\n"
            "- Remove repetition and fluff\n"
            "- Improve clarity and readability\n"
            "- Use proper markdown headings, bullet points, and tables where useful\n"
            "- Ensure the document looks professional and well-structured\n"
            "- Do NOT add new analysis, only organize what is given"
        ),
        llm=llm
    )
    
    return analysis_agent, doc_agent

def create_tasks(user_data, analysis_agent, doc_agent):
    """Create the CrewAI tasks with user data"""
    analysis_task = Task(
        description=f"""
You are given a person's profile and a list of desired job roles.

Job Roles to Evaluate:
{user_data['job_roles']}

Person Profile:
- Name: {user_data['name']}
- Goal: {user_data['goal']}
- Experience Level: {user_data['experience']}
- Current Skills: {user_data['skills']}

For EACH job role:
1. Identify the key skills typically required for the role.
2. Compare those skills with the person's current skill set.
3. Decide role suitability as ONE of:
   - Good Fit
   - Partial Fit
   - Poor Fit
4. Briefly explain the decision (2–3 short bullet points).

Then:
- Clearly recommend ONE best job role.
- Explain why it is the best choice.
- Identify missing or weak skills for the recommended role.
- Suggest 3–5 focused next learning steps.

Be realistic, concise, and professional.
""",
        expected_output="""
A structured analysis covering:
- Suitability decision for each job role
- Clear best-job recommendation
- Skill gap for the recommended role
- Focused learning suggestions

Avoid long paragraphs. Use short bullets.
""",
        agent=analysis_agent
    )

    doc_task = Task(
        description="""
You will receive raw career analysis content.

Your task:
- Convert it into a professional markdown document.
- Use:
  - Clear headings
  - Bullet points
  - Tables where helpful
- Ensure the document flows logically:
  1. User Profile
  2. Job Role Evaluation
  3. Final Recommendation
  4. Skill Gap
  5. Learning Roadmap

Do NOT add new insights or analysis.
Only improve structure and presentation.
""",
        expected_output="A clean, well-structured markdown career analysis report.",
        agent=doc_agent
    )
    
    return analysis_task, doc_task

def run_career_analysis(user_data):
    """Execute the CrewAI analysis with user data"""
    try:
        # Initialize LLM
        llm = initialize_llm()
        if not llm:
            return None, "Failed to initialize AI model"
        
        # Create agents
        analysis_agent, doc_agent = create_agents(llm)
        
        # Create tasks
        analysis_task, doc_task = create_tasks(user_data, analysis_agent, doc_agent)
        
        # Create and run crew
        crew = Crew(
            agents=[analysis_agent, doc_agent],
            tasks=[analysis_task, doc_task]
        )
        
        result = crew.kickoff()
        return result, None
        
    except Exception as e:
        return None, f"Analysis failed: {str(e)}"

def save_report(content, user_name):
    """Save the report to a markdown file"""
    try:
        os.makedirs("output_career_analyzer", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output_career_analyzer/career_analysis_{user_name}_{timestamp}.md"
        
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        
        return filename
    except Exception as e:
        st.error(f"Failed to save report: {str(e)}")
        return None

def create_pdf_report(content, user_name):
    """Create a clean, professional PDF version of the report"""
    try:
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer, 
            pagesize=A4, 
            topMargin=72, 
            bottomMargin=72,
            leftMargin=72,
            rightMargin=72
        )
        
        styles = getSampleStyleSheet()
        
        # Custom styles with Times New Roman, 12pt
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontName='Times-Bold',
            fontSize=18,
            spaceAfter=24,
            spaceBefore=12,
            textColor=HexColor('#1e3a8a'),
            alignment=1,  # Center alignment
            leading=22
        )
        
        heading1_style = ParagraphStyle(
            'CustomHeading1',
            parent=styles['Heading1'],
            fontName='Times-Bold',
            fontSize=14,
            spaceAfter=12,
            spaceBefore=18,
            textColor=HexColor('#1e40af'),
            leading=16
        )
        
        heading2_style = ParagraphStyle(
            'CustomHeading2',
            parent=styles['Heading2'],
            fontName='Times-Bold',
            fontSize=13,
            spaceAfter=8,
            spaceBefore=12,
            textColor=HexColor('#374151'),
            leading=15
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontName='Times-Roman',
            fontSize=12,
            spaceAfter=6,
            spaceBefore=3,
            leading=14,
            textColor=HexColor('#000000')
        )
        
        bullet_style = ParagraphStyle(
            'CustomBullet',
            parent=styles['Normal'],
            fontName='Times-Roman',
            fontSize=12,
            spaceAfter=4,
            spaceBefore=2,
            leftIndent=20,
            bulletIndent=10,
            leading=14,
            textColor=HexColor('#000000')
        )
        
        # Start building the story
        story = []
        
        # Add title
        story.append(Paragraph("Career Analysis Report", title_style))
        story.append(Spacer(1, 24))
        
        # Process markdown content and clean it
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                story.append(Spacer(1, 6))
                continue
            
            # Remove markdown formatting characters
            clean_line = line
            
            # Handle headers (remove # symbols and make bold)
            if line.startswith('### '):
                clean_text = line[4:].strip()
                story.append(Paragraph(clean_text, heading2_style))
            elif line.startswith('## '):
                clean_text = line[3:].strip()
                story.append(Paragraph(clean_text, heading1_style))
            elif line.startswith('# '):
                clean_text = line[2:].strip()
                story.append(Paragraph(clean_text, title_style))
            
            # Handle bullet points (remove - or * and format as bullets)
            elif line.startswith('- ') or line.startswith('* '):
                clean_text = line[2:].strip()
                # Remove any remaining markdown formatting
                clean_text = clean_text.replace('**', '').replace('*', '').replace('`', '')
                story.append(Paragraph(f"• {clean_text}", bullet_style))
            
            # Handle numbered lists
            elif re.match(r'^\d+\. ', line):
                clean_text = re.sub(r'^\d+\. ', '', line).strip()
                clean_text = clean_text.replace('**', '').replace('*', '').replace('`', '')
                story.append(Paragraph(clean_text, bullet_style))
            
            # Handle bold text (remove ** and make bold in PDF)
            elif '**' in line:
                # Convert **text** to <b>text</b> for PDF
                clean_text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', line)
                clean_text = clean_text.replace('*', '').replace('`', '')
                story.append(Paragraph(clean_text, normal_style))
            
            # Handle horizontal rules (skip them)
            elif line.startswith('---') or line.startswith('___'):
                story.append(Spacer(1, 12))
                continue
            
            # Regular text
            else:
                if line and not line.startswith('#'):
                    clean_text = line.replace('**', '').replace('*', '').replace('`', '')
                    # Skip empty lines and markdown artifacts
                    if clean_text and clean_text not in ['---', '___', '```']:
                        story.append(Paragraph(clean_text, normal_style))
        
        # Add footer with generation info
        story.append(Spacer(1, 36))
        footer_style = ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontName='Times-Italic',
            fontSize=10,
            textColor=HexColor('#666666'),
            alignment=1
        )
        
        generation_date = datetime.now().strftime('%B %d, %Y at %I:%M %p')
        story.append(Paragraph(f"Report generated on {generation_date}", footer_style))
        story.append(Paragraph("AI Career Analyzer - Professional Career Intelligence Platform", footer_style))
        
        # Build PDF
        doc.build(story)
        
        # Get PDF data
        buffer.seek(0)
        return buffer.getvalue()
        
    except Exception as e:
        st.error(f"Failed to generate PDF: {str(e)}")
        return None

def main():
    # Apply theme CSS
    st.markdown(get_theme_css(st.session_state.theme), unsafe_allow_html=True)
    
    # Theme selector in top-right corner
    col_header, col_theme = st.columns([4, 1])
    
    with col_header:
        # Header
        st.markdown('<div class="main-header">🎯 AI Career Analyzer</div>', unsafe_allow_html=True)
        st.markdown('<div class="main-subtitle">Intelligent career path analysis powered by advanced AI</div>', unsafe_allow_html=True)
    
    with col_theme:
        st.markdown("**Theme**")
        theme_choice = st.selectbox(
            "Select Theme",
            ["Light", "Dark"],
            index=0 if st.session_state.theme == "Light" else 1,
            key="theme_selector",
            label_visibility="collapsed"
        )
        
        if theme_choice != st.session_state.theme:
            st.session_state.theme = theme_choice
            st.rerun()

    # Sidebar with information
    with st.sidebar:
        st.markdown("### 📋 About This Tool")
        st.markdown("""
        Our AI Career Analyzer provides comprehensive career guidance through:
        
        **🔍 Deep Analysis**
        - Role compatibility assessment
        - Skill gap identification
        - Market demand evaluation
        
        **📊 Personalized Insights**
        - Tailored recommendations
        - Learning roadmaps
        - Career progression paths
        
        **📄 Professional Reports**
        - Detailed analysis documents
        - PDF export capability
        - Actionable next steps
        """)
        
        st.markdown("---")
        
        st.markdown("### 🚀 How It Works")
        st.markdown("""
        1. **Profile Setup** - Enter your details
        2. **Skills Input** - Add your capabilities
        3. **Role Selection** - Choose target positions
        4. **AI Analysis** - Get intelligent evaluation
        5. **Results & Export** - Download your report
        """)

    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # User Profile Section
        st.markdown('<div class="section-header">👤 Personal Profile</div>', unsafe_allow_html=True)
        
        with st.container():
            user_name = st.text_input(
                "Full Name",
                placeholder="Enter your full name",
                help="This will be used in your personalized career report"
            )
            
            user_goal = st.text_area(
                "Career Objective",
                placeholder="Describe your career goals, aspirations, and what you want to achieve in your professional journey...",
                height=120,
                help="Be specific about your career direction, industry preferences, and long-term objectives"
            )
            
            user_experience = st.selectbox(
                "Experience Level",
                ["Entry-Level", "Intermediate", "Expert"],
                help="Select your current professional experience level"
            )

        # Skills Section
        st.markdown('<div class="section-header">🛠️ Skills & Competencies</div>', unsafe_allow_html=True)
        
        # Initialize skills in session state
        if 'skills_list' not in st.session_state:
            st.session_state.skills_list = []
        
        # Individual skill addition only
        with st.form("skill_form", clear_on_submit=True):
            col_skill, col_btn = st.columns([3, 1])
            with col_skill:
                new_skill = st.text_input("Add a skill", placeholder="e.g., Python Programming", key="skill_input")
            with col_btn:
                add_skill_btn = st.form_submit_button("Add Skill", type="secondary")
            
            # Add skill when form is submitted (Enter key or button click)
            if add_skill_btn and new_skill and new_skill not in st.session_state.skills_list:
                st.session_state.skills_list.append(new_skill)
                st.rerun()
        
        # Display current skills
        if st.session_state.skills_list:
            st.write("**Your Skills:**")
            skills_html = ""
            for i, skill in enumerate(st.session_state.skills_list):
                skills_html += f'<span class="skill-tag">{skill}</span>'
            st.markdown(skills_html, unsafe_allow_html=True)
            
            # Remove skills
            if st.button("Clear All Skills", type="secondary"):
                st.session_state.skills_list = []
                st.rerun()
            
            user_skills = st.session_state.skills_list
        else:
            user_skills = []
            st.caption("No skills added yet")

        # Job Roles Section
        st.markdown('<div class="section-header">💼 Target Job Roles</div>', unsafe_allow_html=True)
        
        # Initialize roles in session state
        if 'roles_list' not in st.session_state:
            st.session_state.roles_list = []
        
        # Individual role addition only
        with st.form("role_form", clear_on_submit=True):
            col_role, col_btn_role = st.columns([3, 1])
            with col_role:
                new_role = st.text_input("Add a job role", placeholder="e.g., Data Scientist", key="role_input")
            with col_btn_role:
                add_role_btn = st.form_submit_button("Add Role", type="secondary")
            
            # Add role when form is submitted (Enter key or button click)
            if add_role_btn and new_role and new_role not in st.session_state.roles_list:
                st.session_state.roles_list.append(new_role)
                st.rerun()
        
        # Display current roles
        if st.session_state.roles_list:
            st.write("**Target Roles:**")
            roles_html = ""
            for role in st.session_state.roles_list:
                roles_html += f'<span class="role-tag">{role}</span>'
            st.markdown(roles_html, unsafe_allow_html=True)
            
            # Remove roles
            if st.button("Clear All Roles", type="secondary"):
                st.session_state.roles_list = []
                st.rerun()
            
            job_roles = st.session_state.roles_list
        else:
            job_roles = []
            st.caption("No roles added yet")

    with col2:
        # Summary Panel
        st.markdown('<div class="section-header">📊 Analysis Summary</div>', unsafe_allow_html=True)
        
        # Profile completeness
        profile_complete = bool(user_name and user_goal and user_skills and job_roles)
        
        summary_data = {
            "Name": user_name or "Not provided",
            "Experience": user_experience,
            "Career Goal": "✅ Provided" if user_goal else "❌ Missing",
            "Skills": f"{len(user_skills)} skills added",
            "Target Roles": f"{len(job_roles)} roles selected"
        }
        
        for key, value in summary_data.items():
            st.markdown(f'<div class="summary-card"><strong>{key}:</strong> {value}</div>', unsafe_allow_html=True)
        
        # Readiness indicator
        if profile_complete:
            st.success("✅ Profile Complete - Ready for Analysis!")
        else:
            missing_items = []
            if not user_name: missing_items.append("Name")
            if not user_goal: missing_items.append("Career Goal")
            if not user_skills: missing_items.append("Skills")
            if not job_roles: missing_items.append("Target Roles")
            
            st.warning(f"⚠️ Missing: {', '.join(missing_items)}")

    # Analysis Section
    st.markdown('<div class="section-header">🔍 Career Analysis</div>', unsafe_allow_html=True)
    
    # Analysis button
    col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
    with col_btn2:
        analyze_button = st.button(
            "🚀 Analyze Career Path",
            disabled=not profile_complete,
            type="primary",
            use_container_width=True
        )

    # Run Analysis
    if analyze_button and profile_complete:
        user_data = {
            'name': user_name,
            'goal': user_goal,
            'experience': user_experience,
            'skills': user_skills,
            'job_roles': job_roles
        }
        
        # Store user data in session state
        st.session_state.user_data = user_data
        
        # Progress indicator
        progress_container = st.container()
        with progress_container:
            st.markdown('<div class="progress-step">🔄 Initializing AI analysis...</div>', unsafe_allow_html=True)
            
        with st.spinner("🤖 AI is analyzing your career profile... This may take a few moments."):
            result, error = run_career_analysis(user_data)
        
        progress_container.empty()
        
        if error:
            st.error(f"❌ Analysis failed: {error}")
        elif result:
            st.session_state.analysis_result = result
            st.session_state.analysis_complete = True
            st.success("✅ Analysis completed successfully!")
            st.rerun()

    # Display Results
    if st.session_state.analysis_complete and st.session_state.analysis_result:
        st.markdown('<div class="section-header">📊 Your Complete Career Analysis Report</div>', unsafe_allow_html=True)
        
        # Get both raw analysis and formatted report
        raw_analysis = st.session_state.analysis_result.tasks_output[0].raw
        formatted_report = st.session_state.analysis_result.tasks_output[1].raw
        
        # Display the complete formatted report in a professional container
        st.markdown('<div class="results-container">', unsafe_allow_html=True)
        st.markdown("### 📋 Executive Summary")
        st.markdown("This comprehensive analysis evaluates your career profile against your target roles and provides actionable insights for your professional development.")
        st.markdown("---")
        
        # Display the full formatted report
        st.markdown(formatted_report)
        
        # Additional insights section
        st.markdown("---")
        st.markdown("### � Deatailed Analysis")
        with st.expander("View Raw Analysis Details", expanded=False):
            st.markdown(raw_analysis)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Export Section
        st.markdown('<div class="section-header">💾 Export & Management Options</div>', unsafe_allow_html=True)
        
        col_export1, col_export2, col_export3, col_export4 = st.columns(4)
        
        with col_export1:
            # Save to file
            if st.button("💾 Save to File", type="secondary", use_container_width=True):
                filename = save_report(formatted_report, st.session_state.user_data['name'].replace(" ", "_"))
                if filename:
                    st.success(f"✅ Report saved as: `{filename}`")
        
        with col_export2:
            # Download markdown
            st.download_button(
                label="� Download MDd",
                data=formatted_report,
                file_name=f"career_analysis_{st.session_state.user_data['name'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.md",
                mime="text/markdown",
                type="primary",
                use_container_width=True
            )
        
        with col_export3:
            # Download PDF
            pdf_data = create_pdf_report(formatted_report, st.session_state.user_data['name'])
            if pdf_data:
                st.download_button(
                    label="📑 Download PDF",
                    data=pdf_data,
                    file_name=f"career_analysis_{st.session_state.user_data['name'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.pdf",
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )
        
        with col_export4:
            # Clear all data
            if st.button("🗑️ Clear All", type="secondary", use_container_width=True):
                # Clear all session state data
                st.session_state.analysis_complete = False
                st.session_state.analysis_result = None
                st.session_state.user_data = {}
                if 'skills_list' in st.session_state:
                    st.session_state.skills_list = []
                if 'roles_list' in st.session_state:
                    st.session_state.roles_list = []
                st.success("✅ All data cleared successfully!")
                st.rerun()
        
        # Additional options
        st.markdown("---")
        col_reset1, col_reset2 = st.columns(2)
        
        with col_reset1:
            if st.button("🔄 Start New Analysis (Keep Profile)", type="secondary", use_container_width=True):
                st.session_state.analysis_complete = False
                st.session_state.analysis_result = None
                st.success("✅ Ready for new analysis with existing profile!")
                st.rerun()
        
        with col_reset2:
            if st.button("📊 View Analysis Summary", type="secondary", use_container_width=True):
                st.info(f"""
                **Analysis Summary:**
                - **User:** {st.session_state.user_data.get('name', 'N/A')}
                - **Experience Level:** {st.session_state.user_data.get('experience', 'N/A')}
                - **Skills Analyzed:** {len(st.session_state.user_data.get('skills', []))}
                - **Roles Evaluated:** {len(st.session_state.user_data.get('job_roles', []))}
                - **Analysis Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
                """)
        
        # Report statistics
        st.markdown("---")
        st.markdown("### 📈 Report Statistics")
        col_stat1, col_stat2, col_stat3, col_stat4 = st.columns(4)
        
        with col_stat1:
            st.metric("Skills Evaluated", len(st.session_state.user_data.get('skills', [])))
        with col_stat2:
            st.metric("Roles Analyzed", len(st.session_state.user_data.get('job_roles', [])))
        with col_stat3:
            st.metric("Report Length", f"{len(formatted_report.split())} words")
        with col_stat4:
            st.metric("Analysis Depth", "Comprehensive")

    # Footer
    st.markdown("---")
    st.markdown(
        '<div style="text-align: center; color: #64748b; padding: 2rem 0;">'
        '🎯 AI Career Analyzer • Powered by Advanced AI Technology • Professional Career Intelligence Platform'
        '</div>',
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()