[← GripperX case study](README.md) · [← Portfolio](../../README.md)

# GripperX integration guide: from a navigation goal to wheel motion and back

**Audience:** developers integrating a ROS 2 robot with a microcontroller drivetrain.
**Goal:** follow one signal path end to end and know what to check first at each interface.

> **Evidence scope.** This guide is written from the team's archived software snapshot, wiring records, and development notes. Numbers marked *historical team measurement* come from those records; the raw logs are not part of this portfolio. Commands are not given as copy-paste instructions because the snapshot is not published here. My own contribution to GripperX was the electronics and wiring, demonstration recording, and training a machine-learning model for the arm.

## 1. The system in one picture

![GripperX architecture: Raspberry Pi control stack, ESP32 drive interface, separate steering and arm buses, sensor feedback](architecture.svg)

| Layer | Runs on | Talks to | Interface |
|---|---|---|---|
| Goal intake and validation | Raspberry Pi 5 · ROS 2 Jazzy · Ubuntu 24.04 | External aerial-detection system | rosbridge WebSocket → transport node → goal gateway |
| Navigation | Raspberry Pi 5 · Nav2 | Swerve controller | `NavigateToPose` action → velocity commands |
| Swerve control | Raspberry Pi 5 · `ros2_control` (C++) | Hardware interface | 4 steering positions + 4 wheel velocities |
| Drivetrain | ESP32-S3 · C++ firmware · micro-ROS | Two Cytron MDD10A dual-channel drivers, four geared DC motors | Serial micro-ROS agent; 4 × PWM/direction pairs |
| Steering | Steering-servo bus driven from the Pi | Four steering servos | Separate serial servo bus |
| Feedback | ESP32-S3 pulse counters | Quadrature encoders (A/B) | 3.3 V logic, common ground |
| Sensing | LD06 2D LiDAR | Localization stack | Filtered scans feed localization and navigation; wheel odometry feeds state estimation |

## 2. Follow one path: goal → wheel → feedback

1. **A target arrives.** The external system sends collection targets over a rosbridge WebSocket. A transport node forwards them to the **goal gateway**.
   *First check:* the gateway converts coordinates into the calibrated map frame and publishes a preview. If the preview is offset, check the incoming coordinates and their transform into the map frame before debugging navigation.
2. **The goal is authorized.** Local arming and the gateway's execution setting decide whether the goal is dispatched.
   *First check:* if nothing moves, confirm the robot is armed and execution is enabled before debugging Nav2.
3. **Nav2 plans a path and publishes velocity commands.** Nav2 accepts a `NavigateToPose` goal and outputs velocity commands; a command multiplexer forwards them in autonomous mode.
   *First check:* confirm the multiplexer is in autonomous mode; navigation commands are only forwarded there.
4. **Velocities become wheel commands.** The swerve controller turns forward, lateral, and angular velocity into four steering angles and four wheel speeds, within the steering limits.
5. **Commands reach the motors.** The hardware interface sends drive commands through the serial micro-ROS agent to the ESP32-S3, which outputs one PWM/direction pair per motor channel. Steering angles go to the servo bus from the Pi.
   *First check:* the physical motor channel, encoder polarity, software wheel label, and steering-servo ID must all agree. A mismatch shows up as a wheel turning the wrong way or the wrong wheel responding.
6. **Feedback returns.** Encoder A/B signals feed the ESP32-S3 pulse counters. Wheel position and velocity return through the hardware interface, with per-wheel feedback status so downstream nodes know where each value came from. The interface also monitors command freshness.

## 3. Engineering example: decoupling sampling from telemetry

Encoder acquisition was originally tied to telemetry publication. The team's firmware rework separated them: sampling targets **200 Hz**, the wheel-state scheduler targets **30 Hz**.

| Quantity | Value | Evidence type |
|---|---:|---|
| Encoder scale | 3,200 counts per output revolution | Historical team measurement |
| Telemetry rate before rework | 8.496 Hz | Historical team measurement |
| Telemetry rate after rework | 29.999 Hz | Historical team measurement |
| Sampling / scheduler cadence | 200 Hz / 30 Hz | Firmware target values |

**Why it matters for integrators:** independent sampling makes velocity estimates less sensitive to communication timing, and the 30 Hz telemetry target matches the Pi's control update rate.

## 4. Testing without hardware

The Gazebo twin uses the same swerve controller as the physical robot, with simulated sensors and a mock pickup action. RViz shows the map, LiDAR scan, robot pose, and target previews. Use it to test goal handling and navigation before enabling the drivetrain.

## 5. Known limits

- In the archived snapshot, the team had yet to finish rotation calibration or field-test the recovery behaviors.
- The arm runtime in the snapshot executes calibrated servo poses; performance figures for the trained model would need the training artifacts, which are not included.
- The rates above are historical; current performance needs a fresh hardware evaluation.
