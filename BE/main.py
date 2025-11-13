from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import google.generativeai as genai
import pandas as pd
import json
import os
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Dict, Any, List, Optional, Union

# Load environment variables
load_dotenv()

app = FastAPI(title="Employee Analytics API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure Gemini
GEMINI_TOKEN = "AIzaSyBut1KgbRDxpq21RFar_VOr5N3fXNuxbSo"
if not GEMINI_TOKEN:
    raise ValueError("Please set GEMINI_TOKEN in .env file")

genai.configure(api_key=GEMINI_TOKEN)

# Load CSV data
df = pd.read_csv('employee_data.csv')

# Convert date column
df['join_date'] = pd.to_datetime(df['join_date'])

# Define proper Pydantic models for conversation history
class Message(BaseModel):
    role: str
    content: str
    sources: Optional[List[str]] = None
    isError: Optional[bool] = None

class ChatRequest(BaseModel):
    message: str
    conversation_history: List[Message] = []

class ChatResponse(BaseModel):
    response: str
    sources: List[str] = []

def calculate_kpis():
    """Calculate KPI metrics from CSV data"""
    return {
        "total_employees": len(df),
        "active_employees": len(df),
        "avg_hours": round(df['work_hours'].mean(), 1),
        "productivity_score": round(df['productivity_score'].mean(), 1)
    }

def generate_chart_data():
    """Generate chart data from CSV"""
    
    # Department Distribution
    dept_dist = df['department'].value_counts()
    
    return {
        "department_distribution": {
            "title": "Employee Distribution by Department",
            "type": "doughnut",
            "data": {
                "labels": dept_dist.index.tolist(),
                "datasets": [{
                    "data": dept_dist.values.tolist(),
                    "backgroundColor": ["#FF6384", "#36A2EB", "#FFCE56", "#4BC0C0", "#9966FF", "#FF9F40"]
                }]
            }
        },
        "attendance_trends": {
            "title": "Attendance Rate Distribution",
            "type": "bar",
            "data": {
                "labels": ["<90%", "90-95%", "95-97%", "97-99%", "99%+"],
                "datasets": [{
                    "label": "Number of Employees",
                    "data": [
                        len(df[df['attendance_rate'] < 90]),
                        len(df[(df['attendance_rate'] >= 90) & (df['attendance_rate'] < 95)]),
                        len(df[(df['attendance_rate'] >= 95) & (df['attendance_rate'] < 97)]),
                        len(df[(df['attendance_rate'] >= 97) & (df['attendance_rate'] < 99)]),
                        len(df[df['attendance_rate'] >= 99])
                    ],
                    "backgroundColor": "#36A2EB"
                }]
            }
        },
        "productivity_metrics": {
            "title": "Productivity Score by Department",
            "type": "bar",
            "data": {
                "labels": df['department'].unique().tolist(),
                "datasets": [{
                    "label": "Average Productivity Score",
                    "data": df.groupby('department')['productivity_score'].mean().round(1).tolist(),
                    "backgroundColor": "#4BC0C0"
                }]
            }
        },
        "work_hours_analysis": {
            "title": "Work Hours Distribution",
            "type": "bar",
            "data": {
                "labels": ["<35h", "35-38h", "38-41h", "41-44h", "44h+"],
                "datasets": [{
                    "label": "Number of Employees",
                    "data": [
                        len(df[df['work_hours'] < 35]),
                        len(df[(df['work_hours'] >= 35) & (df['work_hours'] < 38)]),
                        len(df[(df['work_hours'] >= 38) & (df['work_hours'] < 41)]),
                        len(df[(df['work_hours'] >= 41) & (df['work_hours'] < 44)]),
                        len(df[df['work_hours'] >= 44])
                    ],
                    "backgroundColor": "#9966FF"
                }]
            }
        },
        "performance_ratings": {
            "title": "Performance Ratings Distribution",
            "type": "bar",
            "data": {
                "labels": ["1-2", "2-3", "3-4", "4-5"],
                "datasets": [{
                    "label": "Number of Employees",
                    "data": [
                        len(df[df['performance_rating'] <= 2]),
                        len(df[(df['performance_rating'] > 2) & (df['performance_rating'] <= 3)]),
                        len(df[(df['performance_rating'] > 3) & (df['performance_rating'] <= 4)]),
                        len(df[df['performance_rating'] > 4])
                    ],
                    "backgroundColor": "#FF9F40"
                }]
            }
        },
        "remote_work_analysis": {
            "title": "Work Location Distribution",
            "type": "pie",
            "data": {
                "labels": ["Office", "Remote", "Hybrid"],
                "datasets": [{
                    "data": [
                        len(df[df['location'] == 'Office']),
                        len(df[df['location'] == 'Remote']),
                        len(df[df['location'] == 'Hybrid'])
                    ],
                    "backgroundColor": ["#FF6384", "#36A2EB", "#FFCE56"]
                }]
            }
        },
        "satisfaction_scores": {
            "title": "Employee Satisfaction by Department",
            "type": "bar",
            "data": {
                "labels": df['department'].unique().tolist(),
                "datasets": [{
                    "label": "Average Satisfaction Score",
                    "data": df.groupby('department')['satisfaction_score'].mean().round(2).tolist(),
                    "backgroundColor": "#4BC0C0"
                }]
            }
        },
        "overtime_analysis": {
            "title": "Overtime Hours by Department",
            "type": "bar",
            "data": {
                "labels": df['department'].unique().tolist(),
                "datasets": [{
                    "label": "Average Overtime Hours",
                    "data": df.groupby('department')['overtime_hours'].mean().round(1).tolist(),
                    "backgroundColor": "#FF6384"
                }]
            }
        },
        "training_progress": {
            "title": "Training Completed by Department",
            "type": "bar",
            "data": {
                "labels": df['department'].unique().tolist(),
                "datasets": [{
                    "label": "Average Training Completed",
                    "data": df.groupby('department')['training_completed'].mean().round(1).tolist(),
                    "backgroundColor": "#36A2EB"
                }]
            }
        },
        "tenure_analysis": {
            "title": "Employee Tenure Distribution",
            "type": "bar",
            "data": {
                "labels": ["<1 year", "1-2 years", "2-3 years", "3-4 years", "4+ years"],
                "datasets": [{
                    "label": "Number of Employees",
                    "data": [
                        len(df[df['join_date'] > pd.Timestamp.now() - pd.DateOffset(years=1)]),
                        len(df[(df['join_date'] <= pd.Timestamp.now() - pd.DateOffset(years=1)) & 
                              (df['join_date'] > pd.Timestamp.now() - pd.DateOffset(years=2))]),
                        len(df[(df['join_date'] <= pd.Timestamp.now() - pd.DateOffset(years=2)) & 
                              (df['join_date'] > pd.Timestamp.now() - pd.DateOffset(years=3))]),
                        len(df[(df['join_date'] <= pd.Timestamp.now() - pd.DateOffset(years=3)) & 
                              (df['join_date'] > pd.Timestamp.now() - pd.DateOffset(years=4))]),
                        len(df[df['join_date'] <= pd.Timestamp.now() - pd.DateOffset(years=4)])
                    ],
                    "backgroundColor": "#9966FF"
                }]
            }
        },
        "wellness_scores": {
            "title": "Wellness Scores by Department",
            "type": "radar",
            "data": {
                "labels": df['department'].unique().tolist(),
                "datasets": [{
                    "label": "Average Wellness Score",
                    "data": df.groupby('department')['wellness_score'].mean().round(2).tolist(),
                    "borderColor": "#FF6384",
                    "backgroundColor": "rgba(255, 99, 132, 0.2)"
                }]
            }
        },
        "projects_completed": {
            "title": "Projects Completed by Department",
            "type": "bar",
            "data": {
                "labels": df['department'].unique().tolist(),
                "datasets": [{
                    "label": "Total Projects Completed",
                    "data": df.groupby('department')['projects_completed'].sum().tolist(),
                    "backgroundColor": "#4BC0C0"
                }]
            }
        },
        "benefits_utilization": {
            "title": "Benefits Utilization by Department",
            "type": "bar",
            "data": {
                "labels": df['department'].unique().tolist(),
                "datasets": [{
                    "label": "Average Benefits Utilization (%)",
                    "data": df.groupby('department')['benefits_utilization'].mean().round(1).tolist(),
                    "backgroundColor": "#FF9F40"
                }]
            }
        },
        "leave_analysis": {
            "title": "Leave Days by Department",
            "type": "bar",
            "data": {
                "labels": df['department'].unique().tolist(),
                "datasets": [{
                    "label": "Average Leave Days",
                    "data": df.groupby('department')['leave_days'].mean().round(1).tolist(),
                    "backgroundColor": "#36A2EB"
                }]
            }
        },
        "skill_distribution": {
            "title": "Top Skills Distribution",
            "type": "doughnut",
            "data": {
                "labels": ["Technical", "Sales", "Management", "Creative", "Analytical"],
                "datasets": [{
                    "data": [45, 20, 15, 12, 8],
                    "backgroundColor": ["#FF6384", "#36A2EB", "#FFCE56", "#4BC0C0", "#9966FF"]
                }]
            }
        },
        "manager_performance": {
            "title": "Team Performance by Manager",
            "type": "bar",
            "data": {
                "labels": df['manager'].unique().tolist(),
                "datasets": [{
                    "label": "Average Team Productivity",
                    "data": df.groupby('manager')['productivity_score'].mean().round(1).tolist(),
                    "backgroundColor": "#4BC0C0"
                }]
            }
        },
        "salary_vs_performance": {
            "title": "Salary vs Performance Correlation",
            "type": "scatter",
            "data": {
                "datasets": [{
                    "label": "Employees",
                    "data": [{"x": row['salary'], "y": row['performance_rating']} for _, row in df.iterrows()],
                    "backgroundColor": "#FF6384"
                }]
            }
        },
        "productivity_trend": {
            "title": "Productivity vs Satisfaction",
            "type": "scatter",
            "data": {
                "datasets": [{
                    "label": "Employees",
                    "data": [{"x": row['satisfaction_score'], "y": row['productivity_score']} for _, row in df.iterrows()],
                    "backgroundColor": "#36A2EB"
                }]
            }
        }
    }

@app.get("/")
async def root():
    return {"message": "Employee Analytics API"}

@app.get("/api/kpi")
async def get_kpi_data():
    """Get KPI data for dashboard"""
    return calculate_kpis()

@app.get("/api/charts")
async def get_chart_data():
    """Get all chart data"""
    return generate_chart_data()

@app.get("/api/charts/{chart_id}")
async def get_chart_data(chart_id: str):
    """Get specific chart data"""
    charts_data = generate_chart_data()
    if chart_id in charts_data:
        return charts_data[chart_id]
    raise HTTPException(status_code=404, detail="Chart not found")

@app.get("/api/employees")
async def get_employees():
    """Get raw employee data"""
    return df.to_dict('records')

@app.post("/api/chat")
async def chat_with_bot(request: ChatRequest):
    """Chat endpoint using Gemini with CSV data context"""
    try:
        # Calculate summary statistics for context
        kpis = calculate_kpis()
        dept_summary = df.groupby('department').agg({
            'productivity_score': 'mean',
            'satisfaction_score': 'mean',
            'salary': 'mean',
            'attendance_rate': 'mean'
        }).round(2).to_dict()
        
        # Create context from CSV data
        context = f"""
        You are an AI assistant for an employee analytics dashboard. 
        Available data includes {len(df)} employees across {len(df['department'].unique())} departments.
        
        Summary Statistics:
        - Total Employees: {kpis['total_employees']}
        - Average Productivity: {kpis['productivity_score']}%
        - Average Work Hours: {kpis['avg_hours']}h/week
        - Departments: {', '.join(df['department'].unique().tolist())}
        
        Department Averages:
        {json.dumps(dept_summary, indent=2)}
        
        Available Charts:
        - Employee distribution by department
        - Attendance rate distribution  
        - Productivity metrics by department
        - Work hours analysis
        - Salary distribution
        - Performance ratings
        - Remote work analysis
        - Satisfaction scores
        - Overtime analysis
        - Training progress
        - Tenure analysis
        - Wellness scores
        - Projects completed
        - Benefits utilization
        - Leave analysis
        - Skill distribution
        - Manager performance
        - Salary vs performance
        - Productivity trends
        
        Please answer questions based on this employee data. If information is not available, 
        say you don't have that specific information but can help with general employee analytics questions.
        """
        
        # Combine context with conversation history
        conversation_context = context + "\n\nConversation history:\n"
        for msg in request.conversation_history[-5:]:
            role = "User" if msg.role == "user" else "Assistant"
            conversation_context += f"{role}: {msg.content}\n"
        
        conversation_context += f"\nUser: {request.message}\nAssistant:"
        
        # Initialize Gemini model
        model = genai.GenerativeModel('models/gemini-2.5-flash')
        response = model.generate_content(conversation_context)
        
        # Extract sources based on query
        sources = []
        if any(word in request.message.lower() for word in ['department', 'team', 'division']):
            sources.append("Department Distribution Data")
        if any(word in request.message.lower() for word in ['salary', 'pay', 'compensation']):
            sources.append("Salary Analysis Data")
        if any(word in request.message.lower() for word in ['productivity', 'performance', 'efficiency']):
            sources.append("Productivity Metrics")
        if any(word in request.message.lower() for word in ['attendance', 'presence', 'absent']):
            sources.append("Attendance Records")
            
        return ChatResponse(
            response=response.text,
            sources=sources if sources else ["Employee Analytics Database"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)