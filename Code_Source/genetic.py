import random
from sgs import SGS
from ns import NeighborhoodSearch

class GeneticAlgorithm:
    def __init__(self, instance, params):
        self.instance = instance
        self.params = params
        self.sgs = SGS(instance)
        self.ns = NeighborhoodSearch(instance, self.sgs)
        self.population = [] 
        self.best_solution = None
        self.best_makespan = float('inf')

    def initialize_population(self):
        pop_size = self.params.get('pop_size', 50)
        for _ in range(pop_size):
            chrom = self.generate_random_chromosome()
            schedule, makespan = self.sgs.parallel_sgs(chrom)
            self.population.append({'chrom': chrom, 'schedule': schedule, 'makespan': makespan})
            if makespan < self.best_makespan:
                self.best_makespan = makespan
                self.best_solution = schedule
        print(f"Initialized population with best makespan: {self.best_makespan}")

    def generate_random_chromosome(self):
        # Topological sort
        in_degree = {i: len(self.instance.predecessors[i]) for i in range(1, self.instance.num_jobs + 1)}
        zero_in = [i for i in range(1, self.instance.num_jobs + 1) if in_degree[i] == 0]
        topo = []
        import copy
        while zero_in:
            idx = random.randint(0, len(zero_in) - 1)
            node = zero_in.pop(idx)
            topo.append(node)
            for succ in self.instance.successors[node]:
                in_degree[succ] -= 1
                if in_degree[succ] == 0: zero_in.append(succ)
        return topo

    def select_parent(self):
        tournament_size = 3
        candidates = random.sample(self.population, min(len(self.population), tournament_size))
        candidates.sort(key=lambda x: x['makespan'])
        return candidates[0]['chrom']

    def crossover(self, p1, p2):
        if len(p1) < 2: return p1
        cut = random.randint(1, len(p1) - 1)
        child = p1[:cut]
        p1_set = set(child)
        for job in p2:
            if job not in p1_set: child.append(job)
        return child

    def mutate(self, chrom):
        if len(chrom) < 2: return chrom
        idx = random.randint(0, len(chrom) - 2)
        j1, j2 = chrom[idx], chrom[idx+1]
        if j2 not in self.instance.successors[j1]: chrom[idx], chrom[idx+1] = j2, j1
        return chrom

    def run(self):
        self.initialize_population()
        last_improvement_gen = 0
        
        for gen in range(self.params.get('generations', 100)):
            new_pop = []
            self.population.sort(key=lambda x: x['makespan'])
            new_pop.extend(self.population[:2])
            
            # Selection, Crossover, Mutation
            while len(new_pop) < self.params.get('pop_size', 50):
                p1 = self.select_parent()
                p2 = self.select_parent()
                child_chrom = self.crossover(p1, p2)
                if random.random() < 0.1: child_chrom = self.mutate(child_chrom)
                
                schedule, makespan = self.sgs.parallel_sgs(child_chrom)
                new_pop.append({'chrom': child_chrom, 'schedule': schedule, 'makespan': makespan})
                
                if makespan < self.best_makespan:
                    self.best_makespan = makespan
                    self.best_solution = schedule
                    last_improvement_gen = gen
            
            self.population = new_pop
            
            # Neighborhood Search every N gens without improvement
            if (gen - last_improvement_gen) > 10:
                print(f"Applying NS at generation {gen}")
                # Apply NS to best individual
                best_chrom = self.population[0]['chrom']
                imp_chrom, imp_sched, imp_makespan = self.ns.run(best_chrom, max_steps=50)
                if imp_makespan < self.best_makespan:
                    print(f"NS improved makespan from {self.best_makespan} to {imp_makespan}")
                    self.best_makespan = imp_makespan
                    self.best_solution = imp_sched
                    self.population[0] = {'chrom': imp_chrom, 'schedule': imp_sched, 'makespan': imp_makespan}
                    last_improvement_gen = gen
            
            if gen % 10 == 0:
                print(f"Gen {gen}: Best Makespan = {self.best_makespan}")
        
        return self.best_solution, self.best_makespan
