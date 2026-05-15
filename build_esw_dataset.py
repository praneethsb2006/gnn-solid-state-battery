import os
import csv
import argparse
from pymatgen.ext.matproj import MPRester

def create_mock_csv(filepath):
    # This creates a small mock dataset CSV if the user doesn't have one yet.
    # It contains famous solid-state electrolytes and their approximate ESW values.
    print(f"Creating Lithium Solid Electrolyte dataset CSV at {filepath}...")
    # These are actual Materials Project IDs for famous Lithium solid electrolytes
    # with approximate literature values for V_red and V_ox (vs Li/Li+)
    mock_data = [
        {"material_id": "mp-13725", "formula": "Li3PO4", "v_red": 0.5, "v_ox": 4.2},
        {"material_id": "mp-696128", "formula": "Li10GeP2S12", "v_red": 1.7, "v_ox": 2.1}, # LGPS
        {"material_id": "mp-942733", "formula": "Li7La3Zr2O12", "v_red": 0.05, "v_ox": 2.91}, # LLZO
        {"material_id": "mp-1153", "formula": "Li2S", "v_red": 1.8, "v_ox": 2.3},
        {"material_id": "mp-1138", "formula": "LiF", "v_red": 0.0, "v_ox": 6.0}, # Highly stable
        {"material_id": "mp-2251", "formula": "Li3N", "v_red": 0.0, "v_ox": 0.44} # Narrow ESW
    ]
    with open(filepath, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=["material_id", "formula", "v_red", "v_ox"])
        writer.writeheader()
        for row in mock_data:
            writer.writerow(row)

def main():
    parser = argparse.ArgumentParser(description="Stage 2: Build ESW CIF Dataset from CSV")
    parser.add_argument("--api_key", type=str, required=True, help="Your Materials Project API Key")
    parser.add_argument("--csv_file", type=str, default="esw_labels.csv", help="Path to your CSV file containing material_ids and labels")
    parser.add_argument("--output_dir", type=str, default="dataset/cifs", help="Directory to save the downloaded CIF files")
    args = parser.parse_args()

    # Create the output directory
    os.makedirs(args.output_dir, exist_ok=True)

    # Create a mock CSV if the user hasn't provided one
    if not os.path.exists(args.csv_file):
        create_mock_csv(args.csv_file)

    print(f"--- Stage 2: Data Engineering Pipeline ---")
    print(f"1. Reading labels from {args.csv_file}...")
    
    material_ids = []
    with open(args.csv_file, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if "material_id" in row:
                material_ids.append(row["material_id"])

    print(f"   Found {len(material_ids)} materials to process.")

    print("\n2. Querying Materials Project API for 3D Crystal Structures (CIFs)...")
    try:
        with MPRester(args.api_key) as mpr:
            print("\n3. Downloading and saving CIF files to the dataset folder...")
            for m_id in material_ids:
                try:
                    # Fetch the 3D structure directly
                    struct = mpr.get_structure_by_material_id(m_id)
                    formula = struct.composition.reduced_formula
                    
                    cif_filename = os.path.join(args.output_dir, f"{m_id}.cif")
                    struct.to(filename=cif_filename)
                    print(f"   [SAVED] {formula} ({m_id}) -> {cif_filename}")
                except Exception as ex:
                    print(f"   [WARNING] Failed to fetch {m_id}: {ex}")

    except Exception as e:
        print(f"   [ERROR] Failed to connect to MP API. Error: {e}")
        return

    print(f"\n=========================================")
    print(f"DATASET READY FOR TRANSFER LEARNING!")
    print(f"Labels CSV: {args.csv_file}")
    print(f"CIFs Folder: {args.output_dir}/")
    print(f"=========================================\n")

if __name__ == "__main__":
    main()
