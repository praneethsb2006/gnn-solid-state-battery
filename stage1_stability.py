import os
import argparse
import warnings
from pymatgen.core import Structure
from chgnet.model import StructOptimizer
from pymatgen.ext.matproj import MPRester
from pymatgen.analysis.phase_diagram import PhaseDiagram

warnings.filterwarnings("ignore")

def main():
    parser = argparse.ArgumentParser(description="Stage 1: Predict Stability (Energy Above Hull) from CIF using CHGNet.")
    parser.add_argument("cif_path", type=str, help="Path to the input CIF file")
    parser.add_argument("--output_cif", type=str, default="relaxed_output.cif", help="Path to save the relaxed CIF")
    parser.add_argument("--ehull_threshold", type=float, default=0.05, help="Threshold for stability in eV/atom")
    args = parser.parse_args()

    if not os.path.exists(args.cif_path):
        print(f"Error: CIF file {args.cif_path} not found.")
        return

    print(f"--- Stage 1: Stability Classification ---")
    print(f"1. Loading structure from {args.cif_path}...")
    struct = Structure.from_file(args.cif_path)
    print(f"   Formula: {struct.composition.reduced_formula}")
    print(f"   Number of sites: {struct.num_sites}")

    print("\n2. Loading pre-trained CHGNet model & Relaxer...")
    relaxer = StructOptimizer()

    print("\n3. Relaxing structure to find the lowest energy state...")
    result = relaxer.relax(struct, fmax=0.05)
    
    relaxed_struct = result["final_structure"]
    
    # Get energy from the final step of the relaxation trajectory
    # ASE trajectory energies are total energies in eV
    total_energy_ev = result["trajectory"].energies[-1]
    energy_per_atom = total_energy_ev / relaxed_struct.num_sites
    
    print(f"   Relaxation complete!")
    print(f"   CHGNet Total Energy: {total_energy_ev:.4f} eV")
    print(f"   CHGNet Energy/atom : {energy_per_atom:.4f} eV/atom")

    print(f"\n4. Saving relaxed structure to {args.output_cif} (This will be passed to Model 2)")
    relaxed_struct.to(filename=args.output_cif)

    print("\n5. Calculating Energy Above Hull (E_hull)...")
    
    offline_db_path = "offline_db.json"
    entries = None
    
    # 5a. Attempt to load offline database first
    if os.path.exists(offline_db_path):
        print(f"   Found local database '{offline_db_path}'. Running OFFLINE mode.")
        from monty.serialization import loadfn
        try:
            entries = loadfn(offline_db_path)
        except Exception as e:
            print(f"   [ERROR] Failed to load local database: {e}")
            return
    # 5b. Fallback to API if offline db is missing
    else:
        api_key = os.environ.get("MP_API_KEY")
        if not api_key:
            print("   [WARNING] No 'MP_API_KEY' found and no 'offline_db.json' found.")
            print("   Run 'python download_offline_db.py --api_key YOUR_KEY' first to create the offline database.")
            print("   Skipping E_hull calculation for now.")
            return
            
        print("   Running ONLINE mode via MP API...")
        try:
            with MPRester(api_key) as mpr:
                elements = [str(el) for el in relaxed_struct.composition.elements]
                entries = mpr.get_entries_in_chemsys(elements)
        except Exception as e:
            print(f"   [ERROR] MP API Error: {e}")
            return

    # 5c. Calculate Phase Diagram and E_hull
    try:
        # We must filter the offline database down to ONLY the elements present in our specific structure.
        # Otherwise, if the offline DB has 15 elements, the PhaseDiagram math will freeze trying to build a 15-dimensional hull!
        target_elements = set(relaxed_struct.composition.elements)
        filtered_entries = []
        for e in entries:
            entry_elements = set(e.composition.elements)
            if entry_elements.issubset(target_elements):
                filtered_entries.append(e)

        from pymatgen.entries.computed_entries import ComputedEntry
        our_entry = ComputedEntry(
            composition=relaxed_struct.composition,
            energy=total_energy_ev,
            entry_id="CHGNet_Prediction"
        )
        filtered_entries.append(our_entry)
        
        pd = PhaseDiagram(filtered_entries)
        e_hull = pd.get_e_above_hull(our_entry)
        
        print(f"\n=========================================")
        print(f"RESULTS FOR {relaxed_struct.composition.reduced_formula}:")
        print(f"Energy Above Hull (E_hull): {e_hull:.4f} eV/atom")
        
        if e_hull <= args.ehull_threshold:
            print(f"Classification: STABLE (<= {args.ehull_threshold} eV/atom)")
            print(f"-> This material is safe to pass to Stage 2 (ESW Prediction).")
        else:
            print(f"Classification: UNSTABLE (> {args.ehull_threshold} eV/atom)")
            print(f"-> This material should be REJECTED before Stage 2.")
        print(f"=========================================\n")

    except Exception as e:
        print(f"   [ERROR] Failed to calculate E_hull: {e}")

if __name__ == "__main__":
    main()
