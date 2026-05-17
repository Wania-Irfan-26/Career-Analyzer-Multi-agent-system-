from crewai import Task, Agent, Crew, LLM
from dotenv import load_dotenv
import os

# -----------------User Data ---------------------

user_name = input("Enter your name: ")
print("Hello,",user_name)
print("Enter the required data fo Career Evauation.")

user_goal = input("Enter your Goal: ")
user_exp = input("Enter your Experience Level[Entry-Level/Intermediate/Expert]: ")

skill_num = int(input("Enter number of Skills you want to add: "))
user_skill = []
for x in range(1,skill_num+1):
    print("Skill no.", x)
    skill = input("Enter:")
    user_skill.append(skill)

job_rolls = []
job_num = int(input("Enter the number of desired Job rolls you want to add."))
for y in range(1,job_num+1):
    print("Job Role no.", y)
    job = input("Enter:")
    job_rolls.append(job)

#=========LLM===========

load_dotenv()

my_llm = LLM(
    model = "openai/gpt-4o-mini",
    api_key = os.getenv("OPENAI_API_KEY")
)

#===========Agent==============

#--Career Analysis Agent---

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
    llm=my_llm
)


#----Document Organizer--------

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
    llm=my_llm
)


#===============Task=================
analysis_agent_task = Task(
    description=f"""
You are a professional Career Analysis Agent.

You are given a COMPLETE user profile and a list of desired job roles.
Your responsibility is to ANALYZE and COMPARE each job role logically.

====================
USER PROFILE
====================
Name: {user_name}
Career Goal: {user_goal}
Experience Level: {user_exp}
Current Skills: {user_skill}

====================
JOB ROLES TO EVALUATE
====================
{job_rolls}

====================
YOUR TASK
====================

For EACH job role, do the following:

1. Identify the KEY SKILLS typically required for the role.
2. Compare required skills with the user's current skills.
3. Clearly identify:
   - Matching Skills
   - Missing Skills
4. Decide suitability as ONE of:
   - Good Fit
   - Partial Fit
   - Poor Fit
5. Give 1–2 short, factual reasons for the decision.

After evaluating all roles:

6. Recommend ONE BEST job role for the user.
7. Explain WHY this role is best based on:
   - Skills match
   - Experience level
   - Career goal
8. Identify SKILL GAPS for the recommended role.
9. Suggest a FOCUSED learning roadmap (3–5 points).

====================
IMPORTANT RULES
====================
- Be realistic and professional
- Do NOT exaggerate skills
- Do NOT ignore missing skills
- Keep explanations concise
- Do NOT format the output heavily (no markdown, no tables)
- Output should be structured but RAW (for the documentation agent)

""",
    expected_output="""
A clear, structured career analysis containing:
- Per-job skill comparison
- Suitability decision for each role
- One best job recommendation
- Skill gaps
- Learning roadmap
""",
    agent=analysis_agent
)


doc_agent_task = Task(
    description="""
You are a Documentation Agent responsible for creating a PROFESSIONAL career report.

At the VERY TOP of the document, add:

Application Name that is:
CareerFit AI – Career Intelligence System

and Motto:
"Making informed career decisions through intelligent analysis."

====================
Focus on this DOCUMENT STRUCTURE
====================

Format the document in MARKDOWN with the following sections:

1. Application Header (Name + Motto)
2. User Profile(Write in the form of table)
   - Name
   - Career Goal
   - Experience Level
   - Skills (bullet list)

3. Job Role Evaluation (FOR EACH ROLE)
   - Present comparison using a TABLE with columns:
     | Job Role | Required Skills | Matching Skills | Missing Skills | Suitability |

4. Best Job Recommendation
   - Recommended Role
   - Why it fits the user (bullet points)

5. Skill Gap Analysis
   - Clearly list missing or weak skills

6. Learning Roadmap
   - 3–5 concise, actionable learning steps

====================
FORMATTING RULES
====================
- Use markdown headings (##, ###)
- Use tables for comparisons
- Use bullet points where appropriate
- Do NOT add new analysis
- Do NOT remove any user-provided data
- Ensure text is readable and professional

Your output must be a COMPLETE markdown document ready to be saved.and must also be perfect report even after converting to pdf.
""",
    expected_output="A clean, professional markdown career analysis report with tables and structured sections.",
    agent=doc_agent
)


#===============Crew===================
analysis_agent_crew = Crew(
    agents = [analysis_agent, doc_agent],
    tasks = [analysis_agent_task, doc_agent_task]
)

#==========Output================

result = analysis_agent_crew.kickoff()
print("==============Output============")
print(result)
file_data = result.tasks_output[1].raw

os.makedirs("output_career_analyzer", exist_ok=True)

with open("output_career_analyzer/career_analysis.md", "w", encoding="utf-8") as f:
    f.write(file_data)
