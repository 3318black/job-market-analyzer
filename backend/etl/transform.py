import re
import pandas as pd

# Standard skills list defined in Docs.md §5
SKILLS_LIST = [
    "Python", "SQL", "R", "Power BI", "Tableau", "Spark", "PySpark", "Hadoop", 
    "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Airflow", "dbt", "Scikit-learn", 
    "TensorFlow", "PyTorch", "Pandas", "NumPy", "Excel", "Java", "Scala", "NoSQL", 
    "MongoDB", "PostgreSQL", "Snowflake", "BigQuery", "Git", "Linux", "Kafka", 
    "ETL", "Machine Learning", "Deep Learning", "NLP", "Statistiques", "Looker", "Qlik"
]

def clean_city_name(city_raw):
    """Normalize city names."""
    if not city_raw:
        return "Desconocido"
    
    city = str(city_raw).strip()
    
    # Remove province in parenthesis if present (e.g. "Madrid (Madrid)" -> "Madrid")
    match = re.match(r"([^\(]+)", city)
    if match:
        city = match.group(1).strip()
        
    # Standard title case formatting
    city = city.title()
    
    # Common mappings
    if city in ["Madrid", "Madrid, Comunidad De", "Comunidad De Madrid"]:
        return "Madrid"
    if city in ["Barcelona", "Barcelona, Provincia De"]:
        return "Barcelona"
        
    return city

def parse_salary(salary_desc):
    """Parse salary description string into numerical min and max values.
    
    Example: "30.000€ - 40.000€ Bruto/año" -> (30000.0, 40000.0)
             "35.000€ Bruto/año" -> (35000.0, 35000.0)
    """
    if not salary_desc or pd.isna(salary_desc):
        return None, None
        
    desc = str(salary_desc).lower()
    
    # Check if "No especificado" or similar
    if "no especificado" in desc or "no disponible" in desc or "salario no disponible" in desc:
        return None, None
        
    # Remove thousands dots and spaces to make matching easier (e.g. "30.000" -> "30000")
    desc_clean = desc.replace(".", "").replace(" ", "").replace(",", "")
    
    # Find all sequences of digits (representing numbers)
    numbers = re.findall(r"\d+", desc_clean)
    
    if not numbers:
        return None, None
        
    try:
        nums = [float(n) for n in numbers]
        
        # Exclude numbers that are too low to be yearly salaries (e.g., hours or years like 2026)
        nums = [n for n in nums if n > 5000]
        
        if not nums:
            return None, None
            
        if len(nums) >= 2:
            return min(nums), max(nums)
        else:
            return nums[0], nums[0]
    except Exception:
        return None, None

def determine_category(title):
    """Classify the job category based on the title."""
    t = str(title).lower()
    if "scientist" in t or "científico" in t or "ml" in t or "machine learning" in t:
        return "data_scientist"
    elif "engineer" in t or "ingeniero" in t or "big data" in t or "cloud" in t or "etl" in t:
        return "data_engineer"
    elif "analyst" in t or "analista" in t or "business intelligence" in t or "tableau" in t or "power bi" in t or re.search(r"\bbi\b", t):
        return "data_analyst"
    else:
        return "autre"

def determine_seniority(title, description):
    """Determine the seniority level based on the title and description."""
    text = (str(title) + " " + str(description)).lower()
    
    # Senior keywords
    if any(k in text for k in ["senior", "sr", "lead", "principal", "director", "jefe", "responsable"]):
        return "senior"
    # Junior keywords
    elif any(k in text for k in ["junior", "jr", "trainee", "beca", "becario", "prácticas", "intern"]):
        return "junior"
    else:
        return "mid"

def extract_skills(title, description):
    """Extract matching skills from standard pool using regex search."""
    text = (str(title) + " " + str(description)).lower()
    extracted = []
    
    for skill in SKILLS_LIST:
        # Build a regex search with word boundaries for safety (e.g. avoid matching "R" inside words)
        # Handle special cases like C++ or .NET if needed (not in list currently)
        pattern = rf"\b{re.escape(skill.lower())}\b"
        if re.search(pattern, text):
            extracted.append(skill)
            
    return extracted

def transform_jobs(raw_jobs_list):
    """Transform list of raw jobs using pandas DataFrame.
    
    Args:
        raw_jobs_list: List of RawJob database instances.
        
    Returns:
        List of dictionaries containing clean job data ready for load,
        and list of RawJob IDs that were processed.
    """
    if not raw_jobs_list:
        return [], []
        
    # Extract data from raw payload
    records = []
    for r in raw_jobs_list:
        payload = r.raw_payload
        records.append({
            "raw_id": r.id,
            "id": payload.get("id"),
            "title": payload.get("title"),
            "company": payload.get("company", {}).get("name") if payload.get("company") else None,
            "city_raw": payload.get("province", {}).get("value") if payload.get("province") else None,
            "salary_raw": payload.get("salaryDescription"),
            "contract_raw": payload.get("contractType", {}).get("value") if payload.get("contractType") else None,
            "description": payload.get("description", ""),
            "url": payload.get("link"),
            "published_at_raw": payload.get("published"),
            "source": r.source
        })
        
    df = pd.DataFrame(records)
    
    # Drop rows without title
    df = df.dropna(subset=["title"])
    if df.empty:
        return [], []

    # Save ALL raw_ids before dedup (so duplicates are also marked processed)
    all_raw_ids = df["raw_id"].tolist()

    # 1. Deduplicate by title + company + city_raw
    df = df.drop_duplicates(subset=["title", "company", "city_raw"])
    
    # 2. Apply cleaning functions
    df["city"] = df["city_raw"].apply(clean_city_name)
    df["salary_parsed"] = df["salary_raw"].apply(parse_salary)
    df["salary_min"] = df["salary_parsed"].apply(lambda x: x[0])
    df["salary_max"] = df["salary_parsed"].apply(lambda x: x[1])
    
    df["category"] = df["title"].apply(determine_category)
    df["seniority"] = df.apply(lambda row: determine_seniority(row["title"], row["description"]), axis=1)
    
    df["contract_type"] = df["contract_raw"].fillna("Indefinido")
    
    # Published date parsing
    def parse_date(date_str):
        if not date_str:
            return None
        try:
            # InfoJobs standard format: '2026-06-25T12:00:00.000Z'
            return pd.to_datetime(date_str).date()
        except Exception:
            return None
            
    df["published_at"] = df["published_at_raw"].apply(parse_date)
    
    # Extract skills
    df["skills"] = df.apply(lambda row: extract_skills(row["title"], row["description"]), axis=1)
    
    # Convert dataframe back to dict list
    transformed_jobs = []
    
    for _, row in df.iterrows():
        transformed_jobs.append({
            "title": row["title"],
            "company": row["company"],
            "city": row["city"],
            "salary_min": row["salary_min"],
            "salary_max": row["salary_max"],
            "contract_type": row["contract_type"],
            "category": row["category"],
            "seniority": row["seniority"],
            "source": row["source"],
            "source_url": row["url"],
            "published_at": row["published_at"],
            "skills": row["skills"]
        })
        
    return transformed_jobs, all_raw_ids
