import math
import random
from collections import deque
VILLES = [("Tlemcen", -118, 3880),("Oran", -60, 3970),("Sidi Bel Abbès", -58, 3915),("Mostaganem", 5, 3998),("Mascara", 12, 3938),("Chlef", 120, 4022),("Blida", 252, 4057),
("Médéa", 247, 4033),("Algiers", 273, 4087),("Tizi Ouzou", 365, 4082),("Béjaïa", 457, 4086),("Jijel", 516, 4094),("Bordj Bou Arréridj", 427, 4014),("Sétif", 488, 4035),
("Constantine", 595, 4044),("Skikda", 618, 4099),("Annaba", 697, 4102),("Batna", 553, 3957),("Biskra", 515, 3878),("El Oued", 617, 3711)]
NOMS = [w[0] for w in VILLES]
COORDS = [(w[1], w[2]) for w in VILLES]
N = len(NOMS)
D = [[math.dist(COORDS[i], COORDS[j]) for j in range(N)] for i in range(N)]
DEPART = NOMS.index("Algiers")
AUTRES = [i for i in range(N) if i != DEPART]   
def cout(sol):
    total = D[DEPART][sol[0]] + D[sol[-1]][DEPART]
    for k in range(len(sol) - 1):
        total += D[sol[k]][sol[k + 1]]
    return total
def solution_aleatoire():
    s = AUTRES[:]
    random.shuffle(s)
    return s
def voisin(sol, i, j):
    return sol[:i] + sol[i:j + 1][::-1] + sol[j + 1:]
MOUVEMENTS = [(i, j) for i in range(len(AUTRES) - 1) for j in range(i + 1, len(AUTRES))]
def tous_les_voisins(sol):
    return [voisin(sol, i, j) for i, j in MOUVEMENTS]

def hill_climbing(n_restarts=3):
    meilleure, c_best = None, float("inf")
    for _ in range(n_restarts):
        s = solution_aleatoire()
        c = cout(s)      
        while True:
            n_prime = min(tous_les_voisins(s), key=cout)
            c_prime = cout(n_prime)
            if c_prime >= c:                 # aucun voisin meilleur : optimum local
                break
            s, c = n_prime, c_prime          
        if c < c_best:
            meilleure, c_best = s, c
    return meilleure, c_best

def recuit_simule(T0=500, T_fin=0.01, n_etapes=30000):
    # schéma de températures décroissant : T[t] = T0 * alpha^t
    alpha = (T_fin / T0) ** (1 / n_etapes)
    schema = [T0 * alpha ** t for t in range(n_etapes)]
    n = solution_aleatoire()
    c = cout(n)
    meilleure, c_best = n[:], c
    for T in schema:
        i, j = random.choice(MOUVEMENTS)           # n' = successeur de n choisi au hasard
        n_prime = voisin(n, i, j)
        c_prime = cout(n_prime)
        dE = c - c_prime                            
        if dE > 0 or math.exp(-abs(dE) / T) >= random.random():
            n, c = n_prime, c_prime
            if c < c_best:
                meilleure, c_best = n[:], c
    return meilleure, c_best

def tabu_search(n_iter=500, k=50):#we take the solution that all it s 50 neighbors were best solutions
    s = solution_aleatoire()
    c = cout(s)
    meilleure, c_best = s[:], c
    tabou = deque([tuple(s)], maxlen=k)             # garde seulement les k dernières
    for _ in range(n_iter):
        candidats = [v for v in tous_les_voisins(s) if tuple(v) not in tabou]
        if not candidats:
            break
        s = min(candidats, key=cout)                # meilleur voisin non tabou, même s'il est pire
        c = cout(s)
        tabou.append(tuple(s))
        if c < c_best:
            meilleure, c_best = s[:], c     
    return meilleure, c_best

def croisement_ox(p1, p2):
    m = len(p1)
    a, b = sorted(random.sample(range(m), 2))
    enfant = [None] * m
    enfant[a:b + 1] = p1[a:b + 1]
    reste = [v for v in p2 if v not in enfant[a:b + 1]]
    k = 0
    for idx in range(m):
        if enfant[idx] is None:
            enfant[idx] = reste[k]
            k += 1
    return enfant

def mutation(sol):
    i, j = sorted(random.sample(range(len(sol)), 2))
    nsol = sol[:]
    nsol[i], nsol[j] = nsol[j], nsol[i]                
    return nsol

def algo_genetique(taille_pop=200, max_gen=1000, p_croisement=0.9, p_mutation=0.2, taille_tournoi=5):
    pop = [solution_aleatoire() for _ in range(taille_pop)]      # 1. initialisation
    meilleure, c_best = None, float("inf")
    
    for _ in range(max_gen):
        couts = [cout(s) for s in pop]                           # 2. calculate the total distance of every solution
        i_best = couts.index(min(couts)) # find the index of the solution with the smallest distance
        if couts[i_best] < c_best:
            meilleure, c_best = pop[i_best][:], couts[i_best]

        def selection():                                         # 3. sélection (tournoi) it can read the variables of the outer function
            idx = random.sample(range(taille_pop), taille_tournoi)
            return pop[min(idx, key=lambda i: couts[i])]

        nouvelle = []
        while len(nouvelle) < taille_pop:                        # 4. reproduction
            p1, p2 = selection(), selection()
            enfant = croisement_ox(p1, p2) if random.random() < p_croisement else p1[:]
            if random.random() < p_mutation:
                enfant = mutation(enfant)
            nouvelle.append(enfant)
        pop = nouvelle                                           # remplacement
    return meilleure, c_best

def trajet_texte(sol):
    return " -> ".join(NOMS[i] for i in [DEPART] + sol + [DEPART])
def main():
    methodes = [
        ("Hill climbing", hill_climbing),
        ("Recuit simulé", recuit_simule),
        ("Tabu search", tabu_search),
        ("Algorithme génétique", algo_genetique),]
    resultats = {}
    for nom, f in methodes:
        sol, c = f()
        resultats[nom] = (sol, c)
        print(f"\n=== {nom} ===\nDistance : {c:.1f} km\n{trajet_texte(sol)}")
    print("\n=== Classement ===")
    for nom, (_, c) in sorted(resultats.items(), key=lambda kv: kv[1][1]):
        print(f"{nom:<22} {c:8.1f} km")
main()