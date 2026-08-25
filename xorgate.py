import numpy as np
import os, sys, subprocess
from time import *



def sigmoid(x):
    return 1 / (1 + np.exp(-x))

def sigmoid_derivative(x):
    return x * (1 - x)

t_data = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
e_data = np.array([[0], [1], [1], [0]])

np.random.seed(int(time()))

w_tdata_h = 2 * np.random.random((2, 5)) - 1
w_hout = 2 * np.random.random((5, 1)) - 1

bias_h = 2 * np.random.random((1, 5)) - 1
bias_out = 2 * np.random.random((1, 1)) - 1

learning_rate = 0.5

for epoch in range(10000):
    
    # (Forward)
    hidden_layer_input = np.dot(t_data, w_tdata_h) + bias_h
    hidden_layer_output = sigmoid(hidden_layer_input)
    
    output_layer_input = np.dot(hidden_layer_output, w_hout) + bias_out
    pred_out = sigmoid(output_layer_input)
    
    # (Back)
    out_err = e_data - pred_out
    out_delta = out_err * sigmoid_derivative(pred_out)
    
    h_error = np.dot(out_delta, w_hout.T)         
    h_delta = h_error * sigmoid_derivative(hidden_layer_output)
    
    w_hout += np.dot(hidden_layer_output.T, out_delta) * learning_rate
    w_tdata_h += np.dot(t_data.T, h_delta) * learning_rate
    
    bias_out += np.sum(out_delta, axis=0, keepdims=True) * learning_rate
    bias_h += np.sum(h_delta, axis=0, keepdims=True) * learning_rate

print("Final XOR like.")
print(pred_out)