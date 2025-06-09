import json
import random
import time
import numpy as np
import os  
from alphaBeta import AlphaBetaEngine
from gat import Game
from evaluation import Eval

def simulate_game(engine_r: AlphaBetaEngine,
                  engine_b: AlphaBetaEngine,
                  total_time_ms: int) -> str:
    """
    Play a single game until someone wins or the total time_ms elapses.
    Each engine uses its own per-move time budget (in engine.time_ms).
    Returns "r", "b", or "draw".
    """
    game = Game(turn="r")
    deadline = time.time() + total_time_ms/1000

    # alternate moves until terminal or out of time
    while game.win is None and time.time() < deadline:
        turn   = game.turn
        engine = engine_r if turn == "r" else engine_b
        board  = game.oldBoard.copy()

        # 1) get best‐found move as a 2×2 array [[r0,c0],[r1,c1]]
        move = engine.search(board, turn)

        # 2) directly apply it to `Game`
        player = 0 if turn == "r" else 1
        game.move = move
        if move is None:
            break

        r0, c0 = move[0]
        r1, c1 = move[1]
        game.moveCap = abs(r1-r0) + abs(c1-c0)

        # 3) validate & execute
        game.validMove()
        if not game.valid:
            # sanity check: this should never happen in sim
            raise RuntimeError(f"Engine suggested invalid move: {move}")
        game.doMove()
        print(move)

        # 4) check for terminal
        game.determinateWinner()

    # if time ran out with no winner, call determinateWinner again
    if game.win is None:
        game.determinateWinner()
    print(game.win)
    return game.win or "draw"


class GeneticOptimizer:
    def __init__(self, config_path: str):
        with open(config_path) as f:
            self.cfg = json.load(f)

        self.pop_size       = self.cfg["population_size"]
        self.generations    = self.cfg["generations"]
        self.elite_count    = self.cfg["elite_count"]
        self.crossover_rate = self.cfg["crossover_rate"]
        self.mutation_rate  = self.cfg["mutation_rate"]
        self.mutation_sigma = self.cfg["mutation_sigma"]
        self.per_move_time  = self.cfg["per_move_time_ms"]
        self.log_file       = self.cfg["log_file"]
        self.weight_bounds  = self.cfg["weight_bounds"]
        self.keys           = list(self.weight_bounds.keys())

    def init_population(self):
        return [
            {k: random.uniform(*self.weight_bounds[k]) for k in self.keys}
            for _ in range(self.pop_size)
        ]

    def evaluate_fitness(self, population):
        fitness = [0]*len(population)
        for i in range(len(population)):
            j = (i+1) % len(population)
            gene_i, gene_j = population[i], population[j]

            e_i = AlphaBetaEngine(None, time_ms=self.per_move_time)
            e_j = AlphaBetaEngine(None, time_ms=self.per_move_time)
            e_i.config = gene_i.copy()
            e_j.config = gene_j.copy()

            # two games, swap colors
            w1 = simulate_game(e_i, e_j, total_time_ms=self.per_move_time * 100)
            w2 = simulate_game(e_j, e_i, total_time_ms=self.per_move_time * 100)

            if w1 == "r":
                fitness[i] += 1
            elif w1 == "b":
                fitness[j] += 1

            if w2 == "b":
                fitness[j] += 1
            elif w2 == "r":
                fitness[i] += 1

        return fitness

    def select_parent(self, population, fitness):
        minf = min(fitness)
        adj  = [f - minf + 1 for f in fitness]
        total = sum(adj)
        pick = random.uniform(0, total)
        cum = 0
        for gene, w in zip(population, adj):
            cum += w
            if cum >= pick:
                return gene
        return population[-1]

    def crossover(self, p1, p2):
        c1, c2 = {}, {}
        for k in self.keys:
            if random.random() < self.crossover_rate:
                c1[k], c2[k] = p2[k], p1[k]
            else:
                c1[k], c2[k] = p1[k], p2[k]
        return c1, c2

    def mutate(self, gene):
        mutations = 0
        for k in self.keys:
            if random.random() < self.mutation_rate:
                gene[k] += random.gauss(0, self.mutation_sigma)
                lo, hi = self.weight_bounds[k]
                gene[k] = max(lo, min(hi, gene[k]))
                mutations += 1
        return mutations

    def run(self):
        pop = self.init_population()
        with open(self.log_file, "w") as log:
            log.write("Generation | BestFitness | AvgFitness | MinFitness | MaxFitness | GenerationTime(s) | Mutations\n")
            log.flush()
            os.fsync(log.fileno())
            for gen in range(1, self.generations+1):
                print(pop)
                start_time = time.time()
                fitness = self.evaluate_fitness(pop)
                best_idx = int(np.argmax(fitness))
                best_gene= pop[best_idx]

                avg_fit = sum(fitness)/len(fitness)
                min_fit = min(fitness)
                max_fit = max(fitness)

                # create next population
                idx_sorted = sorted(range(len(pop)), key=lambda i: fitness[i], reverse=True)
                new_pop = [pop[i].copy() for i in idx_sorted[:self.elite_count]]

                total_mutations = 0
                while len(new_pop) < self.pop_size:
                    p1 = self.select_parent(pop, fitness)
                    p2 = self.select_parent(pop, fitness)
                    c1, c2 = self.crossover(p1, p2)
                    total_mutations += self.mutate(c1)
                    total_mutations += self.mutate(c2)
                    new_pop.extend([c1, c2])

                pop = new_pop[:self.pop_size]
                gen_time = time.time() - start_time

                log.write(f"{gen:10d} | {fitness[best_idx]:11d} | {avg_fit:10.2f} | {min_fit:10d} | {max_fit:10d} | {gen_time:17.2f} | {total_mutations:9d}\n")
                log.flush()
                os.fsync(log.fileno())


            # final evaluation
            fitness = self.evaluate_fitness(pop)
            best_idx = int(np.argmax(fitness))
            best_gene= pop[best_idx]
            log.write(f"\nFinal best: fitness={fitness[best_idx]}, gene={best_gene}\n")
        return best_gene


if __name__ == "__main__":
    optimizer = GeneticOptimizer("evolution_config.json")
    best = optimizer.run()
    print("Done. Best parameters:", best)