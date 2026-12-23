"""Without lip_tables/e1.txt the solver is byte for byte the reference build (LIP_REF_EXE: a build of 2126881a; LIP_SERIAL_EXE: this one)."""
import pytest

from test_sync_coupling import T_PL, Server, built, crater_table, outputs, pluto_run, short_case  # noqa: F401

TWO = "LIP_REF_EXE", "LIP_SERIAL_EXE"


def same(a, b):
    assert outputs(a) == outputs(b) and (a / "gasbins.bin").read_bytes() == (b / "gasbins.bin").read_bytes()


PARCELS = dict(DROP_M=5e-14, DROP_T0=1e-9, DROP_T1=9e-9, DROP_TB=2835, DROP_VD=344, DROP_A0=1e-7, DROP_TCAP=7020)


@pytest.mark.parametrize("deck", [None, PARCELS], ids=["no_parcels", "parcels"])
def test_table_run(deck, built, tmp_path):  # noqa: F811
    for exe in TWO:
        pluto_run(tmp_path / exe, exe=exe, bins=True, source=built / "old_out/target_source.bin", crater=crater_table(built / "old_out"), deck=deck)
    same(*(tmp_path / exe for exe in TWO))
    rows = (tmp_path / TWO[0] / "droplets.csv").read_text().splitlines()
    assert deck is None or float(rows[-1].split(",")[1]) != 0, rows[:1] + rows[-1:]


@pytest.mark.parametrize("box", [20])
def test_live_r1(box, short_case, tmp_path):  # noqa: F811
    for exe in TWO:
        (tmp_path / exe).mkdir()
        srv = Server(short_case, tmp_path / exe, t_end=T_PL)
        pluto_run(tmp_path / exe / "run", exe=exe, bins=True, sync={**srv.info, "wall_heat": 1, "knight_settle": 1}, box=box)
        assert srv.p.wait(60) == 0
    same(*(tmp_path / exe / "run" for exe in TWO))
