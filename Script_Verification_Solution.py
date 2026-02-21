import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Code_Source'))
from instance import RCPSPInstance

def verify_solution(instance_path, solution_path):
    print(f"Verifying {instance_path} against {solution_path}...")
    instance = RCPSPInstance(instance_path)
    
    # Parse solution
    schedule = {}
    with open(solution_path, 'r') as f:
        for line in f:
            if ':' in line and not line.startswith('Instance') and not line.startswith('Makespan') and not line.startswith('Schedule'):
                parts = line.split(':')
                try:
                    job_id = int(parts[0].strip())
                    start_time = int(parts[1].strip())
                    schedule[job_id] = start_time
                except ValueError:
                    continue

    if not schedule:
        print("Error: No schedule found in solution file.")
        return False

    # Check 1: All jobs scheduled
    # Jobs are 1..num_jobs + dummy start(0) + dummy sink(num_jobs+1)
    # The solver might not output dummy start/sink in file, but they are needed for logic.
    # Usually dummy start is at 0.
    schedule[0] = 0 # Assume dummy start at 0
    
    # Check precedence
    print("Checking precedence constraints...")
    for j in range(1, instance.num_jobs + 2):
        if j not in schedule and j != instance.num_jobs + 1:
             # If sink is missing, we can infer it.
             # But normal jobs must be there.
             print(f"Error: Job {j} not scheduled.")
             return False
        
        if j in schedule:
            start_j = schedule[j]
            for pred in instance.predecessors[j]:
                if pred not in schedule:
                    print(f"Error: Predecessor {pred} of job {j} not scheduled.")
                    return False
                
                finish_pred = schedule[pred] + instance.durations[pred]
                if start_j < finish_pred:
                    print(f"Error: Precedence violation! Job {j} starts at {start_j}, but pred {pred} finishes at {finish_pred}.")
                    return False

    # Check resources
    print("Checking resource constraints...")
    horizon = max(schedule[j] + instance.durations[j] for j in range(1, instance.num_jobs + 1) if j in schedule)
    
    # Calculate usage profile
    usage = {} # time -> [r1, r2, ...]
    
    for j in range(1, instance.num_jobs + 1):
        if j not in schedule: continue
        start = schedule[j]
        duration = instance.durations[j]
        reqs = instance.requests[j]
        
        for t in range(start, start + duration):
            if t not in usage:
                usage[t] = [0] * instance.num_resources
            for r in range(instance.num_resources):
                usage[t][r] += reqs[r]

    # Verify against capacities
    for t, u in usage.items():
        for r in range(instance.num_resources):
            if u[r] > instance.capacities[r]:
                print(f"Error: Resource violation at time {t} for resource {r+1}. Used {u[r]}, Capacity {instance.capacities[r]}.")
                return False

    # Calculate actual makespan
    calc_makespan = 0
    for j in range(1, instance.num_jobs + 1):
        if j in schedule:
            fin = schedule[j] + instance.durations[j]
            if fin > calc_makespan:
                calc_makespan = fin
    
    print("Verification Successful!")
    print(f"Verified Makespan: {calc_makespan}")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 check_solution.py <instance_file> <solution_file>")
        sys.exit(1)
    
    verify_solution(sys.argv[1], sys.argv[2])
