import sys
import os
import torch
import torch.nn as nn
import warnings
from pymatgen.core import Structure
from chgnet.model import StructOptimizer, CHGNet
from chgnet.graph import CrystalGraphConverter

warnings.filterwarnings("ignore")

# Re-define our wrapper so it can load the weights
class ESWPredictor(nn.Module):
    def __init__(self, base_model):
        super().__init__()
        self.base_model = base_model
        self.esw_head = nn.Sequential(
            nn.Linear(64, 32),
            nn.SiLU(),
            nn.Linear(32, 2)
        )
        
    def forward(self, graphs):
        outputs = self.base_model(graphs, task='e', return_crystal_feas=True)
        return self.esw_head(outputs['crystal_fea'])

def main():
    if len(sys.argv) < 2:
        print("Usage: python predict_pipeline.py <path_to_cif>")
        return
        
    cif_path = sys.argv[1]
    
    if not os.path.exists(cif_path):
        print(f"Error: File {cif_path} not found.")
        return
    
    print(f"\n=========================================")
    print(f"  GNN PIPELINE: END-TO-END PREDICTION")
    print(f"=========================================")
    
    # ---------------------------------------------------------
    # STAGE 1: STABILITY & RELAXATION
    # ---------------------------------------------------------
    print(f"\n[STAGE 1] Loading and relaxing {cif_path}...")
    try:
        struct = Structure.from_file(cif_path)
    except Exception as e:
        print(f"Error loading CIF: {e}")
        return
        
    print(f"   Original Formula: {struct.composition.reduced_formula}")
    
    # Load default CHGNet for relaxation
    relaxer = StructOptimizer()
    result = relaxer.relax(struct, fmax=0.05)
    relaxed_struct = result["final_structure"]
    total_energy_ev = result["trajectory"].energies[-1]
    
    print(f"   Relaxation complete! Energy: {total_energy_ev:.4f} eV")
    
    # ---------------------------------------------------------
    # STAGE 2: ESW PREDICTION
    # ---------------------------------------------------------
    print("\n[STAGE 2] Predicting Electrochemical Stability Window...")
    
    # Load the base model
    base_chgnet = CHGNet.load()
    
    # Initialize wrapper
    model = ESWPredictor(base_chgnet)
    
    # Load fine-tuned weights
    weights_path = "model2_esw_finetuned.pt"
    if not os.path.exists(weights_path):
        print(f"Error: {weights_path} not found. Train the model first.")
        return
        
    model.load_state_dict(torch.load(weights_path, map_location=torch.device('cpu')))
    model.eval()
    
    # Convert relaxed structure to graph
    converter = CrystalGraphConverter()
    graph = converter(relaxed_struct)
    
    # Predict
    with torch.no_grad():
        preds = model([graph])
        v_ox = preds[0][0].item()
        v_red = preds[0][1].item()
        
    print(f"\n   RESULTS FOR {struct.composition.reduced_formula}:")
    print(f"   Oxidation Potential (V_ox):  {v_ox:.2f} V vs Li/Li+")
    print(f"   Reduction Potential (V_red): {v_red:.2f} V vs Li/Li+")
    print(f"   Stability Window (ESW):      {v_ox - v_red:.2f} V")
    print(f"=========================================\n")

if __name__ == "__main__":
    main()
