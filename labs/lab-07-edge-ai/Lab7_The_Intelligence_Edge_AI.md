# Topic 7 Lab Assignment: The Intelligence (Edge AI)
**Course:** Internet of Things (IoT)
**Instructor:** Dr. Akram Fatayer, Al-Zaytoonah University of Jordan
**Project Block:** Block 6 — The Intelligence

---

## 🎯 Lab Objectives
In this lab, you will transition from hardware engineering to data science. You will act as the AI Engineer for the Smart Campus project, analyzing historical sensor data to build an anomaly detection system. 

By the end of this 90-minute session, you will be able to:
1. Perform Exploratory Data Analysis (EDA) on IoT time-series data.
2. Train an unsupervised **Isolation Forest** model to detect anomalies without labels.
3. Train a supervised **MLP Neural Network** and handle class imbalance.
4. Evaluate models using Precision, Recall, and F1 Score.

---

## 🛠️ Required Tools
- **Platform:** Google Colab (No ESP32 hardware required today)
- **Language:** Python 3
- **Libraries:** `pandas`, `numpy`, `matplotlib`, `seaborn`, `scikit-learn`
- **Dataset:** `smart_campus_dataset.csv` (Provided by the instructor)

---

## 📝 Activity 1: Exploratory Data Analysis (20 Points)

Before applying AI, you must understand the data. The dataset contains 1,440 readings (24 hours of data at 1 reading/minute) from a Smart Campus node.

### Step 1.1: Load the Data
Open a new Google Colab notebook and upload the `smart_campus_dataset.csv` file.

```python
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load the dataset
df = pd.read_csv('smart_campus_dataset.csv')

# [STUDENT TASK: Print the first 5 rows of the dataframe to verify it loaded correctly]
# Your code here:

```

### Step 1.2: Visualize the Time Series
Plot the temperature and humidity over time to visually identify the injected anomalies (FIRE, LEAK, SENSOR_FAIL, HVAC_FAIL).

```python
plt.figure(figsize=(15, 6))

# Plot Temperature
plt.plot(df['minute'], df['temperature'], label='Temperature (°C)', color='#E8871E')

# Plot Humidity
plt.plot(df['minute'], df['humidity'], label='Humidity (%)', color='#2EC4B6')

# [STUDENT TASK: Add a title, x-label, y-label, and legend to the plot]
# Your code here:


plt.show()
```

---

## 🌲 Activity 2: Unsupervised Learning with Isolation Forest (40 Points)

In the real world, IoT data is rarely labeled. We will use an **Isolation Forest** to find anomalies based purely on how "different" they are from the rest of the data.

### Step 2.1: Prepare the Features
```python
from sklearn.ensemble import IsolationForest
from sklearn.metrics import classification_report, confusion_matrix

# We only use Temperature and Humidity for training
X = df[['temperature', 'humidity']]

# The true labels are only used for EVALUATION, not training!
y_true = df['is_anomaly']
```

### Step 2.2: Train the Model
```python
# Initialize the Isolation Forest
# contamination=0.11 tells the model we expect ~11% of the data to be anomalous
iso_forest = IsolationForest(contamination=0.11, random_state=42)

# [STUDENT TASK: Fit the model to the feature data (X) and predict the anomalies]
# Hint: Use the fit_predict() method
# Your code here:
# predictions = ...

# Isolation Forest outputs -1 for anomaly and 1 for normal. 
# We need to convert this to 1 for anomaly and 0 for normal to match our true labels.
y_pred_iso = [1 if x == -1 else 0 for x in predictions]
```

### Step 2.3: Evaluate Performance
```python
print("Isolation Forest Performance:")
# [STUDENT TASK: Print the classification_report comparing y_true and y_pred_iso]
# Your code here:

```

---

## 🧠 Activity 3: Supervised Learning with MLP Neural Network (40 Points)

Now we will train a Multi-Layer Perceptron (MLP). Because neural networks are sensitive to data scale and class imbalance, we must preprocess the data carefully.

### Step 3.1: Preprocessing (Scaling & Splitting)
```python
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier

# 1. Split the data (80% training, 20% testing)
# We use stratify=y_true to ensure anomalies are split evenly
X_train, X_test, y_train, y_test = train_test_split(X, y_true, test_size=0.2, random_state=42, stratify=y_true)

# 2. Scale the features
scaler = StandardScaler()

# [STUDENT TASK: Fit the scaler on X_train, then transform both X_train and X_test]
# Your code here:
# X_train_scaled = ...
# X_test_scaled = ...
```

### Step 3.2: Train the Neural Network
```python
# Initialize the MLP Classifier
# Architecture: 2 hidden layers (32 neurons, then 16 neurons)
mlp = MLPClassifier(hidden_layer_sizes=(32, 16), max_iter=1000, random_state=42)

# [STUDENT TASK: Train the MLP model using the scaled training data and training labels]
# Your code here:


# [STUDENT TASK: Generate predictions using the scaled test data]
# Your code here:
# y_pred_mlp = ...
```

### Step 3.3: Evaluate and Compare
```python
print("MLP Neural Network Performance:")
print(classification_report(y_test, y_pred_mlp))

# Generate a Confusion Matrix
cm = confusion_matrix(y_test, y_pred_mlp)
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
plt.title('MLP Confusion Matrix')
plt.xlabel('Predicted Label')
plt.ylabel('True Label')
plt.show()
```

---

## 📦 Deliverables

Submit the following to the Moodle portal before the end of the lab session:

1. **Colab Notebook (`.ipynb`):** Download your completed notebook (`File > Download > Download .ipynb`). Ensure all code cells have been executed and the outputs (charts, classification reports) are visible.
2. **Engineering Decision (Text Submission):** In the Moodle text box, write a short paragraph answering this question:
   > *"Compare the F1 Score of your Isolation Forest and your MLP Neural Network. If you had to deploy one of these models to the physical ESP32 node next week, which one would you choose and why?"*

---
*End of Lab Assignment*
