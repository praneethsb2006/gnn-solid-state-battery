# GNN Solid-State Battery Discovery Pipeline

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18.2-blue.svg)](https://reactjs.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-red.svg)](https://pytorch.org)

An end-to-end Machine Learning platform for the high-throughput discovery of stable Lithium solid electrolytes. This project utilizes a Two-Stage Graph Neural Network (GNN) architecture to evaluate 3D crystallographic structures, automatically filtering unstable materials and predicting their Electrochemical Stability Windows (ESW).

## 🔋 Overview

The transition to solid-state batteries (SSBs) is bottlenecked by the difficulty of finding solid electrolytes that exhibit wide electrochemical stability windows without degrading against highly reactive lithium metal anodes or high-voltage cathodes.

This pipeline replaces computationally expensive Density Functional Theory (DFT) calculations with a lightning-fast Deep Learning approach. 

### Key Features
- **Stage 1 (Gatekeeper):** Utilizes the pre-trained CHGNet foundational model to perform crystal structural relaxation. Crystals with an Energy Above Hull ($E_{hull} > 0$) are rejected as thermodynamically unstable.
- **Stage 2 (Transfer Learning Predictor):** A custom Multi-Layer Perceptron (MLP) head with SiLU activations, fine-tuned on 648 pristine lithium compounds, extracts 64-dimensional features to predict Reduction ($V_{red}$) and Oxidation ($V_{ox}$) potentials.
- **Interactive UI:** A React/Vite dashboard allowing users to upload CIF files, view interactive 3D crystal structures, and receive instant feasibility classifications.
- **Error-Margin Adjustments:** Implements an industry-grade classification system that evaluates battery candidate feasibility while dynamically accounting for the AI's known Mean Absolute Error (MAE of 0.12V).

## 🏗️ Architecture

1. **Frontend:** React + Vite, customized CSS styling, dynamic 3D nearest-neighbor rendering.
2. **Backend:** FastAPI, Uvicorn, PyTorch, PyMatGen, CHGNet.
3. **Data Source:** Mined via the Materials Project API from curated solid electrolyte databases.

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js & npm

### 1. Run the Backend (FastAPI)
```bash
cd "GNN 2.0"
# Activate your virtual environment
.\venv\Scripts\activate
# Start the API server
uvicorn api:app --reload
```
*The API will be available at `http://localhost:8000`*

### 2. Run the Frontend (React)
```bash
cd "frontend"
npm install
npm run dev
```
*The Dashboard will be available at `http://localhost:5173`*

## 📊 Results
The custom transfer-learning MLP head achieved a Mean Absolute Error (MAE) of **0.12 V** on the unseen validation dataset (utilizing Early Stopping at Epoch 13). It successfully generalizes across chemical families, correctly identifying the inherent narrow stability windows of sulfide-based materials (e.g., $Li_2S$) while validating fluoride-based compounds (e.g., $LiF$) as ultra-stable candidates.

## 📄 License
This project was built for academic research and portfolio demonstration. Feel free to fork and experiment!
