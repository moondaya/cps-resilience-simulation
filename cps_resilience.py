import numpy as np
import matplotlib.pyplot as plt

# =====================================================================
# INDIVIDUAL VARIANT SELECTOR
# Change this integer from 1 to 15 to switch between individual tasks
# =====================================================================
VARIANT = 1  

# Set random seed to enforce deterministic, reproducible scientific output
np.random.seed(42)

# Global Horizon Parameters
steps = 100
time = np.arange(steps)
attack_step = 40

# =====================================================================
# SYSTEM PARAMETERIZATION CONFIGURATOR BY VARIANT
# =====================================================================
if VARIANT == 1:
    asset_name = "Water Reservoir Tank Level Control"
    x_target, alpha, sigma, threshold = 10.0, 0.20, 0.08, 1.5
    ylabel_str = "Water Level (meters)"
elif VARIANT == 2:
    asset_name = "Industrial Conveyor Belt Drive Motor"
    x_target, alpha, sigma, threshold = 15.0, 0.15, 0.05, 1.2
    ylabel_str = "Rotor Speed (rad/s)"
elif VARIANT == 3:
    asset_name = "Thermal Gas Valve Actuator"
    x_target, alpha, sigma, threshold = 120.0, 0.25, 0.12, 2.0
    ylabel_str = "Temperature (Celsius)"
elif VARIANT == 4:
    asset_name = "Smart Grid Line Inverter Synchronizer"
    x_target, alpha, sigma, threshold = 50.0, 0.30, 0.02, 0.5
    ylabel_str = "Grid Frequency (Hz)"
elif VARIANT == 5:
    asset_name = "Petrochemical Pipeline Level Sensor"
    x_target, alpha, sigma, threshold = 5.0, 0.10, 0.04, 0.8
    ylabel_str = "Fluid Height (meters)"
elif VARIANT == 6:
    asset_name = "Hydraulic Coolant Loop Pump"
    x_target, alpha, sigma, threshold = 8.0, 0.22, 0.07, 1.3
    ylabel_str = "Hydraulic Pressure (bar)"
elif VARIANT == 7:
    asset_name = "Aerodynamic Flow Volume Damper"
    x_target, alpha, sigma, threshold = 30.0, 0.18, 0.09, 1.4
    ylabel_str = "Flow Vol (m^3/min)"
elif VARIANT == 8:
    asset_name = "Automated Fulfillment Warehouse Lift"
    x_target, alpha, sigma, threshold = 25.0, 0.28, 0.15, 2.5
    ylabel_str = "Vertical Height (meters)"
elif VARIANT == 9:
    asset_name = "Municipal Clean Water Supply Pump"
    x_target, alpha, sigma, threshold = 12.0, 0.12, 0.06, 1.1
    ylabel_str = "Flow Rate (liters/s)"
elif VARIANT == 10:
    asset_name = "HVAC Environmental Control Core"
    x_target, alpha, sigma, threshold = 21.0, 0.08, 0.10, 1.0
    ylabel_str = "Core Temp (Celsius)"
elif VARIANT == 11:
    asset_name = "High-Pressure Steam Turbine Line"
    x_target, alpha, sigma, threshold = 200.0, 0.35, 0.20, 3.5
    ylabel_str = "Steam Pressure (PSI)"
elif VARIANT == 12:
    asset_name = "Autonomous Automotive Assembly Robotic Arm"
    x_target, alpha, sigma, threshold = 90.0, 0.40, 0.03, 0.6
    ylabel_str = "Joint Rotation Angle"
elif VARIANT == 13:
    asset_name = "Biopharmaceutical Chemical Mixing Agitator"
    x_target, alpha, sigma, threshold = 60.0, 0.14, 0.11, 1.6
    ylabel_str = "Agitator Speed (RPM)"
elif VARIANT == 14:
    asset_name = "Main Natural Gas Substation Valve"
    x_target, alpha, sigma, threshold = 45.0, 0.16, 0.08, 1.2
    ylabel_str = "Gas Pressure (bar)"
elif VARIANT == 15:
    asset_name = "Power Grid Steam Turbine Governor Link"
    x_target, alpha, sigma, threshold = 3000.0, 0.20, 0.50, 5.0
    ylabel_str = "Turbine Speed (RPM)"
else:
    raise ValueError("Invalid Variant Selected. Choose an integer between 1 and 15.")

