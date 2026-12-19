# Smart Blocks Planner

Smart Blocks Planner, **Blocks World** problemi üzerinde otomatik planlama yöntemlerini inceleyen bir Python projesidir. Projenin amacı, blokların başlangıç konfigürasyonundan hedef konfigürasyonuna ulaşmasını sağlayan geçerli bir eylem planı üretmek ve farklı planlama yaklaşımlarını karşılaştırmaktır.

Projede üç planlama yaklaşımı hedeflenmektedir:

- **BFS:** Eşit maliyetli eylemler için optimal çözüm üreten klasik arama yöntemi.
- **Genetik Algoritma (GA):** Eylemleri kısıtlamasız şekilde deneyen ve geçersiz eylemleri cezalandıran yöntem.
- **Hibrit GA:** Genetik algoritmayı sembolik eylem doğrulamasıyla birleştiren yöntem. Yalnızca mevcut durumda geçerli olan eylemleri seçer.

## Proje Durumu

Şu anda çevre ve sembolik planlama modelinin ilk iki uygulama aşaması tamamlanmıştır.

### Etap 1 — State: Tamamlandı

`environment/state.py` dosyasında `State` sınıfı uygulanmıştır.

Tamamlanan özellikler:

- Her blok için destek bilgisinin tutulması.
- `TABLE` ve `HAND` özel desteklerinin kullanılması.
- State nesnesinin bağımsız kopyalanması (`copy()`).
- Arama algoritmaları için kararlı ve sıralı durum anahtarı (`key()`).
- İki durumun karşılaştırılması ve hedef kontrolü (`is_goal()`).
- Blok desteğinin sorgulanması (`support_of()`).
- Bir bloğun açık olup olmadığının kontrolü (`is_clear()`).
- Robotun tuttuğu bloğun bulunması (`held_block()`).
- Elin boş olup olmadığının kontrolü (`hand_empty()`).
- Geçersiz durumların reddedilmesi.

State doğrulaması aşağıdaki kuralları kontrol eder:

- Bir blok kendisini destekleyemez.
- Bilinmeyen bir destek kullanılamaz.
- Bir destek üzerinde birden fazla doğrudan blok bulunamaz.
- Döngüsel blok ilişkileri oluşturulamaz.
- Robot aynı anda birden fazla blok tutamaz.
- Elde tutulan bir blok başka bir bloğu destekleyemez.

### Etap 2 — Action: Tamamlandı

`environment/actions.py` dosyasında sembolik eylem modeli uygulanmıştır.

Tamamlanan özellikler:

- `Action` sınıfı.
- Eylem ön koşullarının kontrolü (`is_legal()`).
- Eylemlerin atomik olarak uygulanması (`apply_action()`).
- Geçersiz eylemler için `InvalidActionError` istisnası.
- Mevcut duruma göre tüm geçerli eylemlerin üretilmesi (`get_legal_actions()`).
- Tekrarlanabilir sonuçlar için deterministik eylem sıralaması.
- Eylem uygulamasında orijinal State nesnesinin değiştirilmemesi.

Desteklenen dört temel eylem:

- `PICKUP(A)` — Masadaki açık bir bloğu ele alma.
- `PUTDOWN(A)` — Elde tutulan bloğu masaya bırakma.
- `STACK(A, B)` — Elde tutulan A bloğunu B bloğunun üzerine koyma.
- `UNSTACK(A, B)` — Açık olan A bloğunu B bloğundan ayırma.

## Testler

State testleri `tests/test_state.py` dosyasında bulunmaktadır. Eylem testleri ise `tests/test_actions.py` dosyasına eklenmiştir.

Testlerde şu durumlar kontrol edilmektedir:

- Her dört eylemin geçerli durumda uygulanması.
- Her dört eylemin geçersiz ön koşullarda reddedilmesi.
- Geçersiz eylemlerin orijinal durumu değiştirmemesi.
- `STACK` işleminin yalnızca açık hedef bloklara uygulanabilmesi.
- Robot eli doluyken yeni bir blok alınamaması.
- Eylem listesinin deterministik ve tekrarlanabilir olması.
- Bilinmeyen bloklarla oluşturulan eylemlerin reddedilmesi.

Testleri çalıştırmak için:

```bash
python -m pytest -q
```

## Proje Yapısı

```text
Smart_blocks_planner/
├── environment/
│   ├── __init__.py
│   ├── state.py
│   ├── actions.py
│   └── README.md
├── tests/
│   ├── test_state.py
│   └── test_actions.py
├── docs/
│   ├── PLAN.en.md
│   └── IMPLEMENTATION.en.md
├── requirements.txt
└── README.md
```

## Kullanım Örneği

```python
from environment import Action, State, apply_action

state = State({
    "A": "TABLE",
    "B": "TABLE",
})

state = apply_action(state, Action("PICKUP", "A"))
state = apply_action(state, Action("STACK", "A", "B"))

print(state.blocks)
# {'A': 'B', 'B': 'TABLE'}
```

## Sıradaki Aşamalar

Çevre ve eylem modeli tamamlandıktan sonra aşağıdaki modüller geliştirilecektir:

1. BFS planlayıcısının uygulanması.
2. Kromozom ve popülasyon yapılarının oluşturulması.
3. Kısıtlamasız Genetik Algoritmanın uygulanması.
4. Hibrit Genetik Planlayıcının uygulanması.
5. Deney senaryoları ve performans ölçümlerinin hazırlanması.
6. Streamlit tabanlı dashboard arayüzünün geliştirilmesi.
7. Tüm planlayıcıların aynı State ve Action arayüzleriyle entegre edilmesi.

## Teknolojiler

- Python 3.11+
- Pytest
- NumPy
- Matplotlib
- Streamlit

Projenin ayrıntılı teknik planı için `docs/PLAN.en.md`, modül tasarımı için `docs/IMPLEMENTATION.en.md` dosyaları incelenebilir.
