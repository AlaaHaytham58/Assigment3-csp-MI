"""Implement the generic CSP algorithms, without inspecting timetable records."""

from scheduler.contracts import BinaryConstraint, UnaryConstraint

# scheduler/contracts.py supplies Problem.variables, .domains and .constraints.
# problem.is_complete(assignment) checks for all variables; it does NOT check validity.
# problem.satisfies_constraints(assignment) expects a complete assignment.
# A unary condition takes one value. A binary condition takes two in
# constraint.variables order; constraint.is_satisfied({name: value, ...}) handles that order.
# constraint.get_other(variable) returns the other endpoint; call it only on an endpoint.
#
# In MRV, LCV and forward checking, domains holds only UNASSIGNED variables.
# A missing key means assigned. A present key with set() means unassigned with no choices.

def get_neighbors(problem,variable,domains):
    #brg3aneighbor:[rules ben varaible w neighbor]ll unassigned neighbor
    neighbors={}
    for constraint in problem.constraints:
        if isinstance(constraint,BinaryConstraint) and variable in constraint.variables:
            other=constraint.get_other(variable)
            if other!= variable and other in domains:
                if other not in neighbors:
                    neighbors[other]=[]
                neighbors[other].append(constraint)
    return neighbors

def pair_is_ok(rules,var1,value1,var2,value2):
    #btrg3 true law pair of val pass kol rule maygoda
    pair={var1:value1,var2:value2}
    for rule in rules:
        if not rule.is_satisfied(pair):
            return False
    return True


                
#applying the busy-time rules unary rule
#this runs once, at the very start, before searching.
#It removes every section that falls in your busy time.
def one_consistency(problem):
    """Filter unary domains, remove unary constraints and return whether all domains survive."""
    # Build the retained constraint list separately; do not delete items during iteration.
    binary_constraints = []
    for constraint in problem.constraints:
        if isinstance(constraint, UnaryConstraint):
            #const_> unary
            good_values = set()
            for value in problem.domains[constraint.variable]:
                if constraint.condition(value):
                    good_values.add(value)
            problem.domains[constraint.variable] = good_values
        else:
            #keda mesh n2s 5er binary constarint
            binary_constraints.append(constraint)
    problem.constraints = binary_constraints
    #ashof law fe deadend
    for variable in problem.domains:
        if len(problem.domains[variable]) == 0:
            return False
    return True

#eh comp el gay??
#bykhod comp el 3ndo a2l 3dd mn options left

#{"Y": set(), "Z": {1, 2}}, MRV must pick Y. leh b2a
#signal to giveup early on y that is it not giving error take care
def minimum_remaining_values(problem, domains):
    """Choose the smallest current domain, including size zero; use declared order for ties."""
    best_variable = None
    for variable in problem.variables:
         if variable in domains:
             # shof bas el not assigned 
             #cas1:tb2a awl whda 5odha 
             #case2:3ndha fewer option than current one
             #takeecare:< mesh <= 3lshan law fe 2 have same no of options take first one enter 
                if best_variable is None or len(domains[variable]) < len(domains[best_variable]):
                    best_variable = variable
    return best_variable

#any order try b options??
#bkhod option hurt neighbors least
def least_constraining_values(problem, variable, domains):
    """Order values by distinct neighbor values removed; break ties by ascending value."""
    # LCV only scores the choices; it must not change the supplied domains.
    neighbors = get_neighbors(problem, variable, domains)
    scores = [] #l kol option score bta3o
    for value in domains[variable]:
            removed = 0
            for neighbor in neighbors: #count damage this cause
                #leh bn3d neighbour only once? pair_ok heck kol rules saw mara wahda
                for neighbor_value in domains[neighbor]:
                    if not pair_is_ok(neighbors[neighbor], variable, value, neighbor, neighbor_value):
                        removed += 1
            scores.append((removed, value))

    scores.sort() # rtb on dmamge w khod el value for a2l score of damage
    ordered_values = []
    for removed, value in scores:
            ordered_values.append(value)
    return ordered_values

#b4el option b3d choice
def forward_checking(problem, assigned_variable, assigned_value, domains):
    """Filter all direct unassigned neighbors and report whether domains survive."""
    # assigned_variable has already been removed from domains. Apply all relevant
    # predicates for each neighbor. Keep size-zero entries; do not propagate from neighbors.
    neighbors = get_neighbors(problem, assigned_variable, domains)
    for neighbor in neighbors:
        still_ok = set()
        for neighbor_value in domains[neighbor]:
            if pair_is_ok(neighbors[neighbor], assigned_variable, assigned_value, neighbor, neighbor_value):
                still_ok.add(neighbor_value)
        domains[neighbor] = still_ok

    for variable in domains:
        if len(domains[variable]) == 0:
            return False
    return True


def solve(problem):
    if not one_consistency(problem):
        return None

    domains = {variable: set(values) for variable, values in problem.domains.items()}

    def backtrack(assignment, domains):
        if problem.is_complete(assignment):
            return assignment

        variable = minimum_remaining_values(problem, domains)

        for value in least_constraining_values(problem, variable, domains):
            new_assignment = dict(assignment)
            new_assignment[variable] = value

            new_domains = {v: set(d) for v, d in domains.items() if v != variable}

            if forward_checking(problem, variable, value, new_domains):
                result = backtrack(new_assignment, new_domains)
                if result is not None:
                    return result

        return None

    return backtrack({}, domains)

def arc_consistency(problem):
    """Run AC-3 on a binary CSP after unary filtering and report whether all domains survive."""
    # first thing if any variable domain is empty then no soln 
    for variable in problem.domains:
        if len(problem.domains[variable]) == 0:
            return False

    
    all_neighbors = {}
    for variable in problem.domains:
        all_neighbors[variable] = get_neighbors(problem, variable, problem.domains)

    arcs = set()
    for variable in all_neighbors:
        for other in all_neighbors[variable]:
            arcs.add((variable, other))

    while arcs:
        # we stop when arc set is empty
        start, end = arcs.pop()
        rules = all_neighbors[start][end]

        
        supported = set()
        for start_value in problem.domains[start]:
            for end_value in problem.domains[end]:
                if pair_is_ok(rules, start, start_value, end, end_value):
                    supported.add(start_value)
                    break

        if len(supported) < len(problem.domains[start]):
            problem.domains[start] = supported
            if len(supported) == 0:
                # this means that its domain become empty and no solution is possible
                return False
            
            
            for other in all_neighbors[start]:
                if other != end:
                    arcs.add((other, start))
    return True
