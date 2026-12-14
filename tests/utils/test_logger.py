import pytest

from benderslib.logger import BendersLogger
from tests.support.fakes import scripted


@pytest.mark.parametrize("console", [True, False])
def test_log_file_and_console(console, tmp_path, capsys):
    path = tmp_path / "solver.log"
    bd = scripted(log_to_console=console, log_file=str(path))
    bd.solve()
    assert "BendersLib" in path.read_text()
    assert ("BendersLib" in capsys.readouterr().out) == console


def test_frequency(monkeypatch):
    log = BendersLogger(scripted(log_freq_sec=2))
    monkeypatch.setattr("benderslib.logger.time.perf_counter", lambda: 4)
    assert log.log_line(0, 3) == 3
    assert log.log_line(0, 2) == 4
