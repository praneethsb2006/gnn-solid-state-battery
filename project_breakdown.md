# Project Breakdown: GNN Solid-State Battery Discovery

This document is a complete, scratch-to-finish explanation of the project we built. It is designed to help you confidently explain the chemistry, machine learning, and software engineering to recruiters, mentors, or professors.

---

## 1. The Core Scientific Problem
### Solid-State Batteries (SSB)
Traditional batteries use liquid electrolytes, which are flammable. The holy grail of battery research is replacing that liquid with a solid piece of ceramic or glass (a **Solid Electrolyte**). The problem? Finding a solid material that conducts lithium quickly but doesn't chemically blow up when touching a high-voltage battery.

### Electrochemical Stability Window (ESW)
The ESW is the core metric we are predicting. It is the voltage range where a material is chemically stable. 
* **Reduction Voltage ($V_{red}$):** The lowest voltage the material can handle before breaking down (touching the anode). Ideal is $\le 0V$.
* **Oxidation Voltage ($V_{ox}$):** The highest voltage the material can handle before breaking down (touching the cathode). Ideal is $\ge 4.2V$.
* **ESW Width:** $V_{ox} - V_{red}$. We want this to be as wide as possible.

### Energy Above Hull ($E_{hull}$)
A thermodynamic metric representing how stable a crystal structure is at room temperature. If $E_{hull} > 0$, the material is unstable and will eventually degrade into other chemicals. We use this as a strict filter.

### CIF File (Crystallographic Information File)
The standard 3D blueprint for a material. It contains the exact 3D coordinates (x, y, z) of every atom and the angles of the crystal lattice.

---

## 2. The Machine Learning Engine
To predict these complex quantum physics properties in milliseconds, we used a specific type of AI.

### Graph Neural Network (GNN)
Unlike normal AI that looks at flat images (CNNs) or text (LLMs), a GNN looks at **Graphs** (Nodes and Edges). In our project:
* **Nodes:** The atoms (Lithium, Oxygen, Sulfur, etc.).
* **Edges:** The chemical bonds between the atoms.
The GNN passes "messages" between atoms, allowing the AI to actually learn the quantum geometry of the crystal.

### CHGNet (Chemistry Graph Neural Network)
This is a state-of-the-art "Foundation Model" built by materials scientists. It was trained on millions of structures to understand basic chemistry (like structural relaxation and energy). Instead of building our AI from nothing, we used CHGNet as our incredibly smart baseline.

### Transfer Learning
Because CHGNet was trained to predict "Energy," it didn't know how to predict "Electrochemical Stability" (ESW). So we used Transfer Learning:
1. We passed our 648 Lithium structures through CHGNet to extract **Features** (a mathematical summary of the crystal's chemical intuition).
2. We attached a custom **MLP (Multi-Layer Perceptron) Head**—a small, fresh neural network—to the end of CHGNet.
3. We trained *only* the new head to map CHGNet's deep chemical knowledge to exact $V_{red}$ and $V_{ox}$ voltages.

### Early Stopping & Overfitting
If you train a neural network for too long, it memorizes the training data (Overfitting) and fails on real-world tests. We programmed **Early Stopping**, which constantly checked the model against a "Validation Set." The moment the model stopped learning actual physics and started memorizing data, the code instantly halted the training (which happened around Epoch 13).

### Mean Absolute Error (MAE)
Our core performance metric. An MAE of 0.12V means our AI's predictions are, on average, only 0.12 Volts away from the true supercomputer quantum calculations. 

---

## 3. The Architecture Pipeline
We built a robust, industry-grade **Two-Stage Pipeline** to process materials:

* **Stage 1: The Gatekeeper (Relaxation).** When a user drops a CIF file, the crystal might not be perfectly stable. The pipeline uses CHGNet to slightly shift the atoms until they reach their lowest energy state (Relaxation). It then checks the $E_{hull}$. If it's unstable, the pipeline throws it out.
* **Stage 2: The Predictor.** If stable, the relaxed crystal graph is passed to our Transfer-Learned AI model to instantly predict the ESW Limits.

---

## 4. The Software Infrastructure
To make this usable by humans, we built a modern web stack.

### React & Vite (Frontend)
React is the industry standard for building beautiful web interfaces. We used Vite, an ultra-fast build tool, to compile the React code. The frontend renders the dashboard and uses complex Javascript math (ported from PyMatGen) to draw the rotating 3D crystal viewer directly in the browser.

### FastAPI & Uvicorn (Backend)
FastAPI is a blazing-fast Python web framework. We wrapped our PyTorch AI models in FastAPI endpoints (URLs like `/api/predict`). Uvicorn is the high-performance server that actually runs the FastAPI code and listens for internet traffic on port 8000.

### Error-Margin Adjusted Logic
A key feature we implemented. Instead of using arbitrary rigid cutoffs for classifying a "Good Battery", we programmed the backend to account for the AI's known MAE. If a material is slightly below the 4.0V threshold but within the AI's margin of error, we intelligently label it as "Possible with Caution" rather than blindly rejecting it. This proves an understanding of real-world Uncertainty Quantification.
