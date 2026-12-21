# Smart Blocks Planner

Smart Blocks Planner, **Blocks World** problemi üzerinde otomatik planlama yöntemlerini inceleyen bir Python projesidir. Projenin amacı, blokların başlangıç konfigürasyonundan hedef konfigürasyonuna ulaşmasını sağlayan geçerli bir eylem planı üretmek ve farklı planlama yaklaşımlarını karşılaştırmaktır.

Projede üç planlama yaklaşımı hedeflenmektedir:

- **BFS:** Eşit maliyetli eylemler için en kısa çözümü arayan klasik durum-uzayı araması.
- **Kısıtlamasız Genetik Algoritma (GA):** Eylemleri önceden filtrelemeden deneyen; geçersiz eylemleri kaydeden, durumu değiştirmeyen ve fitness cezası uygulayan yöntem.
- **Hibrit GA:** Genetik algoritmayı sembolik eylem doğrulamasıyla birleştiren yöntem. Her adımda yalnızca mevcut durumda geçerli eylemler arasından seçim yapar.

## Proje durumu

### Tamamlanan etaplar

#### Member 1 — Çevre ve sembolik model

Member 1'in sorumluluğundaki Blocks World çevresi tamamlanmıştır:

- `State` sınıfı ve durum doğrulama kuralları;
- `TABLE` ve `HAND` destekleri;
- kararlı durum anahtarı (`State.key()`);
- tam hedef kontrolü (`State.is_goal()`);
- açık blok ve robot eli sorguları;
- `PICKUP`, `PUTDOWN`, `STACK` ve `UNSTACK` eylemleri;
- atomik eylem uygulama;
- geçerli eylemlerin deterministik üretilmesi;
- `InvalidStateError` ve `InvalidActionError` istisnaları;
- katı ve değerlendirme modlarını destekleyen simülatör.

#### Member 2 — Genetik Algoritma

Member 2 — **Raniya Ömeroğlu** — için planlanan ana geliştirme etapları tamamlanmıştır.

Tamamlanan modüller:

- `Chromosome` sınıfı ve gen doğrulama;
- tekrarlanabilir rastgele kromozom üretimi;
- `Population` sınıfı;
- popülasyon değerlendirme ve fitness saklama;
- fitness'a göre sıralama;
- elit kromozomların kopyalanması;
- tournament selection;
- single-point crossover;
- mutation;
- kromozom fitness değerlendirmesi;
- hedef ilerlemesi ve geçersiz eylem cezası;
- kısıtlamasız `GeneticPlanner`;
- nesiller boyunca fitness geçmişi;
- random seed ve deney parametrelerinin kaydedilmesi;
- ortak `PlanningResult` veri yapısı.

Kullanılan fitness formülü:

```text
Fitness =
    1000 * GoalReached
    + 20 * GoalProgress
    - 2 * PlanLength
    - 5 * InvalidActions
```

Kısıtlamasız GA değerlendirmesinde geçersiz bir eylem:

- `invalid_actions` listesine eklenir;
- mevcut durumu değiştirmez;
- kromozom değerlendirmesini durdurmaz;
- fitness hesabında cezalandırılır.

### Henüz tamamlanmamış etaplar

Aşağıdaki çalışmalar projenin sonraki entegrasyon etaplarıdır:

- BFS planlayıcısı;
- Hibrit Evolutionary-Symbolic Planner;
- benchmark senaryoları ve metrik toplama;
- Streamlit dashboard ve 2D görselleştirme;
- üç planlayıcının karşılaştırmalı deneyleri;
- son entegrasyon ve final raporu.

GA modülleri, mevcut ortak `environment` sözleşmesini kullanacak şekilde hazırlanmıştır. BFS ve Hibrit Planner da aynı `State`, `Action`, `simulate` ve `PlanningResult` sözleşmelerini kullanmalıdır.

## Kullanım örneği

### Ortam ve simülatör

```python
from environment import Action, State, simulate

initial = State({
    "A": State.TABLE,
    "B": State.TABLE,
})

goal = State({
    "A": "B",
    "B": State.TABLE,
})

actions = [
    Action("PICKUP", "A"),
    Action("STACK", "A", "B"),
]

result = simulate(initial, actions, goal)

print(result.success)          # True
print(result.final_state.key())
# (('A', 'B'), ('B', 'TABLE'))
```

### Kısıtlamasız Genetic Planner

