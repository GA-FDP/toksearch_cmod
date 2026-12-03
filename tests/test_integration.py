"""Live-origin tests: read real C-Mod data over Pelican and check the values
against MIT PSFC's reference output.

These are marked `integration` and excluded from the conda test phase -- they
need a BEARER_TOKEN for the fdp-cmod namespace and the FDP environment
(run them under `fdp -D cmod run`, not bare pytest).

    fdp -D cmod run python -m pytest tests/ -m integration -v

The expected values are the ones published in the READMEs of MIT's fdp-cmod
repo, produced on Ubuntu 24.04 / gfortran 13 against a local copy of the C-Mod
archive. Reproducing them here -- on a different OS, a different gfortran, a
conda-forge MDSplus build, and over Pelican rather than local disk -- is what tells us
the port is faithful, so they are pinned exactly rather than approximately (see EXACT_MEANS).

Every node below is unreadable without this package's native half: the
libraries fail with LibKEYNOTFOU and the TDI functions with TdiUNKNOWN_VAR.
"""

import os

import numpy as np
import pytest

pytestmark = pytest.mark.integration

mds = pytest.importorskip("MDSplus")

# The "trophy shot" MIT used for its reference values: the largest production
# shot of 2016, C-Mod's final operating year.
TROPHY_SHOT = 1160930043

# Mark Winkel's published baseline. mean values are exact repr()s.
TDI_CASES = [
    ("load_spect_rois.py", "SPECTROSCOPY.CHROMEX2.SETUP:ROI_CALCED", 96, 269.3229166666667),
    ("dpcs_concatenate.fun", "HYBRID.DPCS.LOADABLES.WAVE_SYNC.P:POUT_01", 15, -5.865228176116943),
    ("probe_control.fun", "EDGE.OMEGATRON.PROBES.G_1.P0:BYTE_OUT", 1, 87.0),
    ("probe_control2.fun", "EDGE.PROBES.ABLIM.RFA.P0:BYTE_OUT", 1, 35.0),
    ("transpose_matrix.fun", "MHD.XTOMO.BRIGHTNESSES.ARRAY_1:CHORD_ANGLES", 38, 2.3458559048556844),
]

# Nodes routed through libIMSL.so / libMMUL.so.
IMSL_CASES = [
    ("ENGINEERING.POWER_SYSTEM.CORRECT_COIL:BMN", -1.2339813892925378e-10 + 4.874565195933656e-10j),
    ("MHD.ANALYSIS:RECON_VAC:BP_CURRENT", -512568.25),
    ("MHD.ANALYSIS.NON_AXISYM:BMN_APPLIED:BMN_FFT", -2.5001371639632453e-08 + 9.876164597244497e-08j),
    ("MHD.ANALYSIS.NON_AXISYM:BMN_APPLIED:BMN_JACOBIAN", -5.628500332477415e-08 + 2.215767409552427e-07j),
    ("MHD.ANALYSIS.NON_AXISYM:BMN_OH1WIND:BMN_FFT", -1.026594873110298e-06 + 7.615551744777349e-09j),
    ("MHD.ANALYSIS.NON_AXISYM:BMN_OH1WIND:BMN_JACOBIAN", -2.3205241177493008e-06 + 1.7550819464418055e-08j),
    ("MHD.ANALYSIS.NON_AXISYM:BMN_OH2LWIND:BMN_FFT", -1.753210017341189e-05 - 2.2854296233276727e-08j),
    ("MHD.ANALYSIS.NON_AXISYM:BMN_OH2LWIND:BMN_JACOBIAN", -3.9929203921929e-05 - 5.2485940926771946e-08j),
    ("MHD.ANALYSIS.NON_AXISYM:BMN_OH2UWIND:BMN_FFT", 2.2579299184144475e-05 + 1.8251567368565702e-08j),
    ("MHD.ANALYSIS.NON_AXISYM:BMN_OH2UWIND:BMN_JACOBIAN", 5.137104380992241e-05 + 4.2364007413198124e-08j),
    ("MHD.ANALYSIS.NON_AXISYM:BMN_TFBUS:BMN_FFT", -7.823136002116371e-06 - 1.5530200471403077e-05j),
    ("MHD.ANALYSIS.NON_AXISYM:BMN_TFBUS:BMN_JACOBIAN", -1.7759199181455187e-05 - 3.526316140778363e-05j),
    ("MHD.ANALYSIS.NON_AXISYM:BMN_TLT_SHFT:BMN_FFT", 4.7633332656005223e-07 + 4.91718594730628e-07j),
    ("MHD.ANALYSIS.NON_AXISYM:BMN_TLT_SHFT:BMN_JACOBIAN", 1.0945027497655246e-06 + 1.1643659263427253e-06j),
    ("MHD.ANALYSIS.NON_AXISYM.MODEL:A_COIL_COEFS:FFT_COEFS", -1.2339813892925378e-10 + 4.874565195933656e-10j),
    ("MHD.ANALYSIS.NON_AXISYM.MODEL:A_COIL_COEFS:JACOB_COEFS", -2.778026975125414e-10 + 1.0936334060573927e-09j),
]

# Plasma current. The headline case: \IP is simply not readable without HYBEXE.
HYBEXE_NODE = "MHD.MAGNETICS.PROCESSED.CURRENT_DATA.IP"
HYBEXE_NSAMP = 14336
HYBEXE_MEAN = -499357.34375


