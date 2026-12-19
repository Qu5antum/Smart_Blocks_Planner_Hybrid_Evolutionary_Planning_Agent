# Smart Blocks Planner

Smart Blocks Planner, **Blocks World** problemi üzerinde otomatik planlama yöntemlerini inceleyen bir Python projesidir. Projenin amacı, blokların başlangıç konfigürasyonundan hedef konfigürasyonuna ulaşmasını sağlayan geçerli bir eylem planı üretmek ve farklı planlama yaklaşımlarını karşılaştırmaktır.

Projede üç planlama yaklaşımı hedeflenmektedir:

- **BFS:** Eşit maliyetli eylemler için en kısa çözümü arayan klasik durum-uzayı araması.
- **Genetik Algoritma (GA):** Eylemleri kısıtlamasız şekilde deneyen, geçersiz eylemleri kaydeden ve cezalandıran yöntem.
- **Hibrit GA:** Genetik algoritmayı sembolik eylem doğrulamasıyla birleştiren yöntem. Her adımda yalnızca mevcut durumda geçerli eylemler arasından seçim yapar.

## Proje Durumu

Member 1'in çevre ve sembolik model sorumluluğu için **1–5. etaplar tamamlanmıştır**. Böylece Member 2 ve Member 3, ortak State, Action ve simülasyon arayüzlerini kullanabilir.

### Etap 1 — Ortak sözleşmenin tanımlanması: Tamamlandı

Takımın kullanacağı ortak arayüzler belirlenmiştir:

- `State` — blokların desteklerini tutan durum nesnesi;
- `Action` — `PICKUP`, `PUTDOWN`, `STACK` ve `UNSTACK` eylemleri;
- `State.key()` — BFS için kararlı ve hash edilebilir durum anahtarı;
- `get_legal_actions()` — deterministik geçerli eylem üretimi;
- `State.is_goal()` — tam hedef konfigürasyonu kontrolü;
- `InvalidStateError` ve `InvalidActionError` — geçersiz durum ve eylem hataları.

### Etap 2 — State ve durum doğrulama: Tamamlandı

`environment/state.py` dosyasında `State` sınıfı uygulanmıştır.

Tamamlanan özellikler:

- Her blok için destek bilgisinin tutulması.
- `TABLE` ve `HAND` özel desteklerinin kullanılması.
- State nesnesinin bağımsız kopyalanması (`copy()`).
- Arama algoritmaları için kararlı durum anahtarı (`key()`).
- Tam hedef konfigürasyonlarının karşılaştırılması (`is_goal()`).
- Blok desteğinin sorgulanması (`support_of()`).
- Açık blok kontrolü (`is_clear()`).
- Robotun tuttuğu bloğun bulunması (`held_block()`).
- Elin boş olup olmadığının kontrolü (`hand_empty()`).
- State üzerinden geçerli eylemlerin alınması (`get_legal_actions()`).
- Geçersiz durumların oluşturulma sırasında reddedilmesi.

State doğrulaması aşağıdaki kuralları kontrol eder:

- Bir blok kendisini destekleyemez.
- Bilinmeyen bir destek kullanılamaz.
- Bir destek üzerinde birden fazla doğrudan blok bulunamaz.
- Döngüsel blok ilişkileri oluşturulamaz.
- Robot aynı anda birden fazla blok tutamaz.
- Elde tutulan bir blok başka bir bloğu destekleyemez.

### Etap 3 — Action ve sembolik eylem modeli: Tamamlandı

`environment/actions.py` dosyasında dört temel Blocks World eylemi uygulanmıştır:

- `PICKUP(A)` — Masadaki açık bir bloğu ele alma.
- `PUTDOWN(A)` — Elde tutulan bloğu masaya bırakma.
- `STACK(A, B)` — Elde tutulan A bloğunu açık B bloğunun üzerine koyma.
- `UNSTACK(A, B)` — Açık A bloğunu B bloğundan ayırıp ele alma.

Tamamlanan özellikler:

- Değiştirilemez `Action` sınıfı.
- Eylem ön koşullarının kontrolü (`is_legal()`).
- Eylemlerin atomik olarak uygulanması (`apply_action()`).
- Geçersiz eylemler için `InvalidActionError` istisnası.
- Eylem uygulamasında orijinal State nesnesinin değiştirilmemesi.

### Etap 4 — Geçerli eylemlerin üretilmesi: Tamamlandı