```python
from environment import State
from planners import GeneticPlanner

initial = State({
    "A": State.TABLE,
    "B": State.TABLE,
})

goal = State({
    "A": "B",
    "B": State.TABLE,
})

planner = GeneticPlanner(
    population_size=100,
    max_generations=200,
    chromosome_length=20,
    mutation_rate=0.10,
    crossover_rate=0.80,
    elitism=2,
    tournament_size=3,
    seed=42,
)

result = planner.solve(initial, goal)

print(result.success)
print(result.plan)
print(result.fitness_history)
print(result.explored_states)
```

Bir GA çalışması başarıya ulaşamazsa `result.success` değeri `False` olur. Genetik algoritmanın BFS gibi optimal çözüm garantisi yoktur.

## Ortak planlayıcı sonucu

Tüm planlayıcılar aşağıdaki temel sonucu döndürmelidir:

```python
@dataclass
class PlanningResult:
    success: bool
    plan: list[Action]
    execution_time: float
    explored_states: int
    fitness_history: list[float]
```

GA için ek olarak random seed ve kullanılan parametreler de sonuçta saklanır.

## Testler

Mevcut test dosyaları:

```text
tests/
├── test_state.py
├── test_actions.py
├── test_simulator.py
├── test_chromosome.py
├── test_population.py
├── test_fitness.py
├── test_selection.py
├── test_crossover.py
├── test_mutation.py
└── test_genetic.py
```

Test kapsamı:

- State doğrulama ve geçersiz yapıların reddedilmesi;
- blok ilişkileri, açık blok ve robot eli kontrolleri;
- dört temel eylemin geçerli ve geçersiz durumları;
- atomik State geçişleri ve orijinal State'in korunması;
- deterministik ve tekrarsız geçerli eylem üretimi;
- simülatörün katı ve değerlendirme modları;
- kromozom üretimi ve bağımsız kopyalama;
- popülasyon oluşturma, değerlendirme ve elitism;
- fitness, hedef ilerlemesi ve geçersiz eylem cezası;
- tournament selection;
- crossover ve mutation operatörleri;
- kısıtlamasız Genetic Planner sonucu ve giriş durumlarının korunması.

Testleri çalıştırmak için:

```powershell
python -m pytest -q
```

## Proje yapısı

```text
Smart_blocks_planner/
├── environment/
│   ├── __init__.py
│   ├── state.py
│   ├── actions.py
│   ├── simulator.py
│   └── README.md
├── evolution/
│   ├── __init__.py
│   ├── chromosome.py
│   ├── population.py
│   ├── fitness.py
│   ├── selection.py
│   ├── crossover.py
│   └── mutation.py
├── planners/
│   ├── __init__.py
│   ├── result.py
│   └── genetic_planner.py
├── tests/
│   ├── test_state.py
│   ├── test_actions.py
│   ├── test_simulator.py
│   ├── test_chromosome.py
│   ├── test_population.py
│   ├── test_fitness.py
│   ├── test_selection.py
│   ├── test_crossover.py
│   ├── test_mutation.py
│   └── test_genetic.py
├── docs/
│   ├── PLAN.en.md
│   ├── IMPLEMENTATION.en.md
│   └── CONTRACT.en.md
├── requirements.txt
├── MEMBER1.md
├── MEMBER2.md
└── README.md
```

## Sonraki adımlar

1. Member 3 tarafından BFS planlayıcısının uygulanması.
2. Member 3 tarafından Hibrit GA'nın uygulanması.
3. Ortak `PlanningResult` sözleşmesiyle tüm planlayıcıların birleştirilmesi.
4. Member 4 tarafından benchmark ve performans metriklerinin eklenmesi.
5. Streamlit dashboard ve 2D blok görselleştirmesinin hazırlanması.
6. En az üç senaryoda BFS, GA ve Hibrit GA karşılaştırması.
7. Farklı random seed değerleriyle tekrarlanabilir deneyler.
8. Tüm testlerin çalıştırılması, entegrasyon hatalarının giderilmesi ve final raporunun hazırlanması.

## Teknolojiler

- Python 3.11+
- Pytest
- NumPy
- Matplotlib
- Streamlit
- Git ve GitHub

Ayrıntılı teknik plan için `docs/PLAN.en.md`, modül tasarımı için `docs/IMPLEMENTATION.en.md` ve entegrasyon sözleşmesi için `docs/CONTRACT.en.md` dosyaları incelenebilir.
