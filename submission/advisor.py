"""Answer one what-if question using the supplied feasibility callback."""

from scheduler.contracts import Advice, SolveStatus, Verdict


def make_restrictions(catalogue, request, query):
    """Translate the question into allowed section IDs. Do not call the solver here."""
    if query.kind == "take":
        return {query.component: {query.section}}

    if query.kind == "unavoidable":
        return {
            query.component: {
                section.identifier
                for section in catalogue.sections[query.component]
                if section.identifier != query.section
            }
        }

    if query.kind == "avoid-day":
        return {
            component: {
                section.identifier
                for section in catalogue.sections[component]
                if section.meeting.day != query.day
            }
            for component in request.components
        }

    raise ValueError(f"Unsupported query kind: {query.kind}")


def base_failure(base):
    """Return an Advice if the base prevents a trial, otherwise return None."""
    if base.status == SolveStatus.UNSAT:
        return Advice(Verdict.BASE_INFEASIBLE)
    if base.status == SolveStatus.LIMIT:
        return Advice(Verdict.INCONCLUSIVE)
    return None 


def interpret_trial(kind, trial):
    """Turn the restricted solve into Advice; called only after a feasible base."""
    if trial.status == SolveStatus.LIMIT:
        return Advice(Verdict.INCONCLUSIVE)

    if kind == "unavoidable":
        if trial.status == SolveStatus.SAT:
            # a schedule exists without the section: counterexample
            return Advice(Verdict.NOT_UNAVOIDABLE, trial.schedule)
        return Advice(Verdict.UNAVOIDABLE)

    # take and avoid-day
    if trial.status == SolveStatus.SAT:
        return Advice(Verdict.POSSIBLE, trial.schedule)
    return Advice(Verdict.IMPOSSIBLE)


def answer_query(catalogue, request, query, solve_request):
    """Run the base, stop if needed, then run and interpret one what-if solve."""
    base = solve_request({})
    stop = base_failure(base)
    if stop is not None:
        return stop
    restrictions = make_restrictions(catalogue, request, query)
    return interpret_trial(query.kind, solve_request(restrictions))