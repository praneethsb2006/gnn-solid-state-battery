# A Two-Stage Graph Neural Network Architecture for the High-Throughput Discovery of Stable Lithium Solid Electrolytes

## 1. Abstract
The transition from liquid to solid-state batteries (SSBs) requires the rapid discovery of solid electrolytes that exhibit both high ionic conductivity and wide electrochemical stability windows (ESW). Traditional first-principles calculations, such as Density Functional Theory (DFT), are computationally prohibitive for large-scale material screening. This paper proposes a novel two-stage machine learning pipeline leveraging Graph Neural Networks (GNNs) for high-throughput screening of lithium-based compounds. The methodology employs a foundational Chemistry Graph Neural Network (CHGNet) as a primary stage to filter thermodynamically unstable structures via structural relaxation. Subsequently, a fine-tuned Multi-Layer Perceptron (MLP) head utilizes extracted crystal features to predict the reduction ($V_{red}$) and oxidation ($V_{ox}$) potentials. Trained on a curated dataset of 648 pristine lithium compounds, the model achieves a Mean Absolute Error (MAE) of 0.12 V. Furthermore, the inference engine is deployed alongside an error-margin adjusted classification algorithm within a React-based interactive web interface, demonstrating a scalable framework for real-time battery material feasibility analysis.

## 2. Introduction
The commercialization of solid-state batteries promises significant advancements in energy density and operational safety compared to conventional lithium-ion batteries utilizing flammable organic liquid electrolytes. However, the identification of viable solid electrolytes remains a bottleneck in materials science. A competitive solid electrolyte must not only conduct lithium ions efficiently but also remain chemically inert when interfaced with highly reducing lithium-metal anodes ($\sim 0V$) and strongly oxidizing high-voltage cathodes ($\ge 4.2V$). This range of stability is defined as the Electrochemical Stability Window (ESW).

Currently, evaluating the ESW relies heavily on experimental synthesis or computationally expensive ab-initio methods like DFT. The high computational cost restricts the ability to screen tens of thousands of theoretically predicted compounds. There is a critical gap in the literature regarding end-to-end, high-throughput computational pipelines that can instantly estimate thermodynamic stability alongside precise ESW limits. This work bridges that gap by introducing a two-stage GNN architecture that screens crystal structures for baseline thermodynamic stability before applying transfer learning to predict highly accurate electrochemical potentials.

## 3. Literature Survey
The application of machine learning in materials discovery has accelerated over the past decade. Early predictive models primarily utilized classical algorithms such as Random Forests and Support Vector Machines, relying on hand-crafted atomic descriptors (e.g., Magpie features). While fast, these models fundamentally lacked spatial awareness of the 3D crystallographic lattice.

Recent advancements introduced Graph Neural Networks (e.g., CGCNN, ALIGNN, and M3GNet) that natively encode atomic coordinates and bonding environments. While these models successfully predict formation energies and bandgaps, they are rarely explicitly fine-tuned for ESW prediction in a production-ready pipeline. Furthermore, existing models often evaluate ESW on unrelaxed, theoretically idealized crystal structures, leading to inaccurate predictions for real-world synthesis. 

This proposed work differentiates itself by incorporating a pre-trained universal neural network potential (CHGNet) to perform structural relaxation as a strict initial filter. Only geometrically stable configurations are passed to the ESW prediction phase, resulting in a physically realistic and robust predictive pipeline.

## 4. Methodology
The proposed architecture functions as an automated screening pipeline divided into two distinct processing stages, followed by a deployment module.

**Stage 1: Structural Relaxation and Thermodynamic Filtering**
Raw Crystallographic Information Files (CIFs) contain ideal atomic coordinates. The system utilizes the pre-trained CHGNet model to execute a quasi-Newton optimization algorithm, relaxing the lattice parameters and atomic positions to minimize internal forces (reaching an $f_{max} < 0.05$ eV/Å). Materials exhibiting a high energy above hull ($E_{hull} > 0$) are classified as thermodynamically unstable and rejected from the pipeline, preventing wasted computational effort on non-synthesizable materials.

