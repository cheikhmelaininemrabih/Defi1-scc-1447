import random

class NeighborhoodSearch:
    def __init__(self, instance, sgs):
        self.instance = instance
        self.sgs = sgs

    def run(self, chromosome, max_steps=100):
        # Hill climbing or Tabu Search
        # Simple Hill Climbing on adjacent swaps
        current_chrom = list(chromosome)
        current_schedule, current_makespan = self.sgs.parallel_sgs(current_chrom)
        
        improved = True
        steps = 0
        while improved and steps < max_steps:
            improved = False
            # Neighborhood: Swap adjacent independent jobs
            # Random shuffle of indices to avoid bias?
            indices = list(range(len(current_chrom) - 1))
            random.shuffle(indices)
            
            for i in indices:
                j1, j2 = current_chrom[i], current_chrom[i+1]
                # Check dependency: if j1 -> j2, cannot swap.
                if j2 not in self.instance.successors[j1]:
                    # Swap
                    current_chrom[i], current_chrom[i+1] = j2, j1
                    # Evaluate
                    schedule, makespan = self.sgs.parallel_sgs(current_chrom)
                    if makespan < current_makespan:
                        current_makespan = makespan
                        current_schedule = schedule
                        improved = True
                        break # First improvement
                    else:
                        # Revert
                        current_chrom[i], current_chrom[i+1] = j1, j2
            steps += 1
            
        return current_chrom, current_schedule, current_makespan