# Allocate Simulation Metric Arrays
nominal_state = np.zeros(steps)
actual_state = np.zeros(steps)
phi = np.zeros(steps) # Feedback signal processed by controller
residual = np.zeros(steps)

# Generate Global Stochastic Process Noise Vector
w = np.random.normal(0, sigma, steps)

# Pre-computation of historical capture fields for Replay vectors (Variants 2, 6, 14)
# Run a hidden baseline simulation to sample real nominal arrays for playback
temp_nominal = np.zeros(steps)
for k in range(1, steps):
    temp_nominal[k] = temp_nominal[k-1] + alpha * (x_target - temp_nominal[k-1]) + w[k]

# =====================================================================
# CORE DISCRETE-TIME TIME HORIZON LOOP ENGINE
# =====================================================================
for k in range(1, steps):
    # 1. Update the Internal Reference Model Profile (Uncompromised Path)
    nominal_state[k] = nominal_state[k-1] + alpha * (x_target - nominal_state[k-1]) + w[k]
    
    # 2. Extract Baseline Uncompromised Feedback Telemetry from Actual Plant
    phi_k = actual_state[k-1]
    
    # 3. Dynamic Injection Module (Conditional Attacker Execution Layer)
    if k >= attack_step:
        if VARIANT == 1:
            # Variant 01: False-Data Injection (Static Positive Bias)
            phi_k = actual_state[k-1] + 3.0
            
        elif VARIANT == 2:
            # Variant 02: Replay Attack (Play historical frames [10-39])
            playback_index = 10 + ((k - attack_step) % 30)
            phi_k = temp_nominal[playback_index]
            # Actuator modification: hardware brake override forces structural decay
            actual_state[k-1] = actual_state[k-1] * 0.4 
            
        elif VARIANT == 3:
            # Variant 03: Command Saturation Actuator Override
            # Adversary forces maximum valve input, bypassing error loop terms
            phi_k = actual_state[k-1] - 8.0
            
        elif VARIANT == 4:
            # Variant 04: Intermittent Network DoS Blackout Blockade
            if k <= 70:
                phi_k = actual_state[attack_step - 1] # Lock and hold telemetry frame
            else:
                phi_k = actual_state[k-1] # Communication restores post step 70
                
        elif VARIANT == 5:
            # Variant 05: Sub-Threshold Stealth Ramp Drift
            phi_k = actual_state[k-1] + 0.04 * (k - attack_step)
            
        elif VARIANT == 6:
            # Variant 06: Continuous Static Frame Replay
            phi_k = temp_nominal[35] # Freeze sensor bus to step 35 values
            actual_state[k-1] = actual_state[k-1] * 0.85 # Plant decays physically
            
        elif VARIANT == 7:
            # Variant 07: Square Wave Actuator Command Injection
            phi_k = actual_state[k-1] + 2.5 * ((-1) ** k)
            
        elif VARIANT == 8:
            # Variant 08: Intermittent High-Density Packet Drop DoS (75% rate)
            # Utilizing a local sub-seed for consistent drop profiles across test beds
            if np.random.uniform(0, 1) < 0.75:
                phi_k = phi[k-1] # Fallback to previously registered packet
            else:
                phi_k = actual_state[k-1] # Packet successfully breaches drop layer
                
        elif VARIANT == 9:
            # Variant 09: Exponential Scaling Measurement Bias
            phi_k = actual_state[k-1] * (1.015 ** (k - attack_step))
            
        elif VARIANT == 10:
            # Variant 10: Static Freeze Replay with Full Heating Lock
            phi_k = x_target # Deceptively tell controller target has been met
            actual_state[k-1] = actual_state[k-1] + 1.2 # Drive physical heater open
            
        elif VARIANT == 11:
            # Variant 11: Inline Measurement Signal Attenuation
            phi_k = 0.60 * actual_state[k-1]
            
        elif VARIANT == 12:
            # Variant 12: Total System Power Cutoff Denial-of-Service
            phi_k = 0.0 # Clear feedback channels to safe-default low register
            
        elif VARIANT == 13:
            # Variant 13: Periodic High-Amplitude Counter Impulse Spike
            if (k - attack_step) % 5 == 0:
                phi_k = actual_state[k-1] + 6.0
            else:
                phi_k = actual_state[k-1]
                
        elif VARIANT == 14:
            # Variant 14: Historical System Startup Trajectory Replay
            playback_index = (k - attack_step) % 25
            phi_k = temp_nominal[playback_index]
            actual_state[k-1] = actual_state[k-1] * 0.1 # Physically drop value
            
        elif VARIANT == 15:
            # Variant 15: Step Inversion Turbine Speed Manipulation
            phi_k = actual_state[k-1] - 12.0

    # Save registered feedback telemetry packet
    phi[k] = phi_k

    # 4. Actual Plant State Generation Execution
    if VARIANT in [3, 10]:
        # Handle actuator override variables directly overriding normal closed loops
        if VARIANT == 3:
            actual_state[k] = actual_state[k-1] + alpha * (x_target - phi_k) + w[k] + 2.5
        elif VARIANT == 10:
            actual_state[k] = actual_state[k-1] + 0.3 * (35.0 - actual_state[k-1]) + w[k]
    else:
        # Standard tracking feedback update equation
        actual_state[k] = actual_state[k-1] + alpha * (x_target - phi_k) + w[k]
        
    # 5. Calculate Model Observer Tracking Residual
    residual[k] = abs(nominal_state[k] - actual_state[k])

