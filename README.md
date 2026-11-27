# Attitude and Altitude Control of a Quadcopter Landing on Inclined Surfaces

A reproducible simulation study of how ground effect influences a quadcopter approaching and landing on inclined surfaces. The model is based on the Crazyflie 2.1 Brushless research configuration.

## Control methods

Six controllers compare cascaded PID and linear quadratic integral (LQI) feedback. Each family uses three ground-effect modes: no compensation (0), collective compensation based on center height (C), and rotor-specific compensation based on each rotor’s distance to the surface (R).

## Selected simulation results

- PID-C passed 49 of 64 admissible landing geometries, the highest count in the tested grid.
- Among geometries completed by both compensation variants, rotor-specific compensation reduced median peak tilt by 0.572° for PID and 0.404° for LQI.
- LQI-R recovered seven landings at 20° that timed out under LQI-C. At 25° and 30°, both rotor-specific variants exceeded the 20 mm foot-slip limit in every admissible case.

These are deterministic simulation results. The ground-effect model and contact parameters have not been jointly validated on the physical vehicle. Rotor load energy is mechanical energy, not battery electrical energy.

## Project files

- [Jupyter notebook](paper/supplement/Quadcopter_Inclined_Landing.ipynb) contains the model, experiments, and executed results. The notebook is written in Indonesian.
- [Case registers](paper/supplement/bukti/) contain the nominal, sensitivity, and verification results.
- [IEEE-style paper (PDF)](paper/Quadcopter_Inclined_Landing_IEEE.pdf) and [LaTeX source](paper/main.tex) describe the model, protocol, and results in English.
- [Reproduction guide](paper/README.md) describes dependencies, commands, data definitions, and figure and table generation.

## Run the notebook

Use Python 3.12 and install the pinned dependencies, then open the notebook and run its cells in order. From the repository root:

```bash
python -m pip install -r paper/supplement/requirements.txt
jupyter notebook paper/supplement/Quadcopter_Inclined_Landing.ipynb
```

The released tables can be checked without re-running the simulation:

```bash
cd paper
python supplement/uji_proyek.py periksa
```

For a complete replay and the LaTeX build, follow the reproduction guide.

## Sources and license

Original project code is available under the [MIT License](LICENSE). The notebook cites the Crazyflie system-identification benchmark and includes a checksum-identified binned snapshot used for the free-flight propulsion check. External data and cited materials retain their own terms. The paper is an unpublished manuscript with an anonymous author placeholder.

The benchmark repository did not list a license when checked on 27 November 2026. The embedded snapshot is derived from its flight log. Confirm the upstream terms before redistributing or reusing that snapshot.
