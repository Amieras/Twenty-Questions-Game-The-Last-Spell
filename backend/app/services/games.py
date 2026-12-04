import threading,uuid
from datetime import datetime,timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from langgraph.checkpoint.memory import InMemorySaver
from ..database import DATABASE_URL
from ..models import Game,User,ProviderKey
from ..game import rules
from ..game.graph import build_graph, set_llm_options, clear_llm_options
from ..security import decrypt_provider_key
def _make_graph():
    if DATABASE_URL.startswith("postgresql"):
        from langgraph.checkpoint.postgres import PostgresSaver
        conn = DATABASE_URL.replace("postgresql+psycopg://", "postgresql://")
        manager = PostgresSaver.from_conn_string(conn)
        saver = manager.__enter__()
        saver.setup()
        return build_graph(saver), manager
    return build_graph(InMemorySaver()), None
_graph, _checkpointer_manager = _make_graph()
_locks:dict[str,threading.Lock]={}
def _lock(gid): return _locks.setdefault(gid,threading.Lock())
def game_view(g):
 s=g.state or {}; status=s.get("status","playing")
 return {"id":g.id,"category":g.category,"history":s.get("history",[]),"used":s.get("used",0),"max":rules.MAX_QUESTIONS,"status":status,"hint_ready":status=="playing" and s.get("used",0)>=rules.HINT_AFTER and not s.get("hinted",False),"hinted":s.get("hinted",False),"answer":rules.BY_ID[g.secret_id]["name"] if status in ("won","lost") else None,"score":g.score,"curse_distance":g.curse_distance,"started_at":g.started_at.isoformat() if g.started_at else None}
def create_game(db,user):
 sid=rules.pick_secret(); sec=rules.BY_ID[sid]; g=Game(id=str(uuid.uuid4()),user_id=user.id,secret_id=sid,category=sec["category"],state={"history":[],"used":0,"hinted":False,"status":"playing","curse_distance":0}); db.add(g); db.commit(); db.refresh(g); return game_view(g)
def get_game(db,user,gid):
 g=db.scalar(select(Game).where(Game.id==gid,Game.user_id==user.id))
 if not g: from fastapi import HTTPException; raise HTTPException(404,"Game not found.")
 return g
def active_game(db,user):
 g=db.scalar(select(Game).where(Game.user_id==user.id,Game.status=="playing").order_by(Game.started_at.desc())); return game_view(g) if g else None
def history(db,user,limit=30):
 rows=db.scalars(select(Game).where(Game.user_id==user.id).order_by(Game.started_at.desc()).limit(max(1,min(limit,100)))).all(); return [game_view(g) for g in rows]
def play_turn(db,user,gid,action,text=None):
 from fastapi import HTTPException
 g=get_game(db,user,gid)
 with _lock(gid):
  db.refresh(g); current=dict(g.state or {})
  if current.get("status","playing")!="playing": raise HTTPException(409,"This game has ended. Start a new game.")
  turn={"action":action}
  if action in ("ask","guess"):
   try: turn["text"]=rules.clean_line(text or "")
   except rules.BadMove as e: raise HTTPException(422,str(e))
  if action=="hint":
   if current.get("hinted"): raise HTTPException(409,"You have already used your hint.")
   if current.get("used",0)<rules.HINT_AFTER: raise HTTPException(409,f"Your hint unlocks after {rules.HINT_AFTER} moves.")
  keyrow=db.scalar(select(ProviderKey).where(ProviderKey.user_id==user.id)); opts={"provider":"fake"}
  if keyrow: opts={"provider":keyrow.provider,"model":keyrow.model,"api_key":decrypt_provider_key(keyrow.encrypted_key)}
  config={"configurable":{"thread_id":g.id}}
  snapshot=_graph.get_state(config)
  if snapshot and snapshot.values:
   graph_input={"turn":turn}
  else:
   graph_input={"secret_id":g.secret_id,"turn":turn,"history":current.get("history",[]),"used":current.get("used",0),"hinted":current.get("hinted",False),"status":current.get("status","playing"),"curse_distance":g.curse_distance}
  set_llm_options(g.id, opts)
  try: result=_graph.invoke(graph_input,config)
  finally: clear_llm_options(g.id)
  g.state={"history":result.get("history",[]),"used":result.get("used",0),"hinted":result.get("hinted",False),"status":result.get("status","playing"),"curse_distance":result.get("curse_distance",g.curse_distance)}; g.used=g.state["used"]; g.status=g.state["status"]; g.curse_distance=g.state["curse_distance"]
  if g.status in ("won","lost") and not g.stats_recorded:
   g.finished_at=datetime.now(timezone.utc)
   if g.status=="won": g.score=max(100,1000-g.used*35); user.wins+=1; user.total_score+=g.score; user.best_score=max(user.best_score,g.score)
   user.games_played+=1; g.stats_recorded=True
  db.commit(); db.refresh(g); return game_view(g)