# The same 22 means accumulated in float64 (complex128), pinned exactly.
#
# MIT's values above are numpy-1.x means of float32/complex64 data, and so
# depend on numpy's float32 summation order -- which numpy 2 changed. On
# 2026-12-02 the raw arrays were bit-identical between the mdsplus-xrdcl fork
# (numpy 1.26, where MIT's values reproduce exactly) and stock MDSplus with
# mdsip-pelican (numpy 2.5, where 14 of them miss in the 6th-7th digit). The
# float64 means below were identical in both, so they are the exact check;
# MIT's numbers are still asserted, to float32 precision.
EXACT_MEANS = {
    "SPECTROSCOPY.CHROMEX2.SETUP:ROI_CALCED": 269.3229166666667,
    "HYBRID.DPCS.LOADABLES.WAVE_SYNC.P:POUT_01": -5.865227111180624,
    "EDGE.OMEGATRON.PROBES.G_1.P0:BYTE_OUT": 87.0,
    "EDGE.PROBES.ABLIM.RFA.P0:BYTE_OUT": 35.0,
    "MHD.XTOMO.BRIGHTNESSES.ARRAY_1:CHORD_ANGLES": 2.3458559048556844,
    "ENGINEERING.POWER_SYSTEM.CORRECT_COIL:BMN": (-1.2339832343920465e-10+4.874564580084346e-10j),
    "MHD.ANALYSIS:RECON_VAC:BP_CURRENT": -512568.26991962537,
    "MHD.ANALYSIS.NON_AXISYM:BMN_APPLIED:BMN_FFT": (-2.5001233598153496e-08+9.876157256669077e-08j),
    "MHD.ANALYSIS.NON_AXISYM:BMN_APPLIED:BMN_JACOBIAN": (-5.6284485320864255e-08+2.2157668822429195e-07j),
    "MHD.ANALYSIS.NON_AXISYM:BMN_OH1WIND:BMN_FFT": (-1.026593012551915e-06+7.614458203237836e-09j),
    "MHD.ANALYSIS.NON_AXISYM:BMN_OH1WIND:BMN_JACOBIAN": (-2.3205242046869033e-06+1.755165662162752e-08j),
    "MHD.ANALYSIS.NON_AXISYM:BMN_OH2LWIND:BMN_FFT": (-1.7532103242749183e-05-2.2854642746818216e-08j),
    "MHD.ANALYSIS.NON_AXISYM:BMN_OH2LWIND:BMN_JACOBIAN": (-3.992919109912402e-05-5.2486187281825994e-08j),
    "MHD.ANALYSIS.NON_AXISYM:BMN_OH2UWIND:BMN_FFT": (2.2579302537001546e-05+1.8251861993946397e-08j),
    "MHD.ANALYSIS.NON_AXISYM:BMN_OH2UWIND:BMN_JACOBIAN": (5.137105409093831e-05+4.236402713230983e-08j),
    "MHD.ANALYSIS.NON_AXISYM:BMN_TFBUS:BMN_FFT": (-7.823134858188269e-06-1.5530199330516467e-05j),
    "MHD.ANALYSIS.NON_AXISYM:BMN_TFBUS:BMN_JACOBIAN": (-1.7759199135764343e-05-3.5263162890437464e-05j),
    "MHD.ANALYSIS.NON_AXISYM:BMN_TLT_SHFT:BMN_FFT": (4.7633283124550485e-07+4.917184265798154e-07j),
    "MHD.ANALYSIS.NON_AXISYM:BMN_TLT_SHFT:BMN_JACOBIAN": (1.0945026899331535e-06+1.1643662043975973e-06j),
    "MHD.ANALYSIS.NON_AXISYM.MODEL:A_COIL_COEFS:FFT_COEFS": (-1.2339832343920465e-10+4.874564580084346e-10j),
    "MHD.ANALYSIS.NON_AXISYM.MODEL:A_COIL_COEFS:JACOB_COEFS": (-2.778027391459048e-10+1.0936337251642589e-09j),
    "MHD.MAGNETICS.PROCESSED.CURRENT_DATA.IP": -499357.3787710015,
}

# float32 carries ~7 significant digits; MIT's float32-accumulated means sit
# within this of the float64 ones.
MIT_RTOL = 1e-5


def _mean64(data):
    return np.mean(data, dtype=np.complex128 if np.iscomplexobj(data) else np.float64)


def _check(node, data, mit_value):
    got = _mean64(data)
    assert got == EXACT_MEANS[node]
    assert abs(got - mit_value) <= MIT_RTOL * abs(mit_value)


@pytest.fixture(scope="module")
def cmod_tree():
    if not os.getenv("BEARER_TOKEN"):
        pytest.skip("BEARER_TOKEN not set; needs credentials for the fdp-cmod namespace")
    try:
        return mds.Tree("cmod", TROPHY_SHOT)
    except Exception as exc:  # pragma: no cover - environment dependent
        pytest.skip(f"cannot open C-Mod tree over Pelican: {exc}")


@pytest.mark.parametrize("func,node,count,expected", TDI_CASES, ids=[c[0] for c in TDI_CASES])
def test_custom_tdi_functions(cmod_tree, func, node, count, expected):
    """The five custom TDI functions evaluate, and agree with MIT's values."""
    data = cmod_tree.getNode(node).record.data()
    assert data.size == count
    _check(node, data, expected)


@pytest.mark.parametrize("node,expected", IMSL_CASES, ids=[c[0] for c in IMSL_CASES])
def test_imsl_backed_nodes(cmod_tree, node, expected):
    """Nodes whose expressions call into libIMSL.so / libMMUL.so."""
    _check(node, cmod_tree.getNode(node).record.data(), expected)


def test_plasma_current_via_hybexe(cmod_tree):
    """\\IP -- the reason libHYBEXE.so has to ship at all."""
    data = cmod_tree.getNode(HYBEXE_NODE).record.data()
    assert len(data) == HYBEXE_NSAMP
    _check(HYBEXE_NODE, data, HYBEXE_MEAN)
