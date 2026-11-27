# SH2600 TRIGA Research Reactor Simulator Lab

Native Linux build, deterministic batch simulation runner, validated physics bug fixes, datasets, figure generation scripts, and final laboratory report for the KTH **SH2600 Reactor Physics** exercises using the Jožef Stefan Institute (JSI) TRIGA Mark II research reactor simulator.

## Deliverables

- **Final Report:** [SH2600_Reactor_Simulator_Report.pdf](SH2600_Reactor_Simulator_Report.pdf) (15 pages; LaTeX source in [report/SH2600_Reactor_Simulator_Report.tex](report/SH2600_Reactor_Simulator_Report.tex))
- **Report & Plotting Sources (`report/`):**
  - `report/SH2600_Reactor_Simulator_Report.tex` — Complete LaTeX report covering Exercises 1–3
  - `report/generate_all_figures.py` — Generates all four publication figures from `clean_data/`
  - `report/figures/` — Generated figures (`fig_ex1_kinetics.png`, `fig_ex2_bode.png`, `fig_ex3_temp.png`, `fig_ex3_xenon.png`)
  - `report/Makefile` — Run `make` inside `report/` to rebuild figures, PDF, and copy to root
- **Simulation Datasets (`clean_data/`):**
  - **Exercise 1 (Zero-Power Kinetics):** `ex1_crit_src.dat`, `ex1_super.dat`, `ex1_super_src.dat`, `ex1_scram.dat`, `ex1_scram_src.dat`, `ex1_nodelay.dat`
  - **Exercise 2 (BWR Frequency Response):** `ex2_T1600.dat` – `ex2_T2.dat` (10 periods: 0.2–160 s) and `ex2_bwr_meta.txt`
  - **Exercise 3 (Feedback & Poisoning):** `ex3_temp.dat` (fuel temperature feedback, $T_0 = 22.00\,^\circ\mathrm{C}$), `ex3_xe_full.dat` (90 h $^{135}\mathrm{Xe}$ poisoning at 50 kW)
- **Patched Simulator Submodule (`Research-Reactor-Simulator/`):**
  - Fork of [`ijs-f8/Research-Reactor-Simulator`](https://github.com/ijs-f8/Research-Reactor-Simulator) containing local physics, memory-safety, and Linux build fixes (upstream issues [#7](https://github.com/ijs-f8/Research-Reactor-Simulator/issues/7)–[#10](https://github.com/ijs-f8/Research-Reactor-Simulator/issues/10)) plus the headless batch driver [`clean_runner.cpp`](Research-Reactor-Simulator/clean_runner.cpp).

## Reproducing Locally

```bash
# 1. Clone with submodules (includes patched Research-Reactor-Simulator and ext/ deps)
git clone --recursive https://github.com/fam007e/sh2600-triga-simulator-lab.git
cd sh2600-triga-simulator-lab

# 2. Build the simulator GUI and headless runner
cd Research-Reactor-Simulator
cmake -B build_linux -DCMAKE_BUILD_TYPE=Release
cmake --build build_linux -j"$(nproc)"
g++ -O3 -std=c++17 -Iinclude -Iext/cereal/include -Iext/eigen -Iext/glfw/include -Iext/nanovg/src \
    clean_runner.cpp src/Simulator.cpp src/ScriptCommand.cpp build_linux/libnanogui.a \
    -lGL -lXxf86vm -lXrandr -lXinerama -lXcursor -lXi -lX11 -lpthread -lrt -ldl \
    -o build_linux/clean_runner

# 3. Regenerate datasets, figures, and PDF report
./build_linux/clean_runner all ../clean_data
cd ../report && make all
```

> **Note:** Course handouts and copyrighted journal reference PDFs belong in `references/` locally and are excluded from version control via `.gitignore`.
