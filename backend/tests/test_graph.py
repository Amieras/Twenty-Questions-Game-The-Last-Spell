import pytest, uuid
from langgraph.checkpoint.memory import InMemorySaver
from app.game import rules
from app.game.graph import build_graph

def new_game(secret='elephant'):
    graph=build_graph(InMemorySaver())
    config={'configurable':{'thread_id':'test-game'}}
    state={'secret_id':secret,'history':[],'used':0,'hinted':False,'status':'playing','curse_distance':0}
    return graph,config,state

def move(graph,config,state,action,text=None):
    turn={'action':action}
    if text is not None: turn['text']=text
    fresh={'configurable':{'thread_id':str(uuid.uuid4())}}
    return graph.invoke({'secret_id':state['secret_id'],'turn':turn,'history':state['history'],'used':state['used'],'hinted':state['hinted'],'status':state['status'],'curse_distance':state['curse_distance']},fresh)

def test_question_does_not_advance_voldemort():
    graph,config,state=new_game()
    out=move(graph,config,state,'ask','Does it have a trunk?')
    assert out['history'][-1]['text']=='yes'
    assert out['curse_distance']==0
    assert out['used']==1

def test_wrong_guess_advances_100m_and_costs_move():
    graph,config,state=new_game()
    out=move(graph,config,state,'guess','penguin')
    assert out['curse_distance']==100
    assert out['used']==1
    assert out['status']=='playing'

def test_correct_guess_wins_immediately():
    graph,config,state=new_game()
    out=move(graph,config,state,'guess','an Elephant!')
    assert out['status']=='won'
    assert out['used']==1
    assert out['curse_distance']==0

def test_twentieth_move_reveals_secret():
    graph,config,state=new_game()
    out=state
    for _ in range(20):
        out=move(graph,config,out,'ask','Is it made of metal?')
    assert out['used']==20
    assert out['status']=='lost'
    assert any('elephant' in row['text'] for row in out['history'])


def test_wrong_guess_then_right_guess_uses_only_wrong_guess_distance():
    graph,config,state=new_game()
    out=move(graph,config,state,'guess','penguin')
    config={'configurable':{'thread_id':'second-move'}}
    out=move(graph,config,out,'guess','the elephant')
    assert out['status']=='won'
    assert out['curse_distance']==100
