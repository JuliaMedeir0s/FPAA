import random
import statistics
import math
import matplotlib.pyplot as plt

POP_SIZE = 10         
GENERATIONS = 6
MUTATION_RATE = 0.2

APPEARANCES = {
    0: "Coelho",
    1: "Urso",
    2: "Elefante",
}

WEAPONS = {
    0: "Soco",
    1: "Lança-chamas",
    2: "Lança-míssil",
    3: "Bomba",
    4: "Trovão",
}

# Faixas dos genes
HP_RANGE = (30, 500)
DAMAGE_RANGE = (1, 20)
ATTACK_SPEED_RANGE = (0.5, 2.0)
MOVE_SPEED_RANGE = (1.0, 5.0)
ACCURACY_RANGE = (1, 100)

def create_random_npc():
    return {
        "appearance": random.randint(0, 2),
        "weapon": random.randint(0, 4),
        "hp": random.randint(*HP_RANGE),
        "damage": random.randint(*DAMAGE_RANGE),
        "attack_speed": round(random.uniform(*ATTACK_SPEED_RANGE), 2),
        "move_speed": round(random.uniform(*MOVE_SPEED_RANGE), 2),
        "healer": random.randint(0, 1),
        "run_away": random.randint(0, 1),
        "accuracy": random.randint(*ACCURACY_RANGE),
    }

def fitness(npc):
    score = (
        0.4 * npc["hp"] +
        3.0 * npc["damage"] +
        0.2 * npc["accuracy"] -
        5.0 * npc["attack_speed"] -
        1.0 * npc["move_speed"] +
        5.0 * npc["healer"] -
        3.0 * npc["run_away"]
    )
    return score

def npc_to_lines(npc, title="NPC"):
    lines = []
    lines.append(f" {title:^32} ")
    lines.append(f" Tipo  : {APPEARANCES[npc['appearance']]:<12}")
    lines.append(f" Arma  : {WEAPONS[npc['weapon']]:<12}")
    lines.append(f" HP    : {npc['hp']:<4}  Dano : {npc['damage']:<2}")
    lines.append(f" AtkSpd: {npc['attack_speed']:<4} MovSpd: {npc['move_speed']:<4}")
    lines.append(f" Heal  : {bool(npc['healer'])!s:<5} RunAway: {bool(npc['run_away'])!s:<5}")
    lines.append(f" Acc   : {npc['accuracy']:<3}")
    lines.append(f" Fit   : {fitness(npc):.1f}")
    return lines

def print_npc_card(npc, title="NPC"):
    lines = npc_to_lines(npc, title)
    width = max(len(line) for line in lines) + 2
    top_bottom = "┌" + "─" * width + "┐"
    bottom = "└" + "─" * width + "┘"

    print(top_bottom)
    for line in lines:
        padding = " " * (width - len(line))
        print("│" + line + padding + "│")
    print(bottom)
    print()

def print_two_cards_side_by_side(npc1, npc2, title1="NPC A", title2="NPC B"):
    lines1 = npc_to_lines(npc1, title1)
    lines2 = npc_to_lines(npc2, title2)
    width1 = max(len(line) for line in lines1) + 2
    width2 = max(len(line) for line in lines2) + 2

    top1 = "┌" + "─" * width1 + "┐"
    bottom1 = "└" + "─" * width1 + "┘"
    top2 = "┌" + "─" * width2 + "┐"
    bottom2 = "└" + "─" * width2 + "┘"

    print(top1 + "   " + top2)
    for l1, l2 in zip(lines1, lines2):
        pad1 = " " * (width1 - len(l1))
        pad2 = " " * (width2 - len(l2))
        print("│" + l1 + pad1 + "│   " + "│" + l2 + pad2 + "│")
    print(bottom1 + "   " + bottom2)
    print()

def select_parents(population):
    # Seleção por corte
    sorted_pop = sorted(population, key=fitness, reverse=True)
    cut = len(population) // 2
    return sorted_pop[:cut]

def crossover(parent1, parent2):
    child = {}
    for gene in parent1.keys():
        if random.random() < 0.5:
            child[gene] = parent1[gene]
        else:
            child[gene] = parent2[gene]
    return child

def mutate(npc):
    new = npc.copy()
    # Mutação categórica
    if random.random() < MUTATION_RATE:
        new["appearance"] = random.randint(0, 2)
    if random.random() < MUTATION_RATE:
        new["weapon"] = random.randint(0, 4)

    # Mutação numérica
    if random.random() < MUTATION_RATE:
        new["hp"] = random.randint(*HP_RANGE)
    if random.random() < MUTATION_RATE:
        new["damage"] = random.randint(*DAMAGE_RANGE)
    if random.random() < MUTATION_RATE:
        new["attack_speed"] = round(random.uniform(*ATTACK_SPEED_RANGE), 2)
    if random.random() < MUTATION_RATE:
        new["move_speed"] = round(random.uniform(*MOVE_SPEED_RANGE), 2)
    if random.random() < MUTATION_RATE:
        new["accuracy"] = random.randint(*ACCURACY_RANGE)

    # Mutação booleana
    if random.random() < MUTATION_RATE:
        new["healer"] = 1 - new["healer"]
    if random.random() < MUTATION_RATE:
        new["run_away"] = 1 - new["run_away"]

    return new

# População inicial
population = [create_random_npc() for _ in range(POP_SIZE)]

avg_fitness_history = []
best_fitness_history = []

# Guardar melhor indivíduo da geração 0 e da última
best_gen0 = None
best_last = None

for gen in range(GENERATIONS):
    fits = [fitness(n) for n in population]
    avg_fit = statistics.mean(fits)
    best = max(population, key=fitness)
    avg_fitness_history.append(avg_fit)
    best_fitness_history.append(fitness(best))

    if gen == 0:
        best_gen0 = best.copy()
    best_last = best.copy()

    print(f"===== Geração {gen} =====")
    sorted_pop = sorted(population, key=fitness, reverse=True)
    print_npc_card(sorted_pop[0], title="Melhor NPC")
    print_npc_card(sorted_pop[1], title="Segundo melhor NPC")

    # Seleção
    parents = select_parents(population)

    # Nova população - crossover + mutação
    new_population = []
    while len(new_population) < POP_SIZE:
        p1, p2 = random.sample(parents, 2)
        child = crossover(p1, p2)
        child = mutate(child)
        new_population.append(child)

    population = new_population

print("===== Comparação geração inicial vs geração final =====")
print_two_cards_side_by_side(best_gen0, best_last,
                             title1="Melhor Geração 0",
                             title2=f"Melhor Geração {GENERATIONS-1}")

# Evolução do fitness
gens = list(range(GENERATIONS))
plt.figure()
plt.plot(gens, avg_fitness_history, marker="o", label="Fitness médio")
plt.plot(gens, best_fitness_history, marker="x", linestyle="--", label="Melhor fitness")
plt.xlabel("Geração")
plt.ylabel("Fitness")
plt.title("Evolução do fitness ao longo das gerações")
plt.legend()
plt.tight_layout()
plt.show()