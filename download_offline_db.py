import argparse
from pymatgen.ext.matproj import MPRester
from monty.serialization import dumpfn

def main():
    parser = argparse.ArgumentParser(description="Download offline reference entries for specific elements from Materials Project.")
    parser.add_argument("--api_key", type=str, required=True, help="Your Materials Project API Key")
    # Defaulting to a smaller subset to avoid the 414 URI Too Large error from Cloudflare.
    # To test the NaCl file, use --elements Na Cl
    parser.add_argument("--elements", nargs="+", default=["Li", "Fe", "P", "O"], 
                        help="List of elements to include in the offline database.")
    parser.add_argument("--output", type=str, default="offline_db.json", help="Output JSON file name")
    args = parser.parse_args()

    print(f"--- Downloading Offline Database ---")
    try:
        # mp-api handles MPRester automatically now
        with MPRester(args.api_key) as mpr:
            print(f"Downloading all phase diagram entries for the chemical system combining:")
            print(f"Elements: {args.elements}")
            print("This may take 1-3 minutes depending on the number of elements...")
            
            # get_entries_in_chemsys automatically gets all sub-combinations (e.g. pure Li, pure P, Li-P, Li-S-P)
            entries = mpr.get_entries_in_chemsys(args.elements)
            
            print(f"Successfully downloaded {len(entries)} reference entries.")
            print(f"Saving to {args.output}...")
            
            # Using monty's dumpfn handles the complex pymatgen Python objects serialization to JSON natively
            dumpfn(entries, args.output)
            print(f"Done! You can now run Stage 1 completely offline.")
    except Exception as e:
        print(f"Error downloading data: {e}")
        print("Please verify your API key is correct and that you have installed 'mp-api' via pip.")

if __name__ == "__main__":
    main()
