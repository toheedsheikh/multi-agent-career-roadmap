# dash_career_roadmap.py
import dash
from dash import dcc, html, Input, Output
import plotly.graph_objects as go
import networkx as nx

# Sample career roles and skills
career_roles = {
    "Data Scientist": ["Python", "Statistics", "Machine Learning", "SQL", "Deep Learning"],
    "Full Stack Developer": ["HTML", "CSS", "JavaScript", "React", "Node.js", "Databases"],
    "Product Manager": ["Market Research", "Communication", "Agile", "Roadmapping", "Analytics"],
}

# Simple agent strategy templates
def gen_skill_focused(missing):
    steps = [f"Learn & Practice: {m}" for m in missing]
    steps += ["Build capstone project", "Publish portfolio", "Interview prep"]
    return steps

def gen_course_oriented(missing):
    steps = [f"Complete course on {m}" for m in missing]
    steps += ["Get certificate", "Complete guided capstone", "Apply to roles"]
    return steps

def gen_experience_driven(present):
    if present:
        return ["Find junior role", "Deliver production projects", "Get mentor", "Transition to goal role"]
    else:
        return ["Volunteer/freelance projects", "Get mentor", "Build experience"]

# Create Dash app
app = dash.Dash(__name__)
app.layout = html.Div([
    html.H1("🚀 Multi-Agent Career Roadmap Prototype"),
    html.Div([
        html.Label("Paste resume skills (comma-separated):"),
        dcc.Textarea(id="resume-input", value="Python, SQL, Data Analysis, Git", style={"width": "100%", "height": 80}),
    ], style={"margin-bottom": "20px"}),
    html.Div([
        html.Label("Select Career Goal:"),
        dcc.Dropdown(id="goal-dropdown", options=[{"label": k, "value": k} for k in career_roles], value="Data Scientist")
    ], style={"margin-bottom": "20px"}),
    dcc.Graph(id="roadmap-graph"),
])

@app.callback(
    Output("roadmap-graph", "figure"),
    Input("resume-input", "value"),
    Input("goal-dropdown", "value"),
)
def update_roadmap(resume_text, career_goal):
    required_skills = career_roles[career_goal]
    resume_skills = [s.strip() for s in resume_text.split(",")]
    present_skills = [s for s in required_skills if s in resume_skills]
    missing_skills = [s for s in required_skills if s not in present_skills]

    # Generate step lists for each agent
    skill_steps = gen_skill_focused(missing_skills)
    course_steps = gen_course_oriented(missing_skills)
    experience_steps = gen_experience_driven(bool(present_skills))

    # Create graph
    G = nx.DiGraph()
    G.add_node("Current Skills")
    G.add_node(f"Goal: {career_goal}")

    # Add Agent 1 path
    prev = "Current Skills"
    for i, step in enumerate(skill_steps):
        node = f"A1_Step_{i+1}"
        G.add_node(node, label=step, agent="Skill-Focused")
        G.add_edge(prev, node)
        prev = node
    G.add_edge(prev, f"Goal: {career_goal}")

    # Add Agent 2 path
    prev = "Current Skills"
    for i, step in enumerate(course_steps):
        node = f"A2_Step_{i+1}"
        G.add_node(node, label=step, agent="Course-Oriented")
        G.add_edge(prev, node)
        prev = node
    G.add_edge(prev, f"Goal: {career_goal}")

    # Add Agent 3 path
    prev = "Current Skills"
    for i, step in enumerate(experience_steps):
        node = f"A3_Step_{i+1}"
        G.add_node(node, label=step, agent="Experience-Driven")
        G.add_edge(prev, node)
        prev = node
    G.add_edge(prev, f"Goal: {career_goal}")

    pos = nx.spring_layout(G, k=0.8)

    edge_x = []
    edge_y = []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=1, color="#888"),
        hoverinfo="none",
        mode="lines"
    )

    node_x = []
    node_y = []
    node_text = []
    marker_colors = []

    agent_colors = {
        "Skill-Focused": "#4caf50",  # Green
        "Course-Oriented": "#2196f3",  # Blue
        "Experience-Driven": "#ff9800",  # Orange
        None: "#d3d3d3"  # Default for root/goal
    }

    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        label = G.nodes[node].get("label", node)
        agent = G.nodes[node].get("agent", None)
        node_text.append(f"{label} ({agent if agent else 'Root/Goal'})")
        marker_colors.append(agent_colors.get(agent, "#d3d3d3"))

    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode="markers+text",
        text=[label.split(" (")[0] for label in node_text],
        textposition="bottom center",
        hovertext=node_text,
        hoverinfo="text",
        marker=dict(
            color=marker_colors,
            size=30,
            line_width=2
        )
    )

    fig = go.Figure(data=[edge_trace, node_trace],
                    layout=go.Layout(
                        title=f"Career Roadmap to {career_goal}",
                        showlegend=False,
                        hovermode="closest",
                        margin=dict(b=20, l=5, r=5, t=40),
                        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
                    ))

    return fig

if __name__ == "__main__":
    app.run(debug=True)

