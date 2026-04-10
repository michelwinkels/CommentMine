"""Clean seed data and reset for fresh analysis."""
from sqlalchemy import create_engine, text

DB = "sqlite:////Users/michelwinkels/Documents/Vibecoding/CommentMine/backend/commentmine.db"
engine = create_engine(DB, connect_args={"check_same_thread": False})

with engine.connect() as conn:
    conn.execute(text("DELETE FROM opportunity_comments WHERE comment_id IN (SELECT id FROM raw_comments WHERE external_id LIKE 'reddit_demo_%')"))
    conn.execute(text("DELETE FROM raw_comments WHERE external_id LIKE 'reddit_demo_%'"))
    conn.execute(text("DELETE FROM opportunity_comments"))
    conn.execute(text("DELETE FROM opportunities"))
    conn.execute(text("UPDATE raw_comments SET analyzed = 0"))
    conn.commit()
    remaining = conn.execute(text("SELECT count(*) FROM raw_comments")).scalar()
    print(f"Cleaned. {remaining} real comments ready for analysis.")
