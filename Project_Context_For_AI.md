# GNN 2.0: Two-Stage Machine Learning Pipeline for ESW Prediction
**AI Context Document**

*Note to AI Agent: Read this document carefully to understand the exact architecture, models, datasets, and workflow of the current project before making suggestions or writing code.*

## 1. Project Objective
The goal is to build a two-stage machine learning pipeline for materials discovery, specifically targeting the prediction of the Electrochemical Stability Window (ESW) for solid-state battery materials from Crystallographic Information Files (CIFs).

---

## 2. Pipeline Architecture

### Stage 1: Stability Classification (Gatekeeper)
- **Purpose**: To filter out thermodynamically unstable materials before they reach Stage 2.
- **Input**: A raw, unrelaxed CIF file.
- **Model**: Pre-trained **M3GNet** (accessed via the `matgl` library).
- **Process**:
  1. Load the unrelaxed CIF.
  2. Relax the structure using the M3GNet ML Interatomic Potential to find the lowest energy geometry.
  3. Predict the Total Energy (eV).
  4. Use `pymatgen` and the Materials Project API (`MPRester`) to calculate the **Energy Above Hull ($E_{\text{hull}}$)**.
- **Output/Labels**: 
  - *Direct Target:* Total Energy (eV).
  - *Derived Classification:* Stable (1) if $E_{\text{hull}} \le 0.05$ eV/atom, Unstable (0) otherwise.
  - *Structure:* The **relaxed CIF** is saved and passed to Stage 2.
- **Dataset**: Model was pre-trained on the Materials Project (~140,000 relaxed structures).
- **Status**: The python script `stage1_stability.py` has been written and implemented.

### Stage 2: Electrochemical Stability Window (ESW)
- **Purpose**: Predict the ESW for materials that pass the Stage 1 stability check.
- **Input**: The **relaxed** CIF structure outputted by Stage 1.
- **Model**: A custom-trained Graph Neural Network (GNN).
- **Output/Labels**:
  - Oxidation Potential ($V_{\text{ox}}$) in Volts (V).
  - Reduction Potential ($V_{\text{red}}$) in Volts (V).
  - Derived Target: $ESW = V_{\text{ox}} - V_{\text{red}}$.
- **Dataset Strategy**: Train on a curated dataset (e.g., "A Database of Electrochemical Stability Windows containing Over 1500 Solid-State Inorganic Compounds" from Figshare) or query the Materials Project API directly.

---

## 3. Input Features (GNN)
For both Stage 1 and Stage 2, manual feature engineering (spreadsheets) is avoided. The GNN automatically extracts features from the CIF:
- **Node Features (Atoms)**: Atomic number, electronegativity, valence electrons, atomic radius.
- **Edge Features (Bonds)**: 3D spatial coordinates, interatomic distances (bond lengths).
- **Global Features**: Lattice parameters (a, b, c, $\alpha, \beta, \gamma$) and unit cell volume.

---

## 4. Critical Precautions & "Loopholes" Handled
1. **Structural Relaxation Hand-off**: Stage 2 models trained on DFT-relaxed structures will fail if given unrelaxed experimental CIFs. Stage 1 solves this by relaxing the structure with M3GNet first and passing the *relaxed* geometry to Stage 2.
2. **Domain Shift (Chemical Filtering)**: Because Stage 2 is trained on a highly specific dataset (e.g., Li/Na solid electrolytes), Stage 1 must implement a chemical filter to ensure irrelevant stable materials (like pure metallic iron) are not passed to Stage 2, preventing garbage-in-garbage-out predictions.

---

## 5. Current Workspace State
- **Directory**: `d:\GNN 2.0`
- **Environment**: Python `venv` installed with `torch`, `matgl`, and `pymatgen`.
- **Files**:
  - `stage1_stability.py`: Fully functional script for Stage 1.
  - `test.cif`: Sample NaCl CIF for testing the pipeline.
