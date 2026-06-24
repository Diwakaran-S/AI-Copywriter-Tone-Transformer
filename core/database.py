import os
import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Any, Optional

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "database")
DB_PATH = os.path.join(DB_DIR, "history.db")

def init_db() -> None:
    """Initialize the SQLite database and create the history table if it doesn't exist."""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            product_name TEXT NOT NULL,
            category TEXT,
            audience TEXT,
            platform TEXT NOT NULL,
            tone TEXT NOT NULL,
            model_used TEXT NOT NULL,
            prompt_inputs TEXT,
            generated_main TEXT NOT NULL,
            generated_alt_a TEXT,
            generated_alt_b TEXT,
            generated_short TEXT,
            generated_ctas TEXT,
            generated_hashtags TEXT,
            generated_seo TEXT,
            readability_score INTEGER,
            engagement_score INTEGER,
            persuasiveness_score INTEGER,
            brand_consistency_score INTEGER
        )
    """)
    
    conn.commit()
    conn.close()

def save_generation(
    product_name: str,
    category: str,
    audience: str,
    platform: str,
    tone: str,
    model_used: str,
    prompt_inputs: Dict[str, Any],
    generated_main: str,
    generated_alt_a: str = "",
    generated_alt_b: str = "",
    generated_short: str = "",
    generated_ctas: List[str] = None,
    generated_hashtags: List[str] = None,
    generated_seo: List[str] = None,
    readability_score: int = 0,
    engagement_score: int = 0,
    persuasiveness_score: int = 0,
    brand_consistency_score: int = 0
) -> int:
    """Save a new generation record into the database."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    ctas_str = json.dumps(generated_ctas or [])
    hashtags_str = json.dumps(generated_hashtags or [])
    seo_str = json.dumps(generated_seo or [])
    inputs_str = json.dumps(prompt_inputs)
    
    cursor.execute("""
        INSERT INTO history (
            product_name, category, audience, platform, tone, model_used, prompt_inputs,
            generated_main, generated_alt_a, generated_alt_b, generated_short,
            generated_ctas, generated_hashtags, generated_seo,
            readability_score, engagement_score, persuasiveness_score, brand_consistency_score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        product_name, category, audience, platform, tone, model_used, inputs_str,
        generated_main, generated_alt_a, generated_alt_b, generated_short,
        ctas_str, hashtags_str, seo_str,
        readability_score, engagement_score, persuasiveness_score, brand_consistency_score
    ))
    
    record_id = cursor.lastrowid or 0
    conn.commit()
    conn.close()
    return record_id

def get_history(
    search_query: str = "",
    platform_filter: Optional[str] = None,
    tone_filter: Optional[str] = None,
    limit: int = 100
) -> List[Dict[str, Any]]:
    """Retrieve filtered generation history."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    query = "SELECT * FROM history WHERE 1=1"
    params = []
    
    if search_query:
        query += " AND (product_name LIKE ? OR generated_main LIKE ? OR category LIKE ? OR audience LIKE ?)"
        like_pattern = f"%{search_query}%"
        params.extend([like_pattern, like_pattern, like_pattern, like_pattern])
        
    if platform_filter:
        query += " AND platform = ?"
        params.append(platform_filter)
        
    if tone_filter:
        query += " AND tone = ?"
        params.append(tone_filter)
        
    query += " ORDER BY timestamp DESC LIMIT ?"
    params.append(limit)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    results = []
    for row in rows:
        item = dict(row)
        # Parse JSON fields
        try:
            item["prompt_inputs"] = json.loads(item["prompt_inputs"] or "{}")
        except Exception:
            item["prompt_inputs"] = {}
            
        try:
            item["generated_ctas"] = json.loads(item["generated_ctas"] or "[]")
        except Exception:
            item["generated_ctas"] = []
            
        try:
            item["generated_hashtags"] = json.loads(item["generated_hashtags"] or "[]")
        except Exception:
            item["generated_hashtags"] = []
            
        try:
            item["generated_seo"] = json.loads(item["generated_seo"] or "[]")
        except Exception:
            item["generated_seo"] = []
            
        results.append(item)
        
    conn.close()
    return results

def delete_history_record(record_id: int) -> bool:
    """Delete a specific history record by ID."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM history WHERE id = ?", (record_id,))
    rows_affected = cursor.rowcount
    conn.commit()
    conn.close()
    return rows_affected > 0

def clear_all_history() -> bool:
    """Delete all records from the history table."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM history")
    rows_affected = cursor.rowcount
    conn.commit()
    conn.close()
    return rows_affected > 0

def get_dashboard_stats() -> Dict[str, Any]:
    """Retrieve usage stats and aggregations for the dashboard view."""
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # 1. Total Generations
    cursor.execute("SELECT COUNT(*) as total FROM history")
    total_generations = cursor.fetchone()["total"]
    
    if total_generations == 0:
        conn.close()
        return {
            "total_generations": 0,
            "avg_readability": 0,
            "avg_engagement": 0,
            "avg_persuasiveness": 0,
            "avg_brand_consistency": 0,
            "platforms_distribution": {},
            "tones_distribution": {},
            "activity_over_time": []
        }
    
    # 2. Average Scores
    cursor.execute("""
        SELECT 
            AVG(readability_score) as avg_read,
            AVG(engagement_score) as avg_eng,
            AVG(persuasiveness_score) as avg_pers,
            AVG(brand_consistency_score) as avg_brand
        FROM history
    """)
    score_row = cursor.fetchone()
    avg_read = round(score_row["avg_read"] or 0)
    avg_eng = round(score_row["avg_eng"] or 0)
    avg_pers = round(score_row["avg_pers"] or 0)
    avg_brand = round(score_row["avg_brand"] or 0)
    
    # 3. Platforms Distribution
    cursor.execute("SELECT platform, COUNT(*) as count FROM history GROUP BY platform ORDER BY count DESC")
    platforms_dist = {row["platform"]: row["count"] for row in cursor.fetchall()}
    
    # 4. Tones Distribution
    cursor.execute("SELECT tone, COUNT(*) as count FROM history GROUP BY tone ORDER BY count DESC")
    tones_dist = {row["tone"]: row["count"] for row in cursor.fetchall()}
    
    # 5. Activity over time (grouped by date)
    cursor.execute("""
        SELECT strftime('%Y-%m-%d', timestamp) as date, COUNT(*) as count 
        FROM history 
        GROUP BY date 
        ORDER BY date ASC 
        LIMIT 30
    """)
    activity = [{"date": row["date"], "count": row["count"]} for row in cursor.fetchall()]
    
    conn.close()
    return {
        "total_generations": total_generations,
        "avg_readability": avg_read,
        "avg_engagement": avg_eng,
        "avg_persuasiveness": avg_pers,
        "avg_brand_consistency": avg_brand,
        "platforms_distribution": platforms_dist,
        "tones_distribution": tones_dist,
        "activity_over_time": activity
    }
