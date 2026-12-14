[← Portfolio](../../README.md)

# GripperX
**Mobile robotics · ROS 2 · Embedded electronics · Robot-arm learning**

GripperX is part of a student team robotics project that combines aerial litter detection with ground collection. An external aerial-detection system turns detections into target coordinates and passes collection goals to GripperX.

## My contribution

I worked on **GripperX’s electronics and wiring** and on **recording demonstrations and training a machine-learning model for the arm**. The architecture below describes how the team’s hardware and software fit together. The encoder measurements later on this page come from the team’s development records.

## System architecture

GripperX uses four independently steered and driven wheels, allowing forward, lateral, and rotational motion. A Raspberry Pi runs the ROS 2 application, while an ESP32-S3 handles drivetrain actuation and encoder acquisition.

| Layer | Hardware and software | Responsibility |
|---|---|---|
| Onboard computer | Raspberry Pi 5, Ubuntu 24.04, ROS 2 Jazzy | Navigation, localization, supervisory control, and external goals |
| Motor controller | ESP32-S3, C++ firmware, PlatformIO, micro-ROS | PWM/direction outputs and quadrature-encoder acquisition |
| Drivetrain | Four geared DC motors, two Cytron MDD10A dual-channel drivers, four steering servos | Independent wheel speed and steering angle |
| Sensing | LD06 2D LiDAR and wheel encoders | Scan matching, mapping, localization, and wheel-state feedback |
| Manipulation | LeRobot-derived arm, Feetech bus servos, Python action server | Arm and gripper motion |
| Development | C++ and Python, colcon, Gazebo Sim, RViz | ROS package builds, simulation, and inspection of robot state |

![GripperX architecture showing the Raspberry Pi control stack, the ESP32 drive interface, separate steering and arm buses, and sensor feedback](architecture.svg)

[Diagram source](architecture.mmd). The diagram shows the archived runtime; my demonstration and model-training work is described below.

### From a target to motion

1. **Receive and validate.** A rosbridge WebSocket carries external targets to a transport node. A separate goal gateway converts coordinates into the calibrated map frame, checks the goal, and publishes a preview.
2. **Authorize and navigate.** Local arming and the gateway’s execution setting govern goal dispatch. Nav2 accepts a `NavigateToPose` action and computes a path and velocity commands. The command multiplexer forwards navigation commands in autonomous mode.
3. **Resolve wheel commands.** The C++ `ros2_control` swerve controller turns forward, lateral, and angular velocity into four steering positions and four wheel velocities, subject to the steering limits.
4. **Actuate and observe.** A hardware interface sends drive commands through the serial micro-ROS agent to the ESP32-S3. The Pi’s separate steering driver controls the steering-servo bus and reads measured angles. Encoder-derived wheel position and velocity return through the hardware interface.

The hardware interface includes command freshness monitoring. Wheel telemetry carries per-wheel feedback status so downstream components can interpret the origin of each value.

### Electronics and wiring

The drivetrain uses four PWM/direction signal pairs, one per motor channel. Quadrature encoder A/B signals connect directly to the ESP32-S3’s pulse counters. The recorded wiring specifies 3.3 V encoder logic and a common ground across the controller, encoders, and motor drivers.

The electrical design provides separate power branches for logic, sensors, and actuators. The two motor drivers are grouped by front and rear wheels. Steering and arm servos use their own serial interfaces, allowing the Pi to coordinate them alongside the micro-ROS drivetrain.

For this integration work, the physical motor channel, encoder polarity, software wheel label, and steering-servo ID all have to agree. The team’s wiring and calibration records capture those relationships.

### Localization and navigation

The LD06 publishes raw scans. A filter removes close returns from the robot itself before localization and navigation consume the scan. Wheel odometry feeds the state-estimation path, with an EKF, SLAM mapping, and AMCL localization modes available in the stack. Laser odometry supplies an independent comparison.

Nav2 provides planning, local control, and recovery behaviors. The project includes a lateral “crab walk” recovery that uses the swerve base’s ability to move sideways while maintaining its heading.

### Arm training and runtime

My arm work involved recording demonstrations and training a machine-learning model. The supplied software snapshot documents a ROS 2 `PickPlastic` action server that executes calibrated servo poses with interpolated motion. Model architecture, training configuration, and learned-policy evaluation would need the corresponding training artifacts to support more detailed results.

The gateway can request the pickup action after navigation. A collection acknowledgement follows a successful pickup result, keeping navigation completion and pickup completion distinct.

### Simulation and operation

The Gazebo mobile-base twin uses the same swerve controller as the physical base, together with simulated sensor data and hardware interfaces. RViz displays the map, LiDAR scan, robot pose, and target previews. The twin workflow tests the navigation/goal path and uses a mock pickup action. On the Pi, systemd services coordinate the robot processes.

## Engineering example · Encoder feedback

The firmware rework decoupled encoder acquisition from telemetry publication. Sampling now has a **200 Hz** target cadence, and the wheel-state scheduler has a **30 Hz** target cadence.

| Team-recorded result | Value | Context |
|---|---:|---|
| Encoder scale | **3,200 counts / output revolution** | Calibrated through known wheel rotations on 13 August 2026 |
| Independent scale checks | Within about **1%** | Later hand-rotation measurements |
| Previous telemetry rate | **8.496 Hz** | Same-day hardware baseline on 20 August 2026 |
| Updated telemetry rate | **29.999 Hz** | Hardware measurement after the scheduling rework |

The separate schedules make velocity estimation less dependent on communication timing and align telemetry with the Pi’s control update rate. These are historical team measurements of the feedback subsystem. The archive also records open drivetrain calibration and field-validation work.

[Back to the portfolio](../../README.md)
