# Copyright 2024 General Atomics
# Licensed under the Apache License, Version 2.0.

"""TokSearch C-Mod: Alcator C-Mod data access for the Fusion Data Platform.

At present this package exists to contribute the `cmod` device catalog
(see `toksearch_cmod.data.cmod_yaml`) to the `fdp_schema.catalogs`
entry-point group. C-Mod data is read with the device-neutral
`toksearch.MdsSignal`, in a pipeline that names the device::

    from toksearch import Pipeline, MdsSignal
    pipe = Pipeline(cmod_shots, device="cmod")
    pipe.fetch("ip", MdsSignal(r"\\ip", "magnetics"))

Under ``fdp run`` this works whichever device is the default; when C-Mod is
the default, ``device=`` can be left out. No C-Mod-specific signal classes
are needed yet.
"""

from . import _version

__version__ = _version.get_versions()["version"]
