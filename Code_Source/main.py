import argparse
import sys
import os
# Adjust path to find modules in src
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from instance import RCPSPInstance
from genetic import GeneticAlgorithm
import time

def main():
    parser = argparse.ArgumentParser(description='RCPSP Solver using GANS')
    # Use relative path assuming running from project root
    default_instance = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'j60_test.sm')
    parser.add_argument('--instance', type=str, default=default_instance, help='Path to instance file')
    parser.add_argument('--pop_size', type=int, default=50, help='Population size')
    parser.add_argument('--generations', type=int, default=100, help='Number of generations')
    parser.add_argument('--output', type=str, default=None, help='File to save the best schedule')
    args = parser.parse_args()

    print(f"Solving instance: {args.instance}")
    if not os.path.exists(args.instance):
        print(f"Error: Instance file not found at {args.instance}")
        return

    instance = RCPSPInstance(args.instance)
    print(instance)

    params = {
        'pop_size': args.pop_size,
        'generations': args.generations
    }

    start_time = time.time()
    ga = GeneticAlgorithm(instance, params)
    best_schedule, best_makespan = ga.run()
    end_time = time.time()

    print(f"Best Makespan: {best_makespan}")
    print(f"Time: {end_time - start_time:.4f}s")
    
    if args.output:
        with open(args.output, 'w') as f:
            f.write(f"Instance: {os.path.basename(args.instance)}\n")
            f.write(f"Makespan: {best_makespan}\n")
            f.write("Schedule (Job ID: Start Time):\n")
            # Sort by job id
            sorted_jobs = sorted(best_schedule.keys())
            for job in sorted_jobs:
                f.write(f"{job}: {best_schedule[job]}\n")
        print(f"Schedule saved to {args.output}")

if __name__ == '__main__':
    main()