**Stage 2: Transfer Learning for ESW Prediction**
The relaxed crystal graph is passed through the foundational CHGNet layers, extracting a 64-dimensional latent feature vector that encapsulates the chemical intuition of the structure. A custom MLP regression head—comprising linear layers interspersed with non-linear SiLU (Sigmoid Linear Unit) activations—is attached to the model. Utilizing a transfer-learning approach, the foundational weights are frozen, and only the MLP head is trained to output the continuous variables $V_{red}$ and $V_{ox}$.

**System Integration and Deployment**
To facilitate practical usage, the pipeline is exposed via a FastAPI backend. A React-based frontend receives the crystal data and utilizes nearest-neighbor parsing to render an interactive 3D spatial model. A custom "Error-Margin Adjusted" logic gate evaluates the predicted ESW. By accounting for the model's known MAE, the algorithm prevents rigid threshold failures, safely classifying materials into feasibility categories (e.g., "Excellent Candidate", "Possible with caution") based on established solid-state chemistry requirements.

## 5. Dataset Description
The dataset was aggregated programmatically using the Materials Project API, mapping experimentally validated ESW labels sourced from recent solid electrolyte databases.
* **Size and Composition:** The dataset comprises exactly 648 unique, pristine lithium-containing compounds.
* **Features:** Raw inputs are 3D atomic structures (CIF format). The ground-truth target labels are the absolute reduction potential ($V_{red}$) and oxidation potential ($V_{ox}$) derived from historical DFT calculations.
* **Preprocessing:** The dataset was subjected to automated filtering to remove compounds with missing crystallographic symmetries or incomplete lattice matrices. The data was strictly partitioned into an 80% training set and a 20% held-out validation set to ensure rigorous evaluation metrics.

## 6. Result Discussion
The model was trained utilizing an AdamW optimizer and a Mean Squared Error (MSE) loss function. To prevent overfitting and the memorization of high-dimensional crystal graphs, an Early Stopping callback was strictly enforced, halting training at Epoch 13 upon convergence of the validation loss.

The resulting MLP head achieved a Mean Absolute Error (MAE) of 0.12 V on the unseen validation set. This margin of error is highly competitive, especially considering the inherent computational variance in the underlying DFT ground-truth data. 

Notably, the model successfully generalized chemical families without hardcoded chemical rules. For instance, the pipeline accurately predicted that sulfide-based materials (e.g., $Li_2S$) exhibit narrow stability windows (oxidizing near $\sim 2.5V$), classifying them as requiring protective buffer coatings. Conversely, fluoride-based compounds (e.g., $LiF$) were correctly identified as highly stable "Excellent Candidates," predicting oxidation limits exceeding 4.3V. This confirms that the model avoids naive regression clustering and successfully maps atomic topology to true electrochemical behavior.

## 7. Conclusion
This project successfully designed and implemented an end-to-end machine learning architecture for the rapid discovery of solid electrolytes. By integrating CHGNet-based structural relaxation with a fine-tuned transfer-learning MLP head, the pipeline filters unstable compounds and predicts Electrochemical Stability Windows with an MAE of 0.12 V. The packaging of this model into a full-stack application featuring interactive 3D rendering and error-adjusted classification proves its viability as an industry-grade high-throughput screening tool. Future work will aim to expand the training dataset to include complex multi-anion compounds and integrate generative models to propose entirely novel lithium frameworks.

## 8. References
1. Deng, Z., et al. (2023). "CHGNet as a pretrained universal neural network potential for charge-informed atomistic modeling." *Nature Machine Intelligence*.
2. Jain, A., et al. (2013). "Commentary: The Materials Project: A materials genome approach to accelerating materials innovation." *APL Materials*.
3. Ong, S. P., et al. (2013). "Python Materials Genomics (pymatgen): A robust, open-source python library for materials analysis." *Computational Materials Science*.
4. Xiao, Y., et al. (2020). "Electrochemical Stability Window of Solid-State Electrolytes." *Advanced Energy Materials*.
