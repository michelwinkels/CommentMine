"""Clean seed data and reset for fresh analysis."""
import sys
import os
os.chdir(os.path.dirname(__file__))
sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal, init_db
from app.models import Opportunity, RawComment, Source

init_db()
db = SessionLocal()

# Delete ALL opportunities (seed + old analyzed) for fresh start
all_opps = db.query(Opportunity).all()
print(f"Deleting {len(all_opps)} old opportunities...")
for o in all_opps:
    o.comments.clear()
    db.delete(o)
db.commit()

# Delete seed comments
seed_comments = db.query(RawComment).filter(RawComment.external_id.like('reddit_demo_%')).all()
print(f"Deleting {len(seed_comments)} seed comments...")
for c in seed_comments:
    db.delete(c)
db.commit()

# Reset analyzed flag for all real comments
updated = db.query(RawComment).update({RawComment.analyzed: False})
db.commit()

real_comments = db.query(RawComment).count()
print(f"Ready: 0 opportunities, {real_comments} real comments waiting for analysis")
db.close()