# =====================================================================
# DIAGNOSTIC ANALYTICAL METRIC PROCESSING
# =====================================================================
alarm_triggered_step = -1
for idx in range(attack_step, steps):
    if residual[idx] >= threshold:
        alarm_triggered_step = idx
        break

detection_latency = alarm_triggered_step - attack_step if alarm_triggered_step != -1 else -1
max_physical_deviation = np.max(np.abs(nominal_state[attack_step:] - actual_state[attack_step:]))

print(f"=== CYBER RESILIENCE RECONNAISSANCE REPORT: VARIANT {VARIANT:02d} ===")
print(f"Target Asset Physical Domain : {asset_name}")
print(f"Configured Alarm Threshold (tau): {threshold}")
print(f"Attack Timestamp Trigger     : Step {attack_step}")
if alarm_triggered_step != -1:
    print(f"Alarm Registration Metric    : Step {alarm_triggered_step}")
    print(f"Calculated Detection Latency : {detection_latency} time-steps")
else:
    print("Alarm Registration Metric    : UNDETECTED (Stealth Vulnerability Bypassed System Controls)")
print(f"Peak Absolute Plant Deviation: {max_physical_deviation:.4f} structural units\n")

# =====================================================================
# DATA VISUALIZATION RECONSTRUCTION ARCHITECTURE
# =====================================================================
plt.figure(figsize=(12, 8))

# Subplot 1: True Physical Asset Trajectories
plt.subplot(2, 1, 1)
plt.plot(time, nominal_state, 'g--', label='Internal Reference Model (Nominal Target Path)', linewidth=2)
plt.plot(time, actual_state, 'r-', label='Compromised Plant Output (Actual State Profile)', linewidth=2)
plt.axvline(x=attack_step, color='b', linestyle=':', label=f'Attack Executed (k={attack_step})', linewidth=2)
if alarm_triggered_step != -1:
    plt.axvline(x=alarm_triggered_step, color='darkorange', linestyle='-.', label=f'Alarm Raised (k={alarm_triggered_step})', linewidth=2)
plt.title(f"MSc Lab Simulation Analytics - Variant {VARIANT:02d}: {asset_name}")
plt.ylabel(ylabel_str)
plt.legend(loc='best')
plt.grid(True, linestyle=':', alpha=0.6)

# Subplot 2: Analytical Control Residual Monitoring Plot
plt.subplot(2, 1, 2)
plt.plot(time, residual, 'm-', label='Calculated Tracking Residual ($r_k$)', linewidth=2)
plt.axhline(y=threshold, color='red', linestyle='--', label=f'Model Protection Threshold ($\\tau$={threshold})', linewidth=1.5)
plt.axvline(x=attack_step, color='b', linestyle=':', linewidth=2)
if alarm_triggered_step != -1:
    plt.axvline(x=alarm_triggered_step, color='darkorange', linestyle='-.', linewidth=2)
plt.xlabel('Discrete Simulation Time Intervals ($k$)')
plt.ylabel('Residual Magnitude')
plt.legend(loc='best')
plt.grid(True, linestyle=':', alpha=0.6)

plt.tight_layout()
plt.show()