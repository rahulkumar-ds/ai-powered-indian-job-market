from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Indian Job Market Intelligence", page_icon="📊", layout="wide")
ROOT = Path(__file__).resolve().parent
PREP = ROOT / "powerbi" / "prepared_data"
REPORTS = ROOT / "reports"
SKILLS_DIR = REPORTS / "skill_demand_analysis"
CLUSTERS_DIR = REPORTS / "job_role_clustering"
SALARY_DIR = REPORTS / "salary_analysis"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:radial-gradient(circle at 10% 0%,#193252 0%,#0b1422 42%,#080e18 100%);color:#eaf1fb}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#101e32,#0b1422);border-right:1px solid #26364c}
.block-container{padding-top:1.6rem;max-width:1500px}
.hero{padding:28px 32px;border:1px solid #314967;border-radius:22px;background:linear-gradient(115deg,#203d62,#14263e);margin-bottom:22px}
.eyebrow{color:#83b3ff;font-size:.72rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase}
.hero h1{font-size:2.2rem;line-height:1.12;color:#f7faff;margin:.5rem 0}
.hero p{color:#bdcce0;max-width:850px}
.metric{background:linear-gradient(145deg,#1a2d47,#112137);border:1px solid #30445f;border-radius:17px;padding:18px 20px;min-height:110px}
.metric-label{color:#9eb2cd;font-size:.76rem;font-weight:700}
.metric-value{color:#fff;font-size:1.85rem;font-weight:800;margin-top:8px}
.kicker{color:#83b3ff;font-size:.74rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;margin:1rem 0 .3rem}
.note{color:#9eb0c8;font-size:.82rem} /* Streamlit top navigation */
[data-testid="stHeader"] {
    background: rgba(8, 14, 24, 0.95);
}

[data-testid="stToolbar"] {
    right: 1rem;
}

/* Main application background */
.stApp {
    background: #0b1422;
}

/* Sidebar text */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: #cbd8e9 !important;
}  /* Dark select boxes */
[data-baseweb="select"] > div {
    background-color: #172a42 !important;
    border: 1px solid #344b68 !important;
    color: #ffffff !important;
}

/* Input text */
[data-baseweb="select"] input {
    color: white !important;
}

/* Selected filter values */
[data-baseweb="tag"] {
    background-color: #356fc5 !important;
    color: white !important;
}
</style>
""", unsafe_allow_html=True)

def load(paths):
    for p in paths:
        if p.exists():
            try: return pd.read_csv(p, low_memory=False)
            except Exception as e: st.sidebar.warning(f"Could not read {p.name}: {e}")
    return None

def col(df, names):
    if df is None: return None
    lookup = {str(c).lower(): c for c in df.columns}
    for n in names:
        if n.lower() in lookup: return lookup[n.lower()]
    for c in df.columns:
        if any(n.lower() in str(c).lower() for n in names): return c
    return None

def metric(box, label, value, sub="Filtered dataset"):
    box.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="note">{sub}</div></div>', unsafe_allow_html=True)

def number(v):
    return f"{int(v):,}" if pd.notna(v) else "—"

jobs = load([PREP/"job_records_dashboard.csv", ROOT/"data"/"processed"/"combined_jobs_cleaned.csv"])
skills = load([PREP/"skill_demand_summary.csv", SKILLS_DIR/"overall_skill_demand.csv"])
cats = load([PREP/"skill_category_summary.csv", SKILLS_DIR/"skill_category_summary.csv"])
cluster_sizes = load([PREP/"cluster_sizes.csv", CLUSTERS_DIR/"cluster_sizes.csv"])
cluster_profiles = load([PREP/"cluster_skill_profiles.csv", CLUSTERS_DIR/"cluster_skill_profiles.csv"])
salary = load([PREP/"salary_records.csv", SALARY_DIR/"jobs_with_normalized_salary.csv"])

st.sidebar.markdown("## 📊 Job Market Intelligence")
st.sidebar.caption("INDIA · DATA SCIENCE ANALYTICS")
page = st.sidebar.radio("WORKSPACE", ["Executive Overview","Skill Intelligence","Role Clusters","Salary Insights","Data Explorer"])
st.sidebar.divider()

if jobs is None:
    st.title("Dashboard setup required")
    st.error("Could not find job_records_dashboard.csv. Place Notebook 09 exports inside powerbi/prepared_data/ and restart.")
    st.code("powerbi/prepared_data/job_records_dashboard.csv")
    st.stop()

title = col(jobs,["job_title","title","designation","role"])
company = col(jobs,["company","company_name","employer"])
location = col(jobs,["location","job_location","city"])
source = col(jobs,["source_dataset","source"])
skill_count = col(jobs,["detected_skill_count"])

st.sidebar.markdown("### Filters")
view = jobs.copy()
if source:
    opts = sorted(view[source].dropna().astype(str).unique())
    chosen = st.sidebar.multiselect("Data source",opts,default=opts)
    if chosen: view = view[view[source].astype(str).isin(chosen)]
if location:
    opts = sorted(view[location].dropna().astype(str).unique())
    chosen = st.sidebar.multiselect("Location",opts)
    if chosen: view = view[view[location].astype(str).isin(chosen)]
if title:
    opts = sorted(view[title].dropna().astype(str).unique())
    chosen = st.sidebar.multiselect("Job title",opts)
    if chosen: view = view[view[title].astype(str).isin(chosen)]

st.markdown("""
<div class="hero">
<div class="eyebrow">India · Workforce analytics · Python-powered</div>
<h1>AI-Powered Indian Job Market<br>Intelligence Dashboard</h1>
<p>Explore hiring patterns, in-demand skills, emerging role clusters and validated salary signals from the job postings collected for this research project.</p>
</div>
""",unsafe_allow_html=True)

if page == "Executive Overview":
    st.markdown('<div class="kicker">Executive snapshot</div>',unsafe_allow_html=True)
    cards=st.columns(4)
    metric(cards[0],"JOB POSTINGS",number(len(view)))
    metric(cards[1],"UNIQUE JOB TITLES",number(view[title].nunique()) if title else "—")
    metric(cards[2],"COMPANIES",number(view[company].nunique()) if company else "—")
    metric(cards[3],"LOCATION LABELS",number(view[location].nunique()) if location else "—")
    a,b=st.columns([1.2,1])
    with a:
        st.subheader("Most represented job titles")
        if title:
            d=view[title].dropna().astype(str).value_counts().head(12).sort_values()
            fig=px.bar(x=d.values,y=d.index,orientation="h",labels={"x":"Job postings","y":"Job title"},color=d.values,color_continuous_scale=["#21456c","#5797ff"])
            fig.update_layout(coloraxis_showscale=False,template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=420)
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("No job-title field detected.")
    with b:
        st.subheader("Dataset composition by source")
        if source:
            d=view[source].fillna("Missing").astype(str).value_counts().reset_index()
            d.columns=["source","job_count"]
            fig=px.pie(d,names="source",values="job_count",hole=.68,color_discrete_sequence=["#5797ff","#20c7a5","#a78bfa","#f4b84a"])
            fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",height=420)
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("No source field detected.")
    a,b=st.columns(2)
    with a:
        st.subheader("Top hiring locations")
        if location:
            d=view[location].dropna().astype(str).value_counts().head(12).sort_values()
            fig=px.bar(x=d.values,y=d.index,orientation="h",labels={"x":"Job postings","y":"Location"},color_discrete_sequence=["#20c7a5"])
            fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=380)
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("No location field detected.")
    with b:
        st.subheader("Leading employers")
        if company:
            d=view[company].dropna().astype(str).value_counts().head(10).sort_values()
            fig=px.bar(x=d.values,y=d.index,orientation="h",labels={"x":"Job postings","y":"Company"},color_discrete_sequence=["#a78bfa"])
            fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=380)
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("No company field detected.")
    st.subheader("Recent records in selected view")
    show=[x for x in [title,company,location,source] if x]
    st.dataframe(view[show].head(15) if show else view.head(15),use_container_width=True,hide_index=True)

elif page == "Skill Intelligence":
    st.markdown('<div class="kicker">Natural language processing</div>',unsafe_allow_html=True)
    st.header("In-demand skills")
    if skills is None: st.info("Skill summary unavailable. Run Notebook 06 and Notebook 09.")
    else:
        sk=col(skills,["skill","canonical_skill"]); cnt=col(skills,["job_count","jobs_count","posting_count","count"])
        pct=col(skills,["demand_percent","percentage","percent"])
        if sk and cnt:
            d=skills.copy(); d[cnt]=pd.to_numeric(d[cnt],errors="coerce"); d=d.dropna(subset=[cnt]).sort_values(cnt,ascending=False)
            n=st.slider("Skills to display",5,min(30,max(5,len(d))),min(15,max(5,len(d))))
            d=d.head(n).sort_values(cnt)
            fig=px.bar(d,x=cnt,y=sk,orientation="h",color=cnt,color_continuous_scale=["#21456c","#5797ff"],labels={cnt:"Job records",sk:"Skill"})
            fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",coloraxis_showscale=False,height=540)
            st.plotly_chart(fig,use_container_width=True)
            st.dataframe(skills[[x for x in [sk,cnt,pct] if x]],use_container_width=True,hide_index=True)
        else: st.warning(f"Skill/count columns not identified. Available: {skills.columns.tolist()}")
    if cats is not None:
        st.subheader("Skill category profile")
        category=col(cats,["category","skill_category"]); val=col(cats,["total_skill_mentions","skill_mentions","mentions","unique_skills"])
        if category and val:
            d=cats.copy(); d[val]=pd.to_numeric(d[val],errors="coerce")
            fig=px.bar(d.sort_values(val),x=val,y=category,orientation="h",color_discrete_sequence=["#20c7a5"])
            fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",height=350)
            st.plotly_chart(fig,use_container_width=True)
            st.dataframe(cats,use_container_width=True,hide_index=True)
    st.caption("Skill counts represent detected skills in the collected postings, not a complete census of employer demand.")

elif page == "Role Clusters":
    st.markdown('<div class="kicker">Unsupervised machine learning</div>',unsafe_allow_html=True)
    st.header("Skill-based job role segmentation")
    st.info("Cluster IDs are machine-generated groups based on skill patterns, not official job categories.")
    if cluster_sizes is None: st.info("Cluster outputs unavailable. Run Notebook 07 and Notebook 09.")
    else:
        cl=col(cluster_sizes,["cluster","cluster_id"]); cnt=col(cluster_sizes,["job_count","count","records"])
        if cl and cnt:
            d=cluster_sizes.copy(); d[cl]=d[cl].astype(str)
            fig=px.bar(d,x=cl,y=cnt,color=cl,color_discrete_sequence=["#5797ff","#20c7a5","#a78bfa","#f4b84a"])
            fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",height=360)
            st.plotly_chart(fig,use_container_width=True)
        st.dataframe(cluster_sizes,use_container_width=True,hide_index=True)
    if cluster_profiles is not None:
        st.subheader("Distinguishing skills by cluster")
        st.dataframe(cluster_profiles,use_container_width=True,hide_index=True)

elif page == "Salary Insights":
    st.markdown('<div class="kicker">Compensation analytics</div>',unsafe_allow_html=True)
    st.header("Salary signals from validated records")
    if salary is None: st.warning("Salary insights are unavailable. They will appear only when Notebook 08 validates and exports normalized annual INR values.")
    else:
        salcol=col(salary,["annual_salary_inr"])
        if not salcol: st.warning("annual_salary_inr was not found. Salary visuals are withheld to avoid mixing currencies or pay periods.")
        else:
            vals=pd.to_numeric(salary[salcol],errors="coerce").dropna(); vals=vals[vals>0]
            if vals.empty: st.info("No valid annual salary values.")
            else:
                c=st.columns(3); metric(c[0],"VALID SALARY RECORDS",number(len(vals)),"Annual INR"); metric(c[1],"MEDIAN ANNUAL SALARY",f"₹{vals.median():,.0f}"); metric(c[2],"MEAN ANNUAL SALARY",f"₹{vals.mean():,.0f}")
                fig=px.histogram(x=vals,nbins=30,labels={"x":"Annual salary (INR)","y":"Job records"},color_discrete_sequence=["#5797ff"])
                fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",height=400)
                st.plotly_chart(fig,use_container_width=True)
                st.caption("Salary export is shown independently; its row index is not treated as a reliable join key to job records.")

else:
    st.markdown('<div class="kicker">Dataset inspection</div>',unsafe_allow_html=True)
    st.header("Explore job records")
    st.caption(f"{len(view):,} of {len(jobs):,} records after filters.")
    st.dataframe(view,use_container_width=True,hide_index=True,height=520)
    st.download_button("⬇ Download filtered records",view.to_csv(index=False).encode("utf-8"),"filtered_job_records.csv","text/csv")
    with st.expander("Dataset profile"):
        profile=pd.DataFrame({"column":jobs.columns,"dtype":[str(x) for x in jobs.dtypes],"missing_percent":(jobs.isna().mean().values*100).round(2),"unique_values":[jobs[x].nunique(dropna=True) for x in jobs.columns]})
        st.dataframe(profile,use_container_width=True,hide_index=True)

st.divider()
st.markdown('<div class="note">Built with Streamlit, Pandas and Plotly · Dataset-level analysis only · No SQL database or integration</div>',unsafe_allow_html=True)
