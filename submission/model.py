"""Turn a timetable request into variables, domains and constraints."""

from scheduler.contracts import BinaryConstraint, Problem, UnaryConstraint

# scheduler/catalogue.py defines the parsed records:
# request.components is an ordered tuple, e.g. ("CMPS402.lecture", "CMPS402.tutorial").
# catalogue.sections[component] is a tuple of Section objects. Use section.identifier
# as the domain value; section.meeting gives day, start and end (integer minutes).
# request.unavailable is a tuple of Meeting records. catalogue.links is a tuple
# of Link records: .components orders the endpoints, .allowed holds section-ID pairs.
# scheduler/contracts.py stores callable predicates. The solver calls them later
# with section IDs, in endpoint order. Capture loop data with a factory or defaults.

def overlap(first ,second):
    #btrg3 true law 2 meeting f nfs el youm and they overlap
    return first.day==second.day and first.start<second.end and second.start <first.end
#----------
def get_slots(catalogue,comp):
    # map kol sec-id l meeting bt3ha 
    return {section.identifier: section.meeting for section in catalogue.sections[comp]}

#---------
def rules_available(slots, blocked):
    #unary constraint  section mesh f unaviable slots (im busy)
    def condition(section_id):
        meeting = slots[section_id]
        return not any(overlap(meeting, busy) for busy in blocked)
    return condition

#---------
def _no_clash_rule(first_S, second_S):
    #BINARY CONSTARINT ->2 sections mesh overlap
    def condition(first_id, second_id):
        return not overlap(first_S[first_id], second_S[second_id])
    return condition

#---------
def rule_of_link(allowed_list):
    #chosen pair fe allowlist
    def condition(first_id, second_id):
        return (first_id, second_id) in allowed_list
    return condition

#-------------
def build_domains(catalogue, request):
    # BRGA3 DICTIONARY [string,set[string]] having all
    return {
        component: {section.identifier for section in catalogue.sections[component]}
        for component in request.components
    }

#----------------
def add_constraints(problem, catalogue, request):
    components = request.components
    slots = {component: get_slots(catalogue, component) for component in components}

    #constraint1:mfesh section overlap unaviable slot
    if request.unavailable:
        for component in components:
            rule = rules_available(slots[component], request.unavailable)
            problem.constraints.append(UnaryConstraint(component, rule))

    #constraint2: no clashes bet 2 sections
    for index, first in enumerate(components):
        for second in components[index + 1:]:
            rule = _no_clash_rule(slots[first], slots[second])
            problem.constraints.append(BinaryConstraint((first, second), rule))

    #constraint 3:link befr2 law 2 endpoints needed
    requested = set(components)
    for link in catalogue.links:
        first, second = link.components
        if first in requested and second in requested:
            problem.constraints.append(BinaryConstraint((first, second), rule_of_link(link.allowed)))


def build_problem(catalogue, request):
    """Build a fresh problem before each solve; leave this wiring in place."""
    
    problem = Problem(request.components, build_domains(catalogue, request), [])
    add_constraints(problem, catalogue, request)
    return problem
