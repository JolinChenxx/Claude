"""astra 1210-H: the scorecard must not depend on row order and must flag missing primary frames."""
import shutil
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "results/T077/pe2_thin_G0wr/it13/image_v3r_t28"
sys.path.insert(0, str(ROOT / "scripts"))


@pytest.mark.skipif(not (SRC / "metrics_b_sa_high.csv").exists(), reason="it13 metrics not present")
def test_shuffled_rows_and_missing_frame(tmp_path):
    import scorecard_p1 as sc
    em, s = sc.exp_tables()
    base = sc.score(SRC, None, em, s)
    d = tmp_path / "shuf"
    d.mkdir()
    m = pd.read_csv(SRC / "metrics_b_sa_high.csv")
    m.iloc[::-1].to_csv(d / "metrics_b_sa_high.csv", index=False)
    shuf = sc.score(d, None, em, s)
    for k in ("L trend log-RMSE 80-250 ns", "L730/L300 (exp 0.107)", "L trend log-RMSE >=150 / all"):
        assert shuf[k] == base[k]
    m[m.t_ns != 260].to_csv(d / "metrics_b_sa_high.csv", index=False)
    assert "INCOMPLETE" in sc.score(d, None, em, s)["primary mean |d sigma_z| (um)"]
    m[m.t_ns != 300].to_csv(d / "metrics_b_sa_high.csv", index=False)
    with pytest.raises(ValueError):
        sc.score(d, None, em, s)
