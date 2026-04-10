"""Reset analyzed flags and trigger re-analysis via API."""
from sqlalchemy import create_engine, text
import urllib.request
import json

DB = "sqlite:////Users/michelwinkels/Documents/Vibecoding/CommentMine/backend/commentmine.db"
engine = create_engine(DB, connect_args={"check_same_thread": False})

# Reset
with engine.connect() as conn:
    conn.execute(text("DELETE FROM opportunity_comments"))
    conn.execute(text("DELETE FROM opportunities"))
    conn.execute(text("UPDATE raw_comments SET analyzed = 0"))
    conn.commit()
    total = conn.execute(text("SELECT count(*) FROM raw_comments WHERE analyzed = 0")).scalar()
    print(f"Reset {total} comments to unanalyzed")

# Trigger analysis via API
print("Triggering analysis...")
req = urllib.request.Request(
    "http://localhost:8000/api/analyze",
    data=json.dumps({"max_comments": total}).encode(),
    headers={"Content-Type": "application/json"},
    method="POST",
)
with urllib.request.urlopen(req) as resp:
    result = json.loads(resp.read())
    print(f"Analysis result: {json.dumps(result)}")

# Check results
with engine.connect() as conn:
    opps = conn.execute(text("SELECT id, title, total_score FROM opportunities ORDER BY total_score DESC")).fetchall()
    print(f"\n{len(opps)} opportunities found:")
    for opp_id, title, score in opps:
        print(f"  {score:5.1f} | {title}")
