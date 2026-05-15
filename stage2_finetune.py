import os
import csv
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from pymatgen.core import Structure
from chgnet.model.model import CHGNet
from chgnet.graph import CrystalGraphConverter
import warnings

warnings.filterwarnings("ignore")

# 1. Custom Model Wrapper for Transfer Learning
class ESWPredictor(nn.Module):
    def __init__(self, base_model):
        super().__init__()
        self.base_model = base_model
        
        # FREEZE the core layers (Transfer Learning magic)
        for param in self.base_model.parameters():
            param.requires_grad = False
            
        # Add a custom prediction head for V_ox and V_red
        # CHGNet crystal features are 64-dimensional
        self.esw_head = nn.Sequential(
            nn.Linear(64, 32),
            nn.SiLU(),
            nn.Linear(32, 2) # Outputs: [V_ox, V_red]
        )
        
    def forward(self, graphs):
        # Extract the crystal features without doing the energy calculations
        outputs = self.base_model(graphs, task='e', return_crystal_feas=True)
        crystal_feas = outputs['crystal_fea']
        
        # Pass features through our new head
        return self.esw_head(crystal_feas)

# 2. Define our Custom Dataset
class ESWDataset(Dataset):
    def __init__(self, csv_file, cif_dir):
        self.cif_dir = cif_dir
        self.data = []
        self.converter = CrystalGraphConverter()
        
        print(f"Loading data from {csv_file}...")
        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if 'material_id' in row and 'v_ox' in row and 'v_red' in row:
                    cif_path = os.path.join(self.cif_dir, f"{row['material_id']}.cif")
                    if os.path.exists(cif_path):
                        self.data.append({
                            'material_id': row['material_id'],
                            'v_ox': float(row['v_ox']),
                            'v_red': float(row['v_red'])
                        })
                    else:
                        print(f"Skipping {row['material_id']} - CIF file not found.")

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        item = self.data[idx]
        cif_path = os.path.join(self.cif_dir, f"{item['material_id']}.cif")
        
        # Parse CIF
        struct = Structure.from_file(cif_path)
        
        # Convert to CHGNet Graph
        graph = self.converter(struct)
        
        # Targets: [V_ox, V_red]
        targets = torch.tensor([item['v_ox'], item['v_red']], dtype=torch.float32)
        return graph, targets

# 2. Custom Fine-tuning Collate Function
def collate_graphs(batch):
    # Extracts the graphs and targets from the batch
    graphs = [item[0] for item in batch]
    targets = torch.stack([item[1] for item in batch])
    return graphs, targets

def main():
    print("--- Stage 2: Transfer Learning (Fine-Tuning CHGNet) ---")
    
    # Paths
    csv_file = "esw_labels.csv"
    cif_dir = "dataset/cifs"
    
    if not os.path.exists(csv_file) or not os.path.exists(cif_dir):
        print(f"Error: Dataset not found. Please run 'build_esw_dataset.py' first.")
        return

    # Load Dataset
    dataset = ESWDataset(csv_file, cif_dir)
    
    # Train / Validation Split (80% Train, 20% Validation)
    train_size = int(0.8 * len(dataset))
    val_size = len(dataset) - train_size
    
    # Safety check for tiny datasets (like our current mock data)
    if val_size == 0 and len(dataset) > 1:
        val_size = 1
        train_size = len(dataset) - 1
        
    train_dataset, val_dataset = torch.utils.data.random_split(dataset, [train_size, val_size])
    
    train_loader = DataLoader(train_dataset, batch_size=2, shuffle=True, collate_fn=collate_graphs)
    val_loader = DataLoader(val_dataset, batch_size=2, shuffle=False, collate_fn=collate_graphs)
    
    print(f"   Split Dataset: {train_size} Training | {val_size} Validation")
    
    print("\n1. Loading pre-trained CHGNet Foundation Model...")
    base_chgnet = CHGNet.load()
    
    print("2. Wrapping model for ESW Transfer Learning...")
    model = ESWPredictor(base_chgnet)

    # Setup Training
    criterion = nn.MSELoss()
    # Only train our new custom head
    optimizer = torch.optim.Adam(model.esw_head.parameters(), lr=0.01)
    epochs = 50
    patience = 5  # Number of epochs to wait before early stopping
    best_val_loss = float('inf')
    epochs_no_improve = 0

    print("\n3. Starting Fine-Tuning Process with Early Stopping...")
    
    for epoch in range(epochs):
        # --- TRAINING PHASE ---
        model.train()
        train_loss = 0.0
        for graphs, targets in train_loader:
            optimizer.zero_grad()
            predictions = model(graphs)
            loss = criterion(predictions, targets)
            loss.backward()
            optimizer.step()
            train_loss += loss.item()
            
        avg_train_loss = train_loss / len(train_loader) if len(train_loader) > 0 else 0
        
        # --- VALIDATION PHASE ---
        model.eval()
        val_loss = 0.0
        with torch.no_grad():
            for graphs, targets in val_loader:
                predictions = model(graphs)
                loss = criterion(predictions, targets)
                val_loss += loss.item()
                
        avg_val_loss = val_loss / len(val_loader) if len(val_loader) > 0 else 0
            
        print(f"   Epoch {epoch+1:02d}/{epochs} | Train Loss: {avg_train_loss:.4f} | Val Loss: {avg_val_loss:.4f}")
        
        # --- EARLY STOPPING LOGIC ---
        if avg_val_loss < best_val_loss:
            best_val_loss = avg_val_loss
            epochs_no_improve = 0
            # Save the best model
            torch.save(model.state_dict(), "model2_esw_finetuned.pt")
        else:
            epochs_no_improve += 1
            if epochs_no_improve >= patience:
                print(f"\n   [EARLY STOPPING] Validation loss stopped improving. The model is starting to overfit (memorize)!")
                print(f"   Stopped at Epoch {epoch+1} to preserve accuracy on new, unseen data.")
                break

    print("\n4. Fine-Tuning Complete!")
    print("   The best version was automatically saved as 'model2_esw_finetuned.pt'.")
    print("\n=========================================")
    print("PIPELINE COMPLETE! You now have a custom ESW predictor.")
    print("=========================================")

if __name__ == "__main__":
    main()
