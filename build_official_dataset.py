import os
import time
import pandas as pd
from pymatgen.ext.matproj import MPRester
import argparse

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--api_key", type=str, required=True, help="Your MP API Key")
    parser.add_argument("--num_samples", type=int, default=0, help="Number of Li compounds to sample (0 for ALL)")
    args = parser.parse_args()

    excel_path = "ESW_data.xlsx"
    if not os.path.exists(excel_path):
        print("Error: ESW_data.xlsx not found.")
        return

    print("1. Loading official Figshare dataset...")
    df = pd.read_excel(excel_path)
    
    # Clean the dataset (ensure icsd_id exists and filter for Lithium)
    df = df.dropna(subset=['icsd_id'])
    df['icsd_id'] = df['icsd_id'].astype(int)
    df_li = df[df['formula'].str.contains('Li')].copy()
    
    print(f"   Found {len(df_li)} Lithium compounds in the dataset.")
    
    if args.num_samples > 0:
        print(f"   Sampling {args.num_samples} compounds...")
        df_sample = df_li.sample(n=min(args.num_samples, len(df_li)), random_state=42)
    else:
        print(f"   Processing ALL {len(df_li)} Lithium compounds!")
        df_sample = df_li

    cif_dir = "dataset/cifs"
    os.makedirs(cif_dir, exist_ok=True)
    
    final_labels = []
    failed_downloads = []
    
    print("\n2. Querying Materials Project for 3D CIFs...")
    print("   [PRECAUTION] Checkpointing enabled: will skip already downloaded files.")
    print("   [PRECAUTION] Rate Limiting enabled: adding sleep to prevent API bans.")
    
    try:
        with MPRester(args.api_key) as mpr:
            for index, row in df_sample.iterrows():
                icsd = int(row['icsd_id'])
                formula = row['formula']
                v_red = row['esw_red']
                v_ox = row['esw_ox']
                
                m_id = f"icsd-{icsd}"
                cif_path = os.path.join(cif_dir, f"{m_id}.cif")
                
                # PRECAUTION 1: Checkpointing (Don't redownload if it crashed earlier)
                if os.path.exists(cif_path):
                    print(f"   [SKIP] {formula} ({m_id}) already exists. Resuming...")
                    final_labels.append({"material_id": m_id, "formula": formula, "v_red": v_red, "v_ox": v_ox})
                    continue
                
                try:
                    # PRECAUTION 2: Rate Limiting
                    time.sleep(0.5) 
                    
                    structs = mpr.get_structures(formula)
                    if structs:
                        struct = structs[0]
                        struct.to(filename=cif_path)
                        
                        final_labels.append({
                            "material_id": m_id,
                            "formula": formula,
                            "v_red": v_red,
                            "v_ox": v_ox
                        })
                        print(f"   [SAVED] {formula} (ICSD: {icsd}) -> {m_id}.cif")
                    else:
                        print(f"   [WARNING] No structures found for {formula}")
                        failed_downloads.append(formula)
                except Exception as ex:
                    print(f"   [ERROR] Failed to fetch {formula}: {ex}")
                    failed_downloads.append(formula)
                    
    except Exception as e:
        print(f"MP API Connection Error: {e}")

    # PRECAUTION 3: Error Logging
    if failed_downloads:
        with open("failed_downloads.txt", "w") as f:
            for item in failed_downloads:
                f.write("%s\n" % item)
        print(f"\n   [LOG] {len(failed_downloads)} materials failed to download. Check failed_downloads.txt")

    print(f"\n3. Saving new labels to esw_labels.csv...")
    df_final = pd.DataFrame(final_labels)
    df_final.to_csv("esw_labels.csv", index=False)
    
    print("\n=========================================")
    print(f"DATASET READY! Successfully cataloged {len(df_final)} CIFs.")
    print("You can now run 'python stage2_finetune.py' to train on this massive dataset!")
    print("=========================================\n")

if __name__ == "__main__":
    main()
