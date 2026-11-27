# Attitude and Altitude Control of a Quadcopter Landing on Inclined Surfaces

**Flight dynamics · Cascaded PID and LQI · Python simulation**

When a level quadcopter descends above a slope, its uphill rotors approach the surface first. This changes the thrust distribution and can tilt the vehicle before a foot touches down. This project asks whether correcting each rotor separately improves the approach and whether the vehicle then comes to rest without sliding.

**49 of 64** admissible geometries passed with collective PID, the widest coverage of the six controllers. **Seven** LQI landings at 20° recovered when compensation moved from the center of the vehicle to each rotor. Both rotor-specific variants reached the surface at 25° and 30°, but every one of those landings exceeded the foot-slip limit.

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/IhsanSA/quadcopter-inclined-landing-control/blob/main/paper/supplement/Quadcopter_Inclined_Landing.ipynb)

[Simulation notebook](paper/supplement/Quadcopter_Inclined_Landing.ipynb) · [Research paper (PDF)](paper/Quadcopter_Inclined_Landing_IEEE.pdf) · [Portfolio poster (PDF)](Quadcopter_Portfolio_Poster.pdf) · [Editable poster](Quadcopter_Portfolio_Poster.pptx)

> **Scope.** The model represents a 40 g Crazyflie 2.1 Brushless with fixed feet and known terrain. A measured free-flight log checks the propulsion model. Inclined touchdowns are simulated.

## Results at a Glance

Each method faced the same 70 combinations of slope, initial height and heading. Six started with inadequate clearance or a foot already at the surface. The remaining 64 form the denominator in each row. A pass requires at least 2 mm of clearance for both the swept propeller disks and the body, timely first contact, stable foot support, and compliance with the tilt and slip limits.

| Feedback | Compensation | Passed / 64 | Approach timeout | Early contact | Excess foot slip |
|---|---|---:|---:|---:|---:|
| PID | None | 47 | 17 | 0 | 0 |
| PID | Collective | **49** | 14 | 0 | 1 |
| PID | Per rotor | 47 | 0 | 2 | 15 |
| LQI | None | 37 | 27 | 0 | 0 |
| LQI | Collective | 42 | 22 | 0 | 0 |
| LQI | Per rotor | 47 | 0 | 2 | 15 |

![Six panels showing how many headings passed at each slope and initial hover height](assets/operating-map.png)

Each cell reports passing headings over admissible headings. A dash means neither heading had an admissible starting geometry. A black corner marks a practical benefit at both headings for per-rotor compensation relative to collective compensation. [Map data](paper/figure-data/grid.csv)

## Compensation Experiment

**Under which conditions does per-rotor compensation help?** At 5° and 10°, both feedback families met the practical-benefit criteria at every tested height and heading. Each comparison required both methods to land, at least 0.20° less peak tilt, at most 1 mm additional altitude RMSE, and at most 3% additional rotor load energy.

| Change from collective to per rotor | PID | LQI |
|---|---:|---:|
| Geometries where both modes passed | 47 | 40 |
| Pairs meeting all practical-benefit criteria | 37 / 47 | 30 / 40 |
| Median reduction in peak tilt | 0.572° | 0.404° |
| Median reduction in altitude RMSE | 0.034 mm | 0.057 mm |
| Previously failed landings recovered | 0 | 7 |
| Previously successful landings lost | 2 | 2 |

**What does a smaller tilt change during descent?** At 15°, an initial height of 1.5 propeller diameters, and a 45° heading, collective LQI drifted downhill. Its lowest foot moved farther from the surface even while the vehicle tracked its vertical reference. Per-rotor LQI reached first contact 1.06 s after the descent command. Collective LQI took 4.33 s. Both then reached stable support.

<img src="assets/approach.png" alt="LQI tilt and lowest foot gap before first contact for collective and per-rotor compensation" width="540">

**What does the energy saving cost?** On the 36 geometries completed by all six methods, the switch from collective to per-rotor LQI reduced mean rotor mechanical load energy from **4.38 to 3.32 J**. Mean normal speed at first foot contact rose from **27.8 to 40.4 mm/s**. Measuring electrical energy would require a voltage–current model or synchronized battery measurements.

[Paired comparisons](paper/supplement/bukti/manfaat_per_sel.csv) · [Common-success averages](paper/supplement/bukti/rata_rata_setara.csv) · [Approach trace](paper/figure-data/approach.csv)

## System Architecture

### Vehicle and surface model

~~~mermaid
flowchart TD
    M["Four motor speeds"] --> G["Ground-effect thrust and rotor torque"]
    S["Inclined plane"] -->|"Axial hub distances"| G
    G --> D["Six-degree-of-freedom vehicle"]
    D -->|"Foot positions and velocities"| F["Normal force and friction"]
    S --> F
    F -->|"Contact forces and moments"| D
    D -->|"Body pose"| X["Check swept-disk and body clearance"]
    S --> X
