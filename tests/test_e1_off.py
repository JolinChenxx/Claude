"""Without lip_tables/e1.txt the solver is byte for byte the reference build (LIP_REF_EXE: a build of 2126881a; LIP_SERIAL_EXE: this one)."""
import pytest

from test_sync_coupling import T_PL, Server, built, crater_table, outputs, pluto_run, short_case  # noqa: F401

TWO = "LIP_REF_EXE", "LIP_SERIAL_EXE"


def same(a, b):
    assert outputs(a) == outputs(b) and (a / "gasbins.bin").read_bytes() == (b / "gasbins.bin").read_bytes()


def test_table_run(built, tmp_path):  # noqa: F811
    for exe in TWO:
        pluto_run(tmp_path / exe, exe=exe, bins=True, source=built / "old_out/target_source.bin", crater=crater_table(built / "old_out"))
    same(*(tmp_path / exe for exe in TWO))


@pytest.mark.parametrize("box", [20])
def test_live_r1(box, short_case, tmp_path):  # noqa: F811
    for exe in TWO:
        (tmp_path / exe).mkdir()
        srv = Server(short_case, tmp_path / exe, t_end=T_PL)
        pluto_run(tmp_path / exe / "run", exe=exe, bins=True, sync={**srv.info, "wall_heat": 1, "knight_settle": 1}, box=box)
        assert srv.p.wait(60) == 0
    same(*(tmp_path / exe / "run" for exe in TWO))
