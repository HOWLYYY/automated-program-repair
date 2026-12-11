import random

from apr.represent import Candidate
from apr.test_runner import open_benchmark, run_pytest
from apr.fault_localization import load_weights, weighted_line_choice
from apr.mutate import mutate


def fitness(pos_passed: int, neg_passed: int) -> int:
    """
    Assignment Table 1:
      WP(osT) = 1
      WN(egT) = 10
    """
    return 1 * pos_passed + 10 * neg_passed


def tournament_select(rng, population, scores, k=3):
    best = None
    best_s = None
    for _ in range(k):
        idx = rng.randrange(len(population))
        s = scores[idx]
        if best is None or s > best_s:
            best = population[idx]
            best_s = s
    return best


def crossover(rng, p1: Candidate, p2: Candidate):
    """One-point crossover on line lists."""
    a = list(p1.lines)
    b = list(p2.lines)
    if len(a) < 2 or len(b) < 2:
        return p1, p2

    cut1 = rng.randrange(1, len(a))
    cut2 = rng.randrange(1, len(b))
    c1 = Candidate(tuple(a[:cut1] + b[cut2:]))
    c2 = Candidate(tuple(b[:cut2] + a[cut1:]))
    return c1, c2


def run_repair(benchmark_dir: str, pop_size=40, generations=50, seed=0):
    if not isinstance(pop_size, int) or isinstance(pop_size, bool) or not 1 <= pop_size <= 200:
        raise ValueError("pop_size must be an integer from 1 to 200")
    if not isinstance(generations, int) or isinstance(generations, bool) or not 1 <= generations <= 200:
        raise ValueError("generations must be an integer from 1 to 200")
    rng = random.Random(seed)
    bdir = open_benchmark(benchmark_dir)
    benchmark_dir = str(bdir)
    weights_path = bdir / "fault_localization.json"
    if not weights_path.is_file() or weights_path.resolve().parent != bdir:
        raise ValueError("fault_localization.json must be a file inside the benchmark directory")

    buggy_path = bdir / "buggy.py"
    buggy_lines = buggy_path.read_text(encoding="utf-8").splitlines(keepends=True)
    base = Candidate(tuple(buggy_lines))

    weights = load_weights(benchmark_dir)

    cache = {}  # cand_hash -> (pos_passed, pos_failed, neg_passed, neg_failed, fit, res)

    def eval_cand(c: Candidate):
        h = c.hash()
        if h in cache:
            return cache[h]

        res = run_pytest(benchmark_dir, c.text())

        pos_passed = res["pos_passed"]  
        pos_failed = res["pos_failed"]  
        neg_passed = res["neg_passed"]
        neg_failed = res["neg_failed"]  

        f = fitness(pos_passed, neg_passed) 

        cache[h] = (pos_passed, pos_failed, neg_passed, neg_failed, f, res) 
        return cache[h]

    # 4) initial population(P, pop_size)
    population = [base]
    while len(population) < pop_size:
        sln = weighted_line_choice(rng, weights) if rng.random() < 0.8 else None
        population.append(mutate(rng, base, sln))

    best = base
    best_pos_passed, best_pos_failed, best_neg_passed, best_neg_failed, best_fit, best_res = eval_cand(best)

    for gen in range(generations):
        # evaluate population
        scores = []
        for c in population:
            pos_passed, pos_failed, neg_passed, neg_failed, f, res = eval_cand(c)
            scores.append(f)
            if f > best_fit:
                best = c
                best_pos_passed, best_pos_failed, best_neg_passed, best_neg_failed, best_fit, best_res = (
                    pos_passed, pos_failed, neg_passed, neg_failed, f, res
                )

        print(
            f"Gen {gen:02d} | best_fit={best_fit} "
            f"pos_passed={best_pos_passed} pos_failed={best_pos_failed} "
            f"neg_passed={best_neg_passed} neg_failed={best_neg_failed}"
        )

        # 16) stop when max fitness achieved:
        if best_pos_failed == 0 and best_neg_failed == 0 and best_res["ok"]:
            repaired_path = str(bdir / "repaired.py")
            (bdir / "repaired.py").write_text(best.text(), encoding="utf-8")
            return {
                "success": True,
                "best_fitness": best_fit,
                "pos_passed": best_pos_passed,  
                "pos_failed": best_pos_failed, 
                "neg_passed": best_neg_passed,  
                "neg_failed": best_neg_failed, 
                "repaired_path": repaired_path,
            }

        # 6) Viable = candidates with f(P) > 0
        viable = [c for c, s in zip(population, scores) if s > 0]
        viable_scores = [s for s in scores if s > 0]

        # fallback: if nothing viable, allow selection from whole population
        if not viable:
            viable = population[:]
            viable_scores = scores[:]

        # 7–12) NewPop from selection + crossover (keep parents + children)
        newpop = []
        pairs = pop_size // 2
        for _ in range(pairs):
            p1 = tournament_select(rng, viable, viable_scores, k=3)
            p2 = tournament_select(rng, viable, viable_scores, k=3)
            c1, c2 = crossover(rng, p1, p2)
            newpop.extend([p1, p2, c1, c2])

        # 13–15) Popul = mutate each variant (PathV guides mutation)
        population = []
        for v in newpop[:pop_size]:
            sln = weighted_line_choice(rng, weights) if rng.random() < 0.8 else None
            population.append(mutate(rng, v, sln))

    # no full repair found
    repaired_path = str(bdir / "best_candidate.py")
    (bdir / "best_candidate.py").write_text(best.text(), encoding="utf-8")
    return {
        "success": False,
        "best_fitness": best_fit,
        "pos_passed": best_pos_passed,  
        "pos_failed": best_pos_failed, 
        "neg_passed": best_neg_passed,  
        "neg_failed": best_neg_failed,  
        "repaired_path": repaired_path,
    }
