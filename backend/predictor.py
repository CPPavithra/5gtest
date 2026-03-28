# predictor.py
import numpy as np

# Simple buffer to store recent throughputs
throughput_history = []

def predict_next_throughput(current_val):
    global throughput_history
    throughput_history.append(current_val)
    
    # Keep only the last 20 readings
    if len(throughput_history) > 20:
        throughput_history.pop(0)
    
    if len(throughput_history) < 5:
        return current_val # Not enough data to predict
    
    # Simple Linear Regression trend
    y = np.array(throughput_history)
    x = np.arange(len(y))
    slope, intercept = np.polyfit(x, y, 1)
    
    # Predict the next point (index len(y))
    prediction = slope * len(y) + intercept
    return max(0, round(prediction, 2))
