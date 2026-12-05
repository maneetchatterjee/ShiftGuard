# Installation and execution

Windows CPU work was verified with Python 3.12, MuJoCo 3.3.5 and PyTorch 2.8.0+cpu; the exact installed environment is in outputs/environment_windows.txt. The default system Python 3.14 lacks a binary wheel for MuJoCo 3.3.5; use 3.12 rather than silently changing simulator version.

```powershell
py -3.12 -m venv .venv312
.\.venv312\Scripts\python.exe -m pip install -e '.[test,robot]'
$env:PYTHONPATH = 'src'
.\.venv312\Scripts\python.exe -m pytest tests vendor/safevla/tests -q -p no:cacheprovider
.\.venv312\Scripts\python.exe -m shiftguard.cli audit
.\.venv312\Scripts\python.exe -m shiftguard.cli diagnostic --config configs/diagnostic.json
.\.venv312\Scripts\python.exe -m shiftguard.cli analyze
```

Linux/HPC:

```bash
python3.12 -m venv .venv
.venv/bin/pip install -e '.[test,robot]'
export MUJOCO_GL=egl PYOPENGL_PLATFORM=egl PYTHONPATH="$PWD/src"
.venv/bin/python -m pytest tests vendor/safevla/tests -q -p no:cacheprovider
.venv/bin/python -m shiftguard.cli audit
.venv/bin/python -m shiftguard.cli diagnostic --config configs/diagnostic.json
```

The native LIBERO/OpenVLA pilot requires a separate environment because robosuite 1.4.1 requires MuJoCo 3.1.6 rather than the custom v4 pin. Remote setup scripts show the actual isolated environment procedure. Do not change a shared environment. Pin Torch/torchvision as well as Transformers: an unconstrained timm dependency can install a newer CUDA build that is incompatible with a V100. GPU memory and availability must be checked immediately before load. A100/H100 execution is planned, not measured here; V100 is the verified available host model.

Install external/LIBERO from the official repository and record its commit. Point LIBERO_CONFIG_PATH at an isolated configuration directory, preserving the user's global LIBERO settings. The cached OpenVLA spatial checkpoint and dynamic-code revision are recorded in the pilot manifest; do not redistribute weights without their own license review. Existing expired implicit Hugging Face tokens can break otherwise-public checkpoint resolution; use verified cached offline loading when the necessary files already exist.

The diagnostic resumes completed episode traces and replays delayed ACI updates in their original order. Never change a configuration while reusing a result directory. The run stores config/checkpoint hashes and a completion marker. Delete or move only a deliberately selected run directory after resolving its absolute path and preserving research logs; the pipeline never silently erases failed results.

Saved pose arrays contain float32 time, joint/object positions and mocap position for visualization. They are not complete MuJoCo integration-state checkpoints: velocities, solver warm starts and actuator state are not all retained. Replays use forward kinematics and logged events; they do not recompute contact forces or counterfactual labels. Exact experiment restart is from the seed/initialization and frozen policy, not an arbitrary video frame.

The SLURM script is a template: no Slurm executable was found on the available Landau host. Set your actual account and partition, create logs/ before submission, and validate the GPU request with sbatch --test-only on the real cluster. The Dockerfile is provided but has not been built in this session; it does not establish a tested container image.

Build manuscript PDFs with Tectonic from paper/: `tectonic --keep-logs --outdir ../outputs manuscript.tex` and the same command for supplement.tex. Presentation source generation uses the installed artifact-tool skill; scripts/create_deck_source.py writes into the required external scratch workspace. The static site is independently runnable with `python scripts/build_site.py` and `python -m http.server --directory site/dist`.
