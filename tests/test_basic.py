from app.services.ranking import score
from app.services.dedup import dedup
def test_ranking():assert score("personalized learning","Personalized Learning Systems")>score("personalized learning","Blockchain Networks")
def test_dedup():
    a={"doi":"10/a","title":"A","year":2024};b={"doi":"10/a","title":"A duplicate","year":2024}
    assert len(dedup([a,b]))==1