~~~

### Feedback and landing supervisor

The controller tracks vertical position and attitude while the horizontal position loop holds the approach point. The nonlinear plant applies motor limits, ground effect, gravity and foot contact. First contact triggers a common motor ramp-down over 0.20 s. The feedback gains stay fixed within each family.

~~~mermaid
flowchart TD
    R["Hover and descent reference"] --> C["Cascaded PID or LQI"]
    C --> A["Compensation and thrust allocation"]
    S["Known slope and rotor clearances"] --> A
    A --> M["Motor dynamics and limits"]
    M --> P["Rigid-body dynamics, ground effect and foot contact"]
    P -->|"Position, attitude and rates"| C
    P -->|"First foot contact"| T["Landing supervisor"]
    T -->|"Motor ramp-down"| M
~~~

| Mode | Command applied |
|---|---|
| 0 · Baseline | Allocate total thrust and body moments directly to the four motors. |
| C · Collective | Correct total thrust using the hub-plane center height, then allocate. |
| R · Per rotor | Allocate first, then correct each motor using its own axial distance to the plane. |

The aerodynamic model uses the distance from each hub along its thrust axis. Clearance uses the closest point on the swept disk along the plane normal. These distances differ on an incline. [Geometry figure](paper/figures/geometry.pdf) · [Equations and gains](paper/main.tex)

## Engineering Approach

1. Compare low hover with ground effect enabled and disabled to isolate the disturbance. At one rotor diameter above a 20° slope, facing uphill added 3.32° to peak pitch under baseline PID. Turning to 45° distributed that disturbance across roll and pitch.
2. Test seven inclinations from 0° to 30°, five heights from 0.75 to 2 rotor diameters, and two headings. Record the first failed criterion as well as completed landings.
3. Compare tilt and altitude errors on landings completed by both methods. Compare mean phase energies and contact speeds on the common set completed by all six.
4. Vary aerodynamic and contact parameters at two selected geometries. Reducing modeled foot depth from 17 to 13 mm gave five body-clearance violations and seven timeouts across 12 runs. At 21 mm, all 12 passed.

[Nominal cases](paper/supplement/bukti/nominal.csv) · [Hover comparisons](paper/supplement/bukti/hover.csv) · [Sensitivity cases](paper/supplement/bukti/sensitivitas.csv)

## Numerical Verification

The released notebook reproduced eight result tables within absolute and relative tolerances of 10⁻⁶. The case-register checker covers 420 nominal runs, 228 sensitivity runs and seven baseline checks. Halving the simulation step from 1 ms to 0.5 ms preserved the outcome and failure cause in all 18 refinement runs. A separate calculation reconstructs the portfolio metrics directly from the nominal case register. [Verification commands and expected results](verification/README.md)

## Reproduce the Study

Open the Colab link above to inspect the notebook. The notebook is in Indonesian and the paper is in English. To repeat the verified calculation locally, use Python 3.12 in a fresh environment. From the repository root run the following commands with a new output directory for each replay.

~~~bash
python -m pip install -r paper/supplement/requirements.txt
python paper/supplement/uji_proyek.py ulang --output results_replay
~~~

To check the archived results without installing simulation packages, run `python paper/supplement/uji_proyek.py periksa` and `python verification/check_portfolio.py`. The paper guide includes instructions to regenerate the tables and figures or compile the manuscript. [Reproduction guide](paper/README.md) · [LaTeX source](paper/main.tex) · [Editable manuscript](paper/Quadcopter_Inclined_Landing_IEEE.docx)

## Demonstrated Engineering Skills

Rigid-body and contact modeling, feedback design and thrust allocation, swept-disk clearance analysis, paired controller comparisons, and traceable simulation testing.

## Limitations and Next Steps

- Measure differential thrust at fixed motor speed on the target airframe. Reversing the assumed thrust contrast reversed the tilt benefit in the 10° sensitivity case.
- Measure foot geometry and surface friction before using the simulated pass map for hardware decisions. Heading, contact properties and the slip threshold influence the reported landing envelope.
- Add a uniform correction after allocation to isolate the effect of local height information. In the current comparison, rotor-level correction can also change the requested body moments.

## Sources and License

Original project code is covered by the [MIT License](LICENSE). The unpublished IEEE-style manuscript uses an anonymous byline. The [upstream flight benchmark](https://github.com/idsia-robotics/nanodrone-sysid-benchmark) supplies the source for the notebook’s binned propulsion check. Its repository did not list a license at the November 2026 review. Confirm the upstream reuse terms before redistributing that snapshot. [Bibliography](paper/references.bib)
