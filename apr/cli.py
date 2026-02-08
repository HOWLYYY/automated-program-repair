import argparse
from apr.engine import run_repair


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["run"])
    p.add_argument("benchmark_dir", help="e.g., benchmarks/b1_off_by_one")
    p.add_argument("--pop", type=int, default=30)
    p.add_argument("--gens", type=int, default=50)
    p.add_argument("--seed", type=int, default=0)
    args = p.parse_args()

    if args.cmd == "run":
        result = run_repair(
            benchmark_dir=args.benchmark_dir,
            pop_size=args.pop,
            generations=args.gens,
            seed=args.seed,
        )

        if result["success"]:
            print("\n[SUCCESS] Repaired! Candidate written to:", result["repaired_path"])
        else:
            print("\n[FAILED] No full repair found.")
            print("Best candidate written to:", result["repaired_path"])

        print("Fitness:", result["best_fitness"])
        print(
            "PosT:",
            "passed=", result["pos_passed"],
            "failed=", result["pos_failed"],
            "| NegT:",
            "passed=", result["neg_passed"],
            "failed=", result["neg_failed"],
        )


if __name__ == "__main__":
    main()
