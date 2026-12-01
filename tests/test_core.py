from core.context_manager import ContextManager
from core.nlp_processor import NLPProcessor


def test_nlp_browser_and_app_intents():
    nlp = NLPProcessor()
    res_web = nlp.extract_intent("open chrome to github", [])
    assert res_web["action"] == "system_op"
    assert res_web["parameters"]["url"] == "https://github.com"

    res_app = nlp.extract_intent("launch vscode", [])
    assert res_app["parameters"] == {"task": "launch_app", "app": "code"}


def test_nlp_volume_and_timer_intents():
    nlp = NLPProcessor()
    vol = nlp.extract_intent("set volume 75", [])
    assert vol["parameters"] == {"task": "set_volume", "value": "75"}

    timer = nlp.extract_intent("set a timer for 3 minutes", [])
    assert timer["parameters"] == {"task": "set_timer", "seconds": 180}


def test_context_manager_history_limits():
    ctx = ContextManager(max_history=3)
    for i in range(5):
        ctx.add_message("user", f"msg-{i}")
    history = ctx.get_history()
    assert len(history) == 3
    assert [m["content"] for m in history] == ["msg-2", "msg-3", "msg-4"]
    assert len(ctx.get_recent(2)) == 2
    assert len(ctx.prune_by_chars(max_chars=12)) == 2


def test_nlp_confidence_and_contextual_repeat():
    nlp = NLPProcessor()
    direct = nlp.extract_intent_with_confidence("check cpu stats", [])
    assert direct["confidence"] == 0.92

    ctx = [{"role": "user", "content": "check cpu stats"}]
    replay = nlp.extract_intent_with_confidence("do that again", ctx)
    assert replay["action"] == "system_op"
    assert replay["parameters"]["task"] == "get_stats"
    assert replay["replayed"] is True
    assert replay["confidence"] == 0.78
