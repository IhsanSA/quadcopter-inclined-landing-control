# Simulation Workflow Pseudocode

This document explains the simulation sequence without publishing executable implementation code or numerical model coefficients.

## Study setup

```text
DEFINE quadcopter geometry, motor behavior, command limits, slope, and landing feet
DEFINE rigid-body, ground-effect, and foot-contact models
PREPARE cascaded PID and LQI controllers
CREATE six cases: PID-0, PID-C, PID-R, LQI-0, LQI-C, and LQI-R
KEEP gains fixed within each controller family
DEFINE landing acceptance criteria and result records
```

## Scenario grid and initial geometry

```text
FOR each slope, initial hover height, and vehicle heading:
    PLACE the vehicle above the inclined plane
    CALCULATE foot positions, body clearance, and swept-disk clearance

    IF a foot already touches the plane
       OR a required initial clearance is insufficient:
        MARK this geometry inadmissible for all controller cases
        RECORD the exclusion
        CONTINUE
    END IF
```

The nominal grid uses seven slope angles, five hover heights expressed in propeller diameters, and two headings.

## Simulate each controller case

```text
    FOR each of the six controller cases:
        INITIALIZE vehicle state, motor state, and controller state
        SET references for preparation, hover, and descent

        WHILE no terminal condition has occurred:
            READ position, attitude, velocity, and angular rate
            UPDATE the reference for the current phase
            CALCULATE each rotor's distance to the plane

            AT each controller update:
                CALCULATE altitude and attitude errors
                COMPUTE total-thrust and body-moment requests

                IF mode is 0:
                    ALLOCATE commands without compensation
                ELSE IF mode is C:
                    ESTIMATE ground effect at the hub-plane center
                    CORRECT collective thrust before allocation
                ELSE:
                    ALLOCATE commands to individual rotors
                    CORRECT each rotor command using its plane distance
                END IF

                APPLY motor limits and controller anti-windup

            UPDATE motor response
            APPLY plant ground effect to rotor thrust and torque
            DETECT contact for each landing foot

            FOR each contacting foot:
                CALCULATE normal force and friction
                UPDATE accumulated foot slip
            END FOR

            IF first foot contact occurs:
                RECORD contact time and normal contact speed
                START motor ramp-down
            END IF

            ADVANCE the rigid-body state
            RECORD clearances, commands, loads, and contact data
            CHECK clearance, tilt, slip, and stable-support criteria

            IF a failure criterion is reached:
                RECORD the first failure cause
                STOP this run
            ELSE IF stable-landing criteria are satisfied:
                MARK the run as passed
                STOP this run
            ELSE IF the time limit is exceeded:
                RECORD a timeout
                STOP this run
            END IF
        END WHILE

        CALCULATE peak tilt and altitude error before first contact
        CALCULATE rotor mechanical load energy by phase
        SAVE outcome and metrics
    END FOR
END FOR
```

## Compare methods and check sensitivity

```text
COUNT passes and failures by cause for each controller
MAP outcomes over slope and hover height

FOR each controller family:
    MATCH collective and per-rotor cases by identical initial geometry
    COMPARE landing status

    FOR pairs where both cases pass:
        COMPARE peak tilt, altitude error, and rotor load energy
        CHECK practical-benefit limits
    END FOR
END FOR

SELECT geometries passed by all six controllers
COMPARE phase energy and contact speed on the shared set

REPEAT selected cases with changed aerodynamic and contact assumptions
REPEAT selected cases with a smaller simulation step
COMPARE outcomes and failure causes
```

## Compensation modes

- **0 — No compensation.** Apply the allocated controller commands directly.
- **C — Collective compensation.** Correct total thrust using hub-plane center height before rotor allocation.
- **R — Per-rotor compensation.** Correct each allocated rotor command using its own distance to the plane.

The public repository contains this high-level workflow and the reported results. To request access to the implementation code, email **ihsan.adinata.ee@gmail.com**.
