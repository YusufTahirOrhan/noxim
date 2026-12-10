# A0: the simulator is the one of round 31 (experiments_v32.py a0)

`git diff --name-only 1bc919f -- src bin/Makefile` at 78eb4cd: no difference.
md5 of `bin/noxim`: cceaf1100ea42de89b88709ad4657253; in `results_v31_review/regression.md`: cceaf1100ea42de89b88709ad4657253 (the same).
The reference build of 1bc919f (`~/lbbin/noxim_1bc919f`, made by `build_ref.sh` in round 30): md5 cceaf1100ea42de89b88709ad4657253 (the same file).

This round adds no option and changes no source file of the simulator. The 84-configuration regression of rounds 14 to 31 is not
repeated: it compares `bin/noxim` with the 1bc919f build, and the two are the same file.

**A0: passed.**
