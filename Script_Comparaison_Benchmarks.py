import os
import argparse
import sys
# Add src to sys.path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Code_Source'))

from instance import RCPSPInstance
from genetic import GeneticAlgorithm

def main():
    parser = argparse.ArgumentParser(description='Verify RCPSP Solver Results')
    parser.add_argument('--data_dir', type=str, required=True, help='Directory containing .sm files')
    parser.add_argument('--solutions', type=str, required=True, help='File containing best known solutions')
    parser.add_argument('--limit', type=int, default=10, help='Limit number of instances to test')
    args = parser.parse_args()

    # Parse solutions file
    # Format: Par Inst Makespan ...
    known_solutions = {}
    with open(args.solutions, 'r') as f:
        lines = f.readlines()
        
    start_parsing = False
    for line in lines:
        if line.startswith('===='):
            start_parsing = not start_parsing # Toggle
            continue
        
        parts = line.strip().split()
        if len(parts) >= 3 and parts[0].isdigit():
            # filename format j60{Par}_{Inst}.sm
            # Par is 1..48, Inst is 1..10
            par = parts[0]
            inst = parts[1]
            makespan = int(parts[2])
            filename = f"j60{par}_{inst}.sm"
            known_solutions[filename] = makespan

    print(f"Loaded {len(known_solutions)} best known solutions.")

    results = []
    
    files = [f for f in os.listdir(args.data_dir) if f.endswith('.sm')]
    # Sort files naturally
    files.sort()
    
    # Filter to only those in known solutions
    files = [f for f in files if f in known_solutions]
    
    if args.limit:
        files = files[:args.limit]

    print(f"Testing on {len(files)} instances...")

    for filename in files:
        filepath = os.path.join(args.data_dir, filename)
        instance = RCPSPInstance(filepath)
        
        # Run GA with beefier params for the challenge
        params = {
            'pop_size': 100, 
            'generations': 100 # Keep moderate for speed in this test
        }
        
        ga = GeneticAlgorithm(instance, params)
        sched, makespan = ga.run()
        
        known = known_solutions[filename]
        gap = (makespan - known) / known * 100
        print(f"{filename}: Found={makespan}, Best={known}, Gap={gap:.2f}%")
        results.append({
            'Instance': filename,
            'Found': makespan,
            'Best': known,
            'Gap': gap
        })

    if not results:
        print("No results generated.")
        return

    avg_gap = sum(r['Gap'] for r in results) / len(results)
    print(f"\nAverage Gap: {avg_gap:.2f}%")
    
    # Save results to file for the challenge submission
    with open("RCPSP_Challenge/results_table.txt", "w") as f:
        f.write("Instance | Found | Best | Gap (%)\n")
        f.write("---|---|---|---\n")
        for r in results:
            f.write(f"{r['Instance']} | {r['Found']} | {r['Best']} | {r['Gap']:.2f}\n")
        f.write(f"\nAverage Gap: {avg_gap:.2f}%")

if __name__ == '__main__':
    main()
