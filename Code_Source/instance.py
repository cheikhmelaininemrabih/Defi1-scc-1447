import os

class RCPSPInstance:
    def __init__(self, filepath):
        self.filepath = filepath
        self.num_jobs = 0
        self.num_resources = 0
        self.durations = [] # 1-based index (0 is dummy start)
        self.requests = []  # 1-based index
        self.successors = {} # 1-based index to list
        self.predecessors = {} # 1-based index to list
        self.capacities = []
        self.parse()

    def parse(self):
        with open(self.filepath, 'r') as f:
            lines = f.readlines()

        mode = None
        for line in lines:
            line = line.strip()
            if not line or line.startswith('*'):
                continue
            
            if line.startswith('jobs (incl. supersource/sink ):'):
                 self.num_jobs = int(line.split(':')[1].strip())
                 self.durations = [0] * (self.num_jobs + 1)
                 self.requests = [[] for _ in range(self.num_jobs + 1)]
                 # Using dicts for easy access, but lists are faster
                 self.successors = {i: [] for i in range(1, self.num_jobs + 1)}
                 self.predecessors = {i: [] for i in range(1, self.num_jobs + 1)}
                 continue

            if 'renewable' in line and ':' in line:
                try:
                    parts = line.split(':')
                    val = parts[1].strip().split()[0]
                    self.num_resources = int(val)
                except:
                    pass
                continue

            if line.startswith('PRECEDENCE RELATIONS:'):
                mode = 'PRECEDENCE'
                continue
            
            if line.startswith('REQUESTS/DURATIONS:'):
                mode = 'REQUESTS'
                continue
            
            if line.startswith('RESOURCEAVAILABILITIES:'):
                mode = 'RESOURCES'
                continue
            
            if mode == 'PRECEDENCE':
                if line.startswith('jobnr.'): continue
                parts = list(map(int, line.split()))
                if not parts: continue
                job_id = parts[0]
                # num_successors = parts[2]
                succs = parts[3:]
                self.successors[job_id] = succs
                for s in succs:
                    if s not in self.predecessors: self.predecessors[s] = []
                    self.predecessors[s].append(job_id)
            
            elif mode == 'REQUESTS':
                if line.startswith('jobnr.') or line.startswith('-----'): continue
                parts = list(map(int, line.split()))
                if not parts: continue
                job_id = parts[0]
                # mode = parts[1] (should be 1)
                duration = parts[2]
                reqs = parts[3:]
                self.durations[job_id] = duration
                self.requests[job_id] = reqs
            
            elif mode == 'RESOURCES':
                if line.startswith('R'): continue
                self.capacities = list(map(int, line.split()))
                mode = None # Done

    def __repr__(self):
        return f"RCPSPInstance(jobs={self.num_jobs}, res={self.num_resources})"