`get_legal_actions(state)` ve `state.get_legal_actions()` uygulanmıştır.

Üretim kuralları:

1. `PICKUP`
2. `PUTDOWN`
3. `STACK`
4. `UNSTACK`

Her grup içinde bloklar ve hedefler alfabetik olarak sıralanır. Fonksiyon yalnızca mevcut durumda gerçekten yasal olan eylemleri döndürür; sonuçlarda tekrar bulunmaz.

Bu deterministik sıra:

- BFS sonuçlarının tekrarlanabilir olmasını;
- Hibrit GA genlerinin kararlı indekslerle eylem seçmesini;
- deneylerin ve testlerin sözlük sırasından bağımsız olmasını sağlar.

### Etap 5 — Simülatör: Tamamlandı

`environment/simulator.py` dosyasında ortak sembolik kuralları kullanan simülatör uygulanmıştır.

Ana arayüz:

```python
@dataclass
class SimulationResult:
    final_state: State
    executed_actions: list[Action]
    invalid_actions: list[Action]
    success: bool
```

```python
def simulate(
    initial_state: State,
    actions: Sequence[Action],
    goal_state: State | None = None,
    *,
    strict: bool = True,
) -> SimulationResult:
    ...
```

Simülatörün özellikleri:

- Başlangıç State nesnesinin kopyası üzerinde çalışır.
- Eylem kurallarını yeniden yazmaz; ortak `is_legal()` ve `apply_action()` fonksiyonlarını kullanır.
- `strict=True` modunda ilk geçersiz eylemde `InvalidActionError` oluşturur.
- `strict=False` modunda geçersiz eylemleri `invalid_actions` listesine ekler, State'i değiştirmez ve çalışmaya devam eder.
- Geçerli eylemleri `executed_actions` listesinde tutar.
- Hedef verilmişse son durumun hedefle tam eşleşmesini kontrol eder.
- Hedef verilmemişse, hiçbir geçersiz eylem bulunmadığında `success=True` döndürür.

`strict=True` BFS ve Hibrit Planner için, `strict=False` ise kısıtlamasız GA kromozomlarının değerlendirilmesi için kullanılabilir.

## Kullanım örneği

```python
from environment import Action, State, apply_action, simulate

initial = State({
    "A": "TABLE",
    "B": "TABLE",
})

goal = State({
    "A": "B",
    "B": "TABLE",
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

Kısıtlamasız GA değerlendirmesi için:

```python
result = simulate(initial, candidate_actions, goal, strict=False)
print(result.invalid_actions)
```

## Testler

Test dosyaları:

- `tests/test_state.py`
- `tests/test_actions.py`
- `tests/test_simulator.py`

Testlerde şu konular kontrol edilmektedir:

- State doğrulama ve geçersiz yapıların reddedilmesi.
- Blok ilişkileri, açık blok ve robot eli kontrolleri.
- Dört eylemin geçerli ve geçersiz durumları.
- Atomik State geçişleri ve orijinal State'in korunması.
- Deterministik ve tekrarsız geçerli eylem üretimi.
- Hedef kontrolü.
- Simülatörün katı çalışma modu.
- Simülatörün değerlendirme modu ve geçersiz eylem takibi.

Testleri çalıştırmak için:

```bash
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
├── tests/
│   ├── test_state.py
│   ├── test_actions.py
│   └── test_simulator.py
├── docs/
│   ├── PLAN.en.md
│   └── IMPLEMENTATION.en.md
├── requirements.txt
└── README.md
```

## Sonraki aşamalar

Member 1'in çevre temeli tamamlandıktan sonra ekip şu çalışmalara geçebilir:

1. BFS planlayıcısının uygulanması.
2. Kromozom ve popülasyon yapılarının oluşturulması.
3. Kısıtlamasız Genetik Algoritmanın uygulanması.
4. Hibrit Genetik Planlayıcının uygulanması.
5. Deney senaryoları ve performans ölçümlerinin hazırlanması.
6. Streamlit dashboard arayüzünün geliştirilmesi.
7. Tüm planlayıcıların ortak çevre ile entegre edilmesi.

## Teknolojiler

- Python 3.11+
- Pytest
- NumPy
- Matplotlib
- Streamlit

Ayrıntılı teknik plan için `docs/PLAN.en.md`, modül tasarımı ve veri sözleşmeleri için `docs/IMPLEMENTATION.en.md` dosyaları incelenebilir.
