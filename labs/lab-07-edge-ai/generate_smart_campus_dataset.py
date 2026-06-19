"""
=============================================================================
Smart Campus Dataset Generator — Block 6: The Intelligence
=============================================================================
Course:     Internet of Things (IoT)
Instructor: Dr. Akram Fatayer, Al-Zaytoonah University of Jordan

PURPOSE:
    This script generates a realistic synthetic dataset that mimics the
    sensor readings from the Smart Campus Node built in Labs 3–6.
    
    The dataset is designed for Block 6 (The Intelligence), where students
    will train anomaly detection and classification models.

DESIGN PHILOSOPHY:
    - Realistic noise: Gaussian noise is added to all readings to mimic
      real DHT11/DHT22 sensor behavior (±0.5°C, ±1% RH).
    - Temporal patterns: Temperature follows a daily cycle (cooler at night,
      warmer during the day), matching real-world classroom behavior.
    - Injected anomalies: Four distinct anomaly types are injected at
      specific time windows to simulate real Smart Campus events.
    - Labels: Each row is labeled as 'normal' or one of four anomaly types,
      enabling both supervised and unsupervised learning experiments.

OUTPUT:
    - smart_campus_data.csv  (full labeled dataset, 1440 rows = 24 hours)
    - smart_campus_train.csv (80% for training)
    - smart_campus_test.csv  (20% for testing)
    
=============================================================================
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import os

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────────────────────────────────────
RANDOM_SEED = 42          # For reproducibility
N_SAMPLES = 1440          # 1 reading per minute for 24 hours
SAMPLE_INTERVAL_SEC = 60  # 60 seconds between readings
START_TIME = datetime(2025, 9, 15, 0, 0, 0)  # Semester start date

# Normal operating ranges for a university classroom/server room
TEMP_BASE_DAY = 24.0      # °C — typical daytime temperature
TEMP_BASE_NIGHT = 20.0    # °C — cooler at night (AC off)
TEMP_NOISE_STD = 0.5      # °C — DHT11 sensor noise (±0.5°C)

HUMIDITY_BASE = 55.0      # % — typical indoor humidity
HUMIDITY_NOISE_STD = 1.0  # % — DHT11 humidity noise (±1%)

# ─────────────────────────────────────────────────────────────────────────────
# ANOMALY DEFINITIONS
# Each anomaly has a time window, type label, and injection parameters.
# ─────────────────────────────────────────────────────────────────────────────
ANOMALIES = [
    {
        "name": "fire_event",
        "label": "FIRE",
        "start_minute": 480,    # 08:00 — morning, when server room heats up
        "duration_minutes": 30,
        "temp_spike": 20.0,     # +20°C above baseline (simulates fire/overheating)
        "humidity_change": -10.0, # Humidity drops as air heats up
        "description": "Server room overheating event"
    },
    {
        "name": "humidity_spike",
        "label": "LEAK",
        "start_minute": 720,    # 12:00 — midday
        "duration_minutes": 45,
        "temp_spike": 1.5,      # Slight temp increase from moisture
        "humidity_change": 30.0, # +30% RH (simulates water leak / flooding)
        "description": "Water leak detected — humidity spike"
    },
    {
        "name": "sensor_failure",
        "label": "SENSOR_FAIL",
        "start_minute": 1020,   # 17:00 — late afternoon
        "duration_minutes": 20,
        "temp_spike": 0.0,
        "humidity_change": 0.0,
        "description": "Sensor disconnection — NaN-like flat readings"
    },
    {
        "name": "hvac_failure",
        "label": "HVAC_FAIL",
        "start_minute": 1200,   # 20:00 — evening
        "duration_minutes": 60,
        "temp_spike": 8.0,      # Gradual temperature rise (AC failure)
        "humidity_change": 5.0,
        "description": "HVAC system failure — gradual overheating"
    }
]

# ─────────────────────────────────────────────────────────────────────────────
# STEP 1: Generate Timestamps
# ─────────────────────────────────────────────────────────────────────────────
np.random.seed(RANDOM_SEED)

timestamps = [START_TIME + timedelta(seconds=i * SAMPLE_INTERVAL_SEC)
              for i in range(N_SAMPLES)]

# ─────────────────────────────────────────────────────────────────────────────
# STEP 2: Generate Normal Baseline with Daily Cycle
#
# Temperature follows a sinusoidal daily pattern:
# - Coolest at 04:00 (minute 240)
# - Warmest at 14:00 (minute 840)
# This mimics real classroom/building thermal behavior.
# ─────────────────────────────────────────────────────────────────────────────
minutes = np.arange(N_SAMPLES)

# Sinusoidal daily temperature cycle
# Amplitude = (day_temp - night_temp) / 2
temp_amplitude = (TEMP_BASE_DAY - TEMP_BASE_NIGHT) / 2
temp_midpoint = (TEMP_BASE_DAY + TEMP_BASE_NIGHT) / 2

# Phase shift: minimum at minute 240 (04:00), maximum at minute 840 (14:00)
# Using cosine: cos(0) = max, so we shift by 840 minutes
phase_shift = 840 * (2 * np.pi / N_SAMPLES)
temp_baseline = temp_midpoint + temp_amplitude * np.cos(
    (2 * np.pi * minutes / N_SAMPLES) - phase_shift
)

# Add Gaussian sensor noise
temperature = temp_baseline + np.random.normal(0, TEMP_NOISE_STD, N_SAMPLES)

# Humidity: slight inverse correlation with temperature (warmer = drier)
humidity_baseline = HUMIDITY_BASE - 0.3 * (temp_baseline - temp_midpoint)
humidity = humidity_baseline + np.random.normal(0, HUMIDITY_NOISE_STD, N_SAMPLES)
humidity = np.clip(humidity, 10, 95)  # Physical limits

# LED status: ON during business hours (08:00–18:00), OFF otherwise
led_status = np.where((minutes >= 480) & (minutes < 1080), 1, 0)

# Initialize labels as 'NORMAL'
labels = np.array(['NORMAL'] * N_SAMPLES)

# ─────────────────────────────────────────────────────────────────────────────
# STEP 3: Inject Anomalies
# ─────────────────────────────────────────────────────────────────────────────
for anomaly in ANOMALIES:
    start = anomaly["start_minute"]
    end = start + anomaly["duration_minutes"]
    window = slice(start, end)
    duration = anomaly["duration_minutes"]
    
    if anomaly["label"] == "SENSOR_FAIL":
        # Sensor failure: readings become stuck at a constant value
        # This mimics a disconnected DHT11 returning the last cached value
        stuck_temp = temperature[start]
        stuck_hum = humidity[start]
        temperature[window] = stuck_temp + np.random.normal(0, 0.01, duration)
        humidity[window] = stuck_hum + np.random.normal(0, 0.01, duration)
        
    elif anomaly["label"] == "HVAC_FAIL":
        # HVAC failure: gradual linear temperature rise (not sudden)
        # This is more realistic than an instant spike
        ramp = np.linspace(0, anomaly["temp_spike"], duration)
        temperature[window] += ramp + np.random.normal(0, TEMP_NOISE_STD, duration)
        humidity[window] += anomaly["humidity_change"] + np.random.normal(0, HUMIDITY_NOISE_STD, duration)
        
    else:
        # Fire and Leak: sudden spike with noise
        temperature[window] += anomaly["temp_spike"] + np.random.normal(0, TEMP_NOISE_STD * 2, duration)
        humidity[window] += anomaly["humidity_change"] + np.random.normal(0, HUMIDITY_NOISE_STD * 2, duration)
    
    # Label the anomaly window
    labels[window] = anomaly["label"]
    
    print(f"  ✓ Injected anomaly: {anomaly['label']} "
          f"(minutes {start}–{end}, {duration} samples) — {anomaly['description']}")

# Final physical clipping
temperature = np.clip(temperature, -10, 80)
humidity = np.clip(humidity, 5, 99)

# ─────────────────────────────────────────────────────────────────────────────
# STEP 4: Assemble DataFrame
# ─────────────────────────────────────────────────────────────────────────────
df = pd.DataFrame({
    'timestamp': timestamps,
    'temperature_c': np.round(temperature, 2),
    'humidity_pct': np.round(humidity, 2),
    'led_status': led_status,
    'label': labels,
    # Binary anomaly column for supervised learning (0 = normal, 1 = anomaly)
    'is_anomaly': (labels != 'NORMAL').astype(int)
})

# ─────────────────────────────────────────────────────────────────────────────
# STEP 5: Save Datasets
# ─────────────────────────────────────────────────────────────────────────────
os.makedirs('/home/ubuntu/block6_intelligence/data', exist_ok=True)

# Full dataset
df.to_csv('/home/ubuntu/block6_intelligence/data/smart_campus_data.csv', index=False)

# Train/Test split (80/20, chronological — no shuffling for time-series)
split_idx = int(len(df) * 0.8)
df_train = df.iloc[:split_idx]
df_test = df.iloc[split_idx:]
df_train.to_csv('/home/ubuntu/block6_intelligence/data/smart_campus_train.csv', index=False)
df_test.to_csv('/home/ubuntu/block6_intelligence/data/smart_campus_test.csv', index=False)

# ─────────────────────────────────────────────────────────────────────────────
# STEP 6: Print Summary Statistics
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "="*60)
print("DATASET GENERATION COMPLETE")
print("="*60)
print(f"Total samples:     {len(df)}")
print(f"Normal samples:    {(df['label'] == 'NORMAL').sum()} ({(df['label'] == 'NORMAL').mean()*100:.1f}%)")
print(f"Anomaly samples:   {df['is_anomaly'].sum()} ({df['is_anomaly'].mean()*100:.1f}%)")
print(f"\nAnomaly breakdown:")
for label in df['label'].unique():
    if label != 'NORMAL':
        count = (df['label'] == label).sum()
        print(f"  {label:15s}: {count} samples")
print(f"\nTemperature range: {df['temperature_c'].min():.1f}°C — {df['temperature_c'].max():.1f}°C")
print(f"Humidity range:    {df['humidity_pct'].min():.1f}% — {df['humidity_pct'].max():.1f}%")
print(f"\nTrain set: {len(df_train)} rows | Test set: {len(df_test)} rows")
print(f"\nFiles saved to: /home/ubuntu/block6_intelligence/data/")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 7: Visualize the Dataset
# ─────────────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(3, 1, figsize=(16, 10), facecolor='#0B1120')
fig.suptitle('Smart Campus Node — Synthetic Dataset Overview\nBlock 6: The Intelligence',
             fontsize=16, fontweight='bold', color='white', y=0.98)

colors = {'NORMAL': '#2EC4B6', 'FIRE': '#D90429', 'LEAK': '#3A86FF',
          'SENSOR_FAIL': '#FFD166', 'HVAC_FAIL': '#E8871E'}

for ax in axes:
    ax.set_facecolor('#0F1E30')
    ax.tick_params(colors='#A0B4C8')
    ax.spines['bottom'].set_color('#1A2A3A')
    ax.spines['top'].set_color('#1A2A3A')
    ax.spines['left'].set_color('#1A2A3A')
    ax.spines['right'].set_color('#1A2A3A')

# Plot 1: Temperature
ax1 = axes[0]
for label, color in colors.items():
    mask = df['label'] == label
    ax1.scatter(df.loc[mask, 'timestamp'], df.loc[mask, 'temperature_c'],
                c=color, s=2, alpha=0.8, label=label)
ax1.set_ylabel('Temperature (°C)', color='#A0B4C8', fontsize=11)
ax1.set_title('Temperature Readings with Anomaly Labels', color='white', fontsize=12)
ax1.legend(loc='upper right', fontsize=9, framealpha=0.3,
           labelcolor='white', facecolor='#0B1120')
ax1.axhline(y=35, color='#D90429', linestyle='--', alpha=0.4, linewidth=1, label='Fire Threshold')

# Plot 2: Humidity
ax2 = axes[1]
for label, color in colors.items():
    mask = df['label'] == label
    ax2.scatter(df.loc[mask, 'timestamp'], df.loc[mask, 'humidity_pct'],
                c=color, s=2, alpha=0.8)
ax2.set_ylabel('Humidity (%)', color='#A0B4C8', fontsize=11)
ax2.set_title('Humidity Readings with Anomaly Labels', color='white', fontsize=12)
ax2.axhline(y=80, color='#3A86FF', linestyle='--', alpha=0.4, linewidth=1)

# Plot 3: Anomaly Timeline
ax3 = axes[2]
anomaly_colors = [colors.get(l, '#2EC4B6') for l in df['label']]
ax3.bar(df['timestamp'], df['is_anomaly'], color=anomaly_colors, width=timedelta(minutes=1))
ax3.set_ylabel('Anomaly (0/1)', color='#A0B4C8', fontsize=11)
ax3.set_title('Anomaly Timeline', color='white', fontsize=12)
ax3.set_yticks([0, 1])
ax3.set_yticklabels(['Normal', 'Anomaly'], color='#A0B4C8')

# Format x-axis for all plots
for ax in axes:
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
    ax.xaxis.set_major_locator(mdates.HourLocator(interval=2))
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, color='#A0B4C8')

plt.tight_layout()
plt.savefig('/home/ubuntu/block6_intelligence/data/dataset_overview.png',
            dpi=150, bbox_inches='tight', facecolor='#0B1120')
plt.close()
print("\n  ✓ Visualization saved: dataset_overview.png")
