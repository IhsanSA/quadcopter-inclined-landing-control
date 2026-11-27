# Attitude and Altitude Control of an Electric Quadcopter Landing on Inclined Surfaces

This is the editable source and numerical supplement for the English conference manuscript. The main file is main.tex. The byline is anonymous pending confirmation of the publication name and affiliation.

## Build the paper

Upload the ZIP to Overleaf as a project, select main.tex, and choose pdfLaTeX. A local TeX Live or MiKTeX installation with IEEEtran and the standard packages listed in the preamble can also build the paper.

~~~bash
latexmk -pdf main.tex
~~~

Equivalently, run pdfLaTeX, BibTeX, pdfLaTeX, and pdfLaTeX. The source uses the IEEEtran conference class on A4 paper. Complete vector figures and generated tabular files are already included. No Python execution is needed to typeset the paper.

## Repeat the experiments

The supplement contains the executed notebook, dependency versions, archived case registers, and the check used to compare a fresh run with the release. After installing the dependencies, the experiment can run offline. The notebook includes a checksum-identified binned snapshot of the public free-flight log used for the propulsion check. The study uses deterministic inputs. Python 3.12.14 was used for this edition.

For an interactive run, open supplement/Quadcopter_Inclined_Landing.ipynb in Jupyter, select the matching Python environment and choose **Restart Kernel and Run All Cells**. The notebook and original register column names are in Indonesian. The manuscript, table generator, and this guide are in English.

For a command-line replay from the project root, use a new destination for each run.

~~~bash
python -m pip install -r supplement/requirements.txt
python supplement/uji_proyek.py periksa
python supplement/uji_proyek.py ulang --output results_replay
~~~

The first command in the Python script checks the case registers, outcome counts, energy accounting, and step-size tests. The second executes all code cells and compares the eight exported tables against the released tables. Text classifications must match. Numerical comparisons use relative and absolute tolerances of 10⁻⁶. The release contains 420 nominal case–method entries, 228 sensitivity entries, seven baseline checks, and 18 half-step comparisons. Six of the 70 nominal starting geometries are inadmissible for every method.

## Follow a reported result

| File | What it contains |
| --- | --- |
| supplement/bukti/nominal.csv | All 420 nominal case records, including six acceptance checks per admissible case. Use case_id to find N-227/228, N-275/276, and N-338/339. |
| supplement/bukti/sensitivitas.csv | The 228 single-factor sensitivity records. S-068 is the 13-mm foot case with a body clearance violation despite stable support. |
| supplement/bukti/manfaat_per_sel.csv and pasangan.csv | The C-to-R matched results for each family and summaries for all mode comparisons. |
| supplement/bukti/rata_rata_setara.csv | Six-way averages on the 36 geometries completed by all six variants. |
| supplement/bukti/hover.csv, uji_dasar.csv, and langkah_waktu.csv | Isolated hover comparisons, baseline checks, and half-step numerical checks. |
| figure-data/ | Numerical inputs for the operating map and the two approach traces. |
| tables/ and figures/ | The four generated data tables and three vector figures used in the manuscript. The controller-gain table is written in main.tex. |

In the registers, slope and heading are in degrees. h_D is the initial height of the hub-plane center divided by the 55-mm propeller diameter. Rotor and body clearance, foot slip, and height RMSE are in millimeters. impact_normal_ms is the first-foot closing speed in meters per second and is multiplied by 1,000 for the manuscript. E_load_J is rotor load energy in joules. It integrates load torque times rotor speed and excludes the initial preparation phase. All times labeled t_touch_s start at initialization. The descent command occurs at 2.45 s.

Regenerate the numerical tables from the released case registers and render every figure after a model rerun as follows.

~~~bash
python build_tables.py
python rebuild_figure_data.py
python make_figures.py
latexmk -pdf main.tex
~~~

The two positions of compensation are implemented explicitly. Collective mode modifies total thrust before allocation. Per-rotor mode modifies each allocated rotor force. The common-success energy table and within-family paired table use different denominators. No benchmark of electrical battery energy or physical inclined touchdowns on this airframe is included.
