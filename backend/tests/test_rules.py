from app.game import rules
def test_aliases_and_articles():
 assert rules.is_correct("elephant","an Elephant!")
 assert rules.is_correct("bicycle","the bike")
 assert not rules.is_correct("elephant","elephant seal")
def test_trunk_question():
 assert rules.practice_answer("elephant","Does it have a trunk?")=="yes"
def test_validation():
 import pytest
 with pytest.raises(rules.BadMove): rules.clean_line("x")
 with pytest.raises(rules.BadMove): rules.clean_line("x"*201)
def test_hint_never_names_secret():
 for secret in rules.SECRETS:
  assert not rules.mention_secret(secret["id"],rules.fallback_hint(secret["id"]))
