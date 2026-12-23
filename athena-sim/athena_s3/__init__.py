"""Athena Sim, Study 3 (HYPOTHESES_v2_study3): the Study 1 harness with the Study 3 packs, a rewrite task for the
non-naming rules, the section condition and the checkers of the non-naming rules.

Importing these modules changes nothing in the Study 1 modules. athena_s3.install.install() connects the Study 3
parts to the Study 1 runner inside the process that calls it (athena3.py), so every condition that Study 3 shares
with Studies 1 and 2 runs through the same Study 1 and Study 2 code, and the files of those studies stay as frozen.
"""

__version__ = "0.1.0"
