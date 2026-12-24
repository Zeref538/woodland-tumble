# Pasuntok Nga! assignment package

Submit the single portable executable: `Build/Submission/Pasuntok-Nga-Portable-John-Andrei-M-Martinez.exe`. Double-click it to unpack the bundled runtime into a temporary folder and open the game. It waits for the player to close, then removes that temporary runtime. No manual ZIP extraction is required. A lone copied EXE passed a 15-second native launch at 1920x1080 with no logged script exceptions; cleanup was verified. Recreate it with `python Tools/package_portable_exe.py` after packaging the verified game ZIP.

The separate Filipino punch edition is in `Assets/Scenes/PasuntokNga.unity`. Its Windows player is `Build/PasuntokNga/PasuntokNga.exe`, and its portable submission archive is `Build/Submission/Pasuntok-Nga-John-Andrei-M-Martinez-Display-Fix.zip`. Extract the complete archive and launch the EXE inside; the runtime files must stay beside it. Build outputs are local and excluded from Git.

This edition disables jumping, replaces kicks with grounded uppercuts, sends traveling fists for ranged punches and uses short-range three-hit punch barrages. Its title credits John Andrei M. Martinez. The original Rune Rumble scene and Windows build remain separate.

The user's selected rules still differ from the exam's strict straight-punch-only requirement. The fantasy environments, hit meters and knockdown behavior also remain rubric exceptions. Software input tests do not establish real controller feel or clean-machine compatibility. See [the Filipino delivery report](DELIVERY.json).

Rebuild using `GameSetup.PrepareFilipino`, validate using `GameValidation.RunFilipino`, build with `GameSetup.BuildFilipinoWindows`, and package with `python Tools/package_filipino.py`.
