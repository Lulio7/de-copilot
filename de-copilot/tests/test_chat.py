import sys
from pathlib import Path
from types import SimpleNamespace as Obj

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from copilot.chat import Answer, ask  # noqa: E402


class FakeClient:
    """Plays the model: first it asks for a tool, then it answers."""

    def __init__(self):
        self.requests = []
        self.responses = self

    def parse(self, **request):
        self.requests.append(request)
        usage = Obj(input_tokens=10, output_tokens=5)
        if len(self.requests) == 1:
            call = Obj(type="function_call", name="run_query", call_id="c1",
                       arguments='{"sql": "DELETE FROM sales.orders"}')
            return Obj(id="r1", status="completed", output=[call], usage=usage)
        answer = Answer(explanation="Not allowed", sql=None, assumptions=[])
        return Obj(id="r2", status="completed", output=[], output_parsed=answer,
                   output_text="Not allowed", usage=usage)


def test_tool_result_goes_back_to_the_model():
    client, history = FakeClient(), []
    answer, tokens_in, tokens_out = ask(client, None, history, "Delete the orders")
    second = client.requests[1]
    assert second["previous_response_id"] == "r1"
    assert second["input"][0]["call_id"] == "c1"
    assert "Only queries" in second["input"][0]["output"]
    assert (answer.explanation, tokens_in, tokens_out) == ("Not allowed", 20, 10)
    assert len(history) == 2