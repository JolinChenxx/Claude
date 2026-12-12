"""astra 1211-J: merge_surftrans must refuse invalid feedback instead of publishing holes or overwrites."""
import numpy as np
import pytest

from lipsim.batch import merge_surftrans


def _write(d, rows, name="surftrans_0.txt"):
    np.savetxt(d / name, np.asarray(rows, float))


def test_valid_grid_merges(tmp_path):
    _write(tmp_path, [[0, 0, 0.9, 1e5], [0, 1, 0.8, 2e5], [1, 0, 0.7, 3e5], [1, 1, 0.6, 4e5]])
    out = np.load(merge_surftrans(tmp_path))
    assert out["trans"].tolist() == [[0.9, 0.8], [0.7, 0.6]]
    assert out["pwall"][1, 1] == 4e5


def test_legacy_three_columns(tmp_path):
    _write(tmp_path, [[0, 0, 0.9], [0, 1, 0.8], [1, 0, 0.7], [1, 1, 0.6]])
    out = np.load(merge_surftrans(tmp_path))
    assert "pwall" not in out.files


def test_hole_raises(tmp_path):
    _write(tmp_path, [[0, 0, 0.9, 1e5], [0, 1, 0.8, 2e5], [1, 0, 0.7, 3e5]])
    with pytest.raises(ValueError, match="incomplete"):
        merge_surftrans(tmp_path)
    assert not (tmp_path / "surface_transmission.npz").exists()


def test_conflicting_duplicate_raises(tmp_path):
    _write(tmp_path, [[0, 0, 0.9, 1e5], [0, 1, 0.8, 2e5], [1, 0, 0.7, 3e5], [1, 1, 0.6, 4e5]])
    _write(tmp_path, [[1, 1, 0.5, 4e5]], "surftrans_1.txt")
    with pytest.raises(ValueError, match="conflicting"):
        merge_surftrans(tmp_path)


def test_identical_duplicate_dropped(tmp_path):
    _write(tmp_path, [[0, 0, 0.9, 1e5], [0, 1, 0.8, 2e5], [1, 0, 0.7, 3e5], [1, 1, 0.6, 4e5]])
    _write(tmp_path, [[1, 1, 0.6, 4e5]], "surftrans_1.txt")
    with pytest.warns(UserWarning, match="identical duplicate"):
        out = np.load(merge_surftrans(tmp_path))
    assert out["trans"][1, 1] == 0.6


def test_nan_raises(tmp_path):
    _write(tmp_path, [[0, 0, np.nan, 1e5], [0, 1, 0.8, 2e5], [1, 0, 0.7, 3e5], [1, 1, 0.6, 4e5]])
    with pytest.raises(ValueError, match="non-finite"):
        merge_surftrans(tmp_path)


def test_segmented_history_raises(tmp_path):
    _write(tmp_path, [[0, 0, 0.9, 1e5]])
    _write(tmp_path, [[0, 0, 0.9, 1e5]], "surftrans_seg000001_000.txt")
    with pytest.raises(RuntimeError, match="segmented"):
        merge_surftrans(tmp_path)
