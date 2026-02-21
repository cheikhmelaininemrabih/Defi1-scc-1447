import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Code_Source'))
from instance import RCPSPInstance

def calculate_critical_path(instance_path):
    print(f"Calculating Critical Path for: {instance_path}")
    instance = RCPSPInstance(instance_path)
    
    # Calculate Earliest Start Time (EST) ignoring resource constraints
    est = {j: 0 for j in range(1, instance.num_jobs + 2)} # +2 for dummy source(1) and sink(num_jobs+2 if strict, but let's use num_jobs)
    # The parser uses 1-based indexing up to num_jobs (which includes sink)
    
    # Topological sort is implicitly handled if we iterate 1..num_jobs because jobs are topologically sorted in PSPLIB
    # (Usually true, but let's be safe and use a dynamic approach or just iterate if reliable)
    # PSPLIB instances are topologically sorted.
    
    for j in range(1, instance.num_jobs + 1):
        duration = instance.durations[j]
        finish_time = est[j] + duration
        
        # Propagate to successors
        if j in instance.successors:
            for succ in instance.successors[j]:
                if est[succ] < finish_time:
                    est[succ] = finish_time

    # The makespan is the EST of the sink node (which is the last job)
    cpm_makespan = est[instance.num_jobs]
    print(f"Critical Path Length (Infinite Resources): {cpm_makespan}")
    return cpm_makespan

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 check_cpm.py <instance_path>")
        sys.exit(1)
    calculate_critical_path(sys.argv[1])
