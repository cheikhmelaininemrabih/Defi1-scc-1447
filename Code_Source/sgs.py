import heapq

class SGS:
    def __init__(self, instance):
        self.instance = instance

    def serial_sgs(self, priority_list):
        priority_map = {job: i for i, job in enumerate(priority_list)}
        num_jobs = self.instance.num_jobs
        schedule = {}
        scheduled = set()
        
        unscheduled_preds = {j: len(self.instance.predecessors[j]) for j in range(1, num_jobs + 1)}
        
        eligible = []
        for j in range(1, num_jobs + 1):
            if unscheduled_preds[j] == 0:
                heapq.heappush(eligible, (priority_map.get(j, float('inf')), j))
        
        resources_usage = {} 
        def get_usage(t):
            if t not in resources_usage: resources_usage[t] = [0] * self.instance.num_resources
            return resources_usage[t]

        def check_feasibility(start, duration, reqs):
            for t in range(start, start + duration):
                usage = get_usage(t)
                for r in range(self.instance.num_resources):
                    if usage[r] + reqs[r] > self.instance.capacities[r]: return False
            return True

        def book_resources(start, duration, reqs):
            for t in range(start, start + duration):
                usage = get_usage(t)
                for r in range(self.instance.num_resources): usage[r] += reqs[r]

        completed_jobs_count = 0
        while completed_jobs_count < num_jobs:
            if not eligible: 
                # Deadlock or disconnected graph?
                break
                
            prio, job = heapq.heappop(eligible)
            
            est = 0
            for pred in self.instance.predecessors[job]:
                if pred in schedule:
                    finish = schedule[pred] + self.instance.durations[pred]
                    if finish > est: est = finish
            
            duration = self.instance.durations[job]
            reqs = self.instance.requests[job]
            
            start_time = est
            while True:
                if check_feasibility(start_time, duration, reqs): break
                start_time += 1
            
            schedule[job] = start_time
            book_resources(start_time, duration, reqs)
            scheduled.add(job)
            completed_jobs_count += 1
            
            for succ in self.instance.successors[job]:
                unscheduled_preds[succ] -= 1
                if unscheduled_preds[succ] == 0:
                    heapq.heappush(eligible, (priority_map.get(succ, float('inf')), succ))

        makespan = 0
        if num_jobs in schedule:
            makespan = schedule[num_jobs] + self.instance.durations[num_jobs] # Sink finish
        else:
             # Calculate max finish
             for j in range(1, num_jobs + 1):
                 if j in schedule:
                     fin = schedule[j] + self.instance.durations[j]
                     if fin > makespan: makespan = fin
        return schedule, makespan

    def parallel_sgs(self, priority_list):
        priority_map = {job: i for i, job in enumerate(priority_list)}
        num_jobs = self.instance.num_jobs
        schedule = {}
        active_jobs = [] 
        scheduled = set()
        completed = set()
        
        unscheduled_preds = {j: len(self.instance.predecessors[j]) for j in range(1, num_jobs + 1)}
        
        time = 0
        
        while len(scheduled) < num_jobs:
            active_jobs.sort(key=lambda x: x[0])
            while active_jobs and active_jobs[0][0] <= time:
                finish, job = active_jobs.pop(0)
                completed.add(job)
                for succ in self.instance.successors[job]: 
                    unscheduled_preds[succ] -= 1
            
            eligible = [j for j in range(1, num_jobs + 1) if j not in scheduled and unscheduled_preds[j] == 0]
            eligible.sort(key=lambda x: priority_map.get(x, float('inf')))
            
            current_usage = [0] * self.instance.num_resources
            for finish, job in active_jobs:
                reqs = self.instance.requests[job]
                for r in range(self.instance.num_resources): current_usage[r] += reqs[r]
            
            if not self.instance.capacities: # Safety if capacities not parsed
                 available = [9999] * self.instance.num_resources
            else:
                 available = [self.instance.capacities[r] - current_usage[r] for r in range(self.instance.num_resources)]
            
            scheduled_something = False
            for job in eligible:
                reqs = self.instance.requests[job]
                possible = True
                for r in range(self.instance.num_resources):
                    if reqs[r] > available[r]: 
                        possible = False; break
                
                if possible:
                    schedule[job] = time
                    scheduled.add(job)
                    duration = self.instance.durations[job]
                    active_jobs.append((time + duration, job))
                    scheduled_something = True
                    for r in range(self.instance.num_resources): available[r] -= reqs[r]

            if len(scheduled) < num_jobs:
                if active_jobs:
                    next_finish = min(j[0] for j in active_jobs)
                    if next_finish > time: time = next_finish
                    else: 
                        # Loop prevention for 0 duration jobs?
                        # If next_finish == time, we loop again to process it.
                        # But wait, if we just added a 0-duration job, it finishes at time.
                        # We must allow the loop to continue at SAME time to process completion.
                        # So we do NOT increment time if we just scheduled something with 0 duration?
                        # Or if there are active jobs finishing at time.
                        # My loop  handles it.
                        # But we are at end of loop.
                        # We should check if active_jobs has anything <= time.
                        # If yes, continue loop at same time.
                        # If no, advance time.
                        
                        has_pending_completion = False
                        for finish, job in active_jobs:
                             if finish <= time: has_pending_completion = True; break
                        
                        if not has_pending_completion:
                            time = next_finish
                        else:
                            pass # Continue loop at same time
                elif unscheduled_preds[num_jobs] == 0 and num_jobs not in scheduled:
                    # Special case for sink if not caught?
                    # Should be caught by eligible loop.
                    # Unless capacity issue? Sink usually 0 res.
                    schedule[num_jobs] = time
                    scheduled.add(num_jobs)
                    break
                else: 
                    # Deadlock prevention
                    time += 1
        
        makespan = 0
        if num_jobs in schedule:
             makespan = schedule[num_jobs] + self.instance.durations[num_jobs]
        else:
             for j in range(1, num_jobs + 1):
                 if j in schedule:
                     fin = schedule[j] + self.instance.durations[j]
                     if fin > makespan: makespan = fin

        return schedule, makespan
