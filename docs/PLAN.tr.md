# PLAN.md — Smart Blocks Planner

# Geliştirme Yol Haritası ve Uygulama Planı

**Proje:** Smart Blocks Planner — Hibrit Evrimsel Planlama Ajanı  
**Ders:** Evolutionary Automated Planning  
**Teorik Temel:** AIMA, 4. ve 11. Bölümler  
**Takım Üye Sayısı:** 4  
**Programlama Dili:** Python 3.11+  
**Görselleştirme:** Streamlit + Matplotlib

---

# 1. Projenin Amacı

Başlangıçtaki blok düzenini hedeflenen blok düzenine dönüştürecek bir eylem dizisi bulan akıllı bir planlama ajanı geliştirmek.

Proje iki yaklaşımı bir araya getirmektedir:

- **Evolutionary Planning:** Genetic Algorithm kullanarak etkili eylem dizilerini arar ve geliştirir.
- **Symbolic Planning:** Geçerli eylemleri, bu eylemlerin ön koşullarını ve sonuçlarını tanımlar. Durum geçişlerini doğrular.

Projede üç farklı planlama algoritması geliştirilecek ve karşılaştırılacaktır:

1. Classical BFS Planner.
2. Unconstrained Genetic Planner.
3. Hybrid Evolutionary-Symbolic Planner.

Nihai uygulama, kullanıcıların blok düzenlerini oluşturabileceği, algoritmaları çalıştırabileceği, planlama sürecini izleyebileceği ve sonuçları karşılaştırabileceği etkileşimli bir 2D dashboard içerecektir.

## Temel Araştırma Sorusu

Genetic Algorithm ile sembolik eylem doğrulamasının birleştirilmesi, sembolik kısıtlamalar olmadan çalışan evrimsel aramaya kıyasla daha iyi planlama sonuçları sağlayabilir mi?

---

# 2. Projenin Kapsamı

## 2.1. Gerçekleştirilecek Özellikler

| Özellik | Öncelik | Mevcut durum |
|---|---|---|
| Blocks World ortamı | Zorunlu | Tamamlandı |
| State representation | Zorunlu | Tamamlandı |
| Dört temel eylem | Zorunlu | Tamamlandı |
| Preconditions ve effects | Zorunlu | Tamamlandı |
| Legal action validation | Zorunlu | Tamamlandı |
| Classical BFS Planner | Zorunlu | Beklemede |
| Unconstrained Genetic Algorithm | Zorunlu | Beklemede |
| Hybrid Genetic Algorithm | Zorunlu | Beklemede |
| Fitness evaluation | Zorunlu | Beklemede |
| 2D blok görselleştirme | Zorunlu | Beklemede |
| Etkileşimli Streamlit dashboard | Zorunlu | Beklemede |
| Performans karşılaştırması | Zorunlu | Beklemede |
| Otomatik testler | Zorunlu | Environment testleri tamamlandı; planner testleri beklemede |

## 2.2. Proje Kapsamı Dışındaki Özellikler

Gereksiz karmaşıklığı önlemek için ilk sürümde aşağıdaki özellikler geliştirilmeyecektir:

- 3D grafikler.
- Neural Networks.
- Reinforcement Learning.
- Harici AI API'leri.
- Birden fazla robot.
- Gerçek robot simülasyonu.
- Dağıtık hesaplama.

Proje, evrimsel ve sembolik otomatik planlamaya odaklanacaktır.

---

# 3. Teknoloji Yığını

| Teknoloji | Kullanım Amacı |
|---|---|
| Python | Ana programlama dili |
| NumPy | Sayısal işlemler |
| Matplotlib | 2D blok çizimi ve grafikler |
| Streamlit | Etkileşimli web dashboard |
| Pytest | Birim ve entegrasyon testleri |
| Git ve GitHub | Sürüm kontrolü ve takım çalışması |

## Kurulum

Sanal ortam oluşturun:

```bash
python -m venv venv
```

Windows üzerinde etkinleştirin:

```powershell
venv\Scripts\activate
```

Gerekli paketleri yükleyin:

```bash
pip install numpy matplotlib streamlit pytest
```

`requirements.txt` dosyasını oluşturun:

```text
numpy
matplotlib
streamlit
pytest
```

Uygulamayı çalıştırın:

```bash
streamlit run app.py
```

Testleri çalıştırın:

```bash
pytest
```

---

# 4. Environment Tasarımı

Environment, hareket ettirilebilen ve üst üste yerleştirilebilen bloklardan oluşan dünyayı temsil eder.

İlk aşamada 3–5 blok desteklenecektir.

## 4.1. Block Representation

Her blok benzersiz bir tanımlayıcıya sahip olacaktır:

```python
blocks = ["A", "B", "C"]
```

Bir state, her bloğun hangi blok veya yüzey tarafından desteklendiğini tanımlayacaktır.

Örnek:

```python
state = {
    "A": "TABLE",
    "B": "TABLE",
    "C": "TABLE"
}
```

Bu örnekte bütün bloklar masanın üzerindedir.

Başka bir örnek:

```python
state = {
    "A": "B",
    "B": "TABLE",
    "C": "TABLE"
}
```

Bu düzen şu şekildedir:

```text
    [A]       [C]
    [B]
-------------------
       TABLE
```

İki özel değer kullanılacaktır:

- `TABLE` — Blok masanın üzerindedir.
- `HAND` — Robot şu anda bloğu tutmaktadır.

Robot aynı anda yalnızca bir blok tutabilir.

`CLEAR(block)` ve `HAND_EMPTY` özellikleri ayrıca saklanmak yerine mevcut state üzerinden hesaplanacaktır.

## 4.2. State Validation

Her state aşağıdaki kurallara uymalıdır:

1. Her blok tam olarak bir destek noktasına sahip olmalıdır.
2. Bir blok kendisini destekleyemez.
3. Bir blok birden fazla bloğu doğrudan destekleyemez.
4. Dairesel blok ilişkileri bulunamaz.
5. En fazla bir blok robot tarafından tutulabilir.
6. Tutulan bir blok başka bir bloğu destekleyemez.

Bu kurallar, imkânsız ortam durumlarının oluşmasını engeller.

## 4.3. Initial State ve Goal State

Kullanıcılar aşağıdakileri tanımlayabilmelidir:

- Başlangıç düzeni.
- Hedef düzen.

Örnek:

Initial State:

```text
    [A]       [B]       [C]
-----------------------------
            TABLE
```

Goal State:

```text
             [A]
             [B]
             [C]
-----------------------------
            TABLE
```

Planner, başlangıç durumunu hedef duruma dönüştüren geçerli bir eylem dizisi bulmalıdır.

İlk uygulamada her bloğun hangi blok veya yüzey üzerinde bulunması gerektiğinin tanımlandığı tam hedef konfigürasyonları kullanılacaktır.

---

# 5. Symbolic Action Model

Symbolic Model, ajan tarafından hangi eylemlerin gerçekleştirilebileceğini belirlemekten sorumludur.

Dört temel eylem uygulanacaktır.

## 5.1. PICKUP(A)

Bir bloğu masadan kaldırır.

Ön koşullar:

- A masanın üzerinde olmalıdır.
- A boşta olmalıdır (üzerinde başka blok bulunmamalıdır).
- Robotun eli boş olmalıdır.

Etkiler:

- ON(A, TABLE) ilişkisi kaldırılır.
- A, HAND durumuna geçirilir.

## 5.2. PUTDOWN(A)

Tutulan bir bloğu masaya bırakır.

Ön koşullar:

- Robot A bloğunu tutuyor olmalıdır.

Etkiler:

- A, TABLE üzerine yerleştirilir.
- Robotun eli boşalır.

## 5.3. STACK(A, B)

A bloğunu B bloğunun üzerine yerleştirir.

Ön koşullar:

- Robot A bloğunu tutuyor olmalıdır.
- B bloğu boşta olmalıdır.
- A ve B farklı bloklar olmalıdır.

Etkiler:

- A, B üzerine yerleştirilir.
- Robotun eli boşalır.

## 5.4. UNSTACK(A, B)

A bloğunu B bloğunun üzerinden kaldırır.

Ön koşullar:

- A, B bloğunun üzerinde olmalıdır.
- A bloğu boşta olmalıdır.
- Robotun eli boş olmalıdır.

Etkiler:

- A, HAND durumuna geçirilir.
- B bloğu boşta hale gelir.

## 5.5. Uygulama Gereksinimleri

Dosya: `environment/actions.py`

Aşağıdaki sınıf uygulanmalıdır:

```python
class Action:
    name: str
    block: str
    target: str | None
```

Eylemlerin yasallığını kontrol etmek için:

```python
is_legal(state, action) -> bool
```

Eylemi gerçekleştirmek için:

```python
apply_action(state, action) -> State
```

Geçersiz bir eylem orijinal state üzerinde herhangi bir değişiklik yapmamalıdır.

Örneğin, `apply_action` geçersiz bir eylemle karşılaştığında `InvalidActionError` hatası oluşturmalıdır.

Yasal eylemleri oluşturmak için:

```python
get_legal_actions(state) -> list[Action]
```

Eylemler, tekrarlanabilir sonuçlar elde edebilmek için deterministik bir sıralamaya sahip olmalıdır.

---

# 6. Planning Algorithms

Proje, aynı environment yapısını kullanan üç bağımsız planner içerecektir.

Tüm planner'lar sonuçları ortak bir arayüz üzerinden döndürmelidir.

Örnek:

```python
class PlanningResult:
    success: bool
    plan: list
    execution_time: float
    explored_states: int
    fitness_history: list
```

Gerçek uygulamada Python dataclass kullanılabilir.

Bütün planner'lar aşağıdaki metodu desteklemelidir:

```python
solve(initial_state, goal_state) -> PlanningResult
```

---

# 7. Planner 1 — Classical BFS

Dosya: `planners/bfs_planner.py`

## Amaç

Geleneksel bir state-space search algoritması geliştirmek.

BFS, hedef düzene ulaşana kadar olası durumları seviye seviye araştırır.

## Uygulama Adımları

**Adım 1.** Başlangıç state'ini içeren bir queue oluşturun.

**Adım 2.** Daha önce ziyaret edilen durumları takip etmek için bir visited set oluşturun.

**Adım 3.** Queue içerisindeki sıradaki state'i alın.

**Adım 4.** Mevcut state'in hedefle eşleşip eşleşmediğini kontrol edin.

**Adım 5.** Bütün yasal eylemleri oluşturun.

**Adım 6.** Her eylemi uygulayarak yeni state'ler oluşturun.

**Adım 7.** Daha önce ziyaret edilmemiş state'leri queue'ya ekleyin.

**Adım 8.** Hedef bulunana veya keşfedilecek state kalmayana kadar devam edin.

## Önemli Gereksinimler

- Son planı yeniden oluşturmak için önceki state bilgilerini saklayın.
- Visited set için benzersiz bir state key kullanın.
- Genişletilen state sayısını kaydedin.
- Çalışma süresini ölçün.
- Çözüm bulunamazsa veya belirlenen arama sınırına ulaşılırsa başarısızlık sonucu döndürün.

BFS, geleneksel planlama yaklaşımı için temel karşılaştırma algoritması olacaktır.

Bütün eylemlerin maliyeti eşit olduğundan, sonlu ve erişilebilir state space içerisinde çözüm bulduğunda en kısa geçerli planı bulur.

---

# 8. Planner 2 — Unconstrained Genetic Algorithm

Dosya: `planners/genetic_planner.py`

## Amaç

Chromosome çalıştırılırken geçersiz eylemleri önceden filtrelemeden, evrimsel arama yoluyla bir eylem dizisi bulmak.

Bu planner, yasal eylem seçimi olmadan çalışan bir Genetic Algorithm yaklaşımının sınırlamalarını gösterecektir.

## 8.1. Chromosome Representation

Her chromosome, action ID değerlerinden oluşan bir dizidir.

Örnek:

```text
[2, 0, 5, 3, 1, 4]
```

Her tam sayı, önceden tanımlanmış bir action library içerisindeki bir eyleme karşılık gelir.

Üç blok için bu kütüphane aşağıdaki eylemlerin olası kombinasyonlarını içerir:

- PICKUP(A)
- PUTDOWN(A)
- STACK(A, B)
- UNSTACK(A, B)

STACK(A, A) gibi temel eylem yapısına aykırı kombinasyonlar kütüphaneden çıkarılır.

Ancak bir eylem, mevcut state içerisinde yine de geçersiz olabilir.

## 8.2. Population Initialization

Rastgele chromosome'lardan oluşan bir population oluşturun.

Başlangıç parametreleri:

| Parametre | Değer |
|---|---:|
| Population size | 100 |
| Maximum generations | 200 |
| Chromosome length | 20 |
| Mutation rate | 0.10 |
| Crossover rate | 0.80 |
| Elitism | 2 |
| Selection | Tournament Selection |

Bunlar başlangıç için önerilen değerlerdir; en iyi parametreler oldukları garanti edilmez.

## 8.3. Chromosome Evaluation

Her chromosome için:

1. Başlangıç state'inin bir kopyasını oluşturun.
2. Eylemleri sırayla okuyun.
3. Her eylemin geçerli olup olmadığını kontrol edin.
4. Geçerli eylemleri uygulayın.
5. Geçersiz eylemlerin sayısını hesaplayın.
6. Hedefe ne kadar yaklaşıldığını değerlendirin.
7. Hedefe ulaşılırsa değerlendirmeyi durdurun.

Geçersiz bir eylem:

- Invalid action sayacını artırır.
- Mevcut state'i değiştirmez.
- Chromosome değerlendirmesini durdurmaz.

## 8.4. Genetic Operations

Aşağıdaki işlemleri uygulayın:

- Random population generation.
- Fitness evaluation.
- Tournament selection.
- Single-point crossover.
- Random mutation.
- Elitism.

## 8.5. Stopping Conditions

Aşağıdaki koşullardan biri gerçekleştiğinde evrim süreci durdurulur:

- Geçerli bir çözüm bulunduğunda.
- Maksimum generation sayısına ulaşıldığında.
- Belirlenen çalışma süresi sınırına ulaşıldığında.

Her generation için en iyi fitness değeri kaydedilmelidir.

---

# 9. Planner 3 — Hybrid Evolutionary-Symbolic Planner

Dosya: `planners/hybrid_planner.py`

## Amaç

Genetic Algorithm ile symbolic action validation yaklaşımını birleştirerek projenin temel hibrit çözümünü geliştirmek.

Unconstrained planner'dan farklı olarak Hybrid Planner hiçbir zaman geçersiz bir eylemi gerçekleştirmemelidir.

## 9.1. Chromosome Representation

Her chromosome, eylem tercihlerini temsil eden tam sayı genlerinden oluşur.

Örnek:

```text
[2, 0, 3, 1, 2, 0]
```

Genler doğrudan belirli eylemleri temsil etmez.

Bunun yerine, mevcut durumda gerçekleştirilebilecek yasal eylemler arasından seçim yapar.

## 9.2. Decoding Process

Her gen için:

1. Mevcut state'i alın.
2. Symbolic Model üzerinden bütün yasal eylemleri isteyin.
3. Yasal eylemleri deterministik bir sırayla sıralayın.
4. Sıradaki geni okuyun.
5. Genin indeksini kullanarak bir eylem seçin:

```python
action_index = gene % len(legal_actions)
```

6. Seçilen eylemi gerçekleştirin.
7. State'i güncelleyin.
8. Sonraki gene geçin.

Hedef state'e ulaşılırsa chromosome değerlendirmesi durdurulur.

## 9.3. Genetic Operations

Hybrid Planner, Unconstrained Planner ile aynı evrimsel işlemleri kullanır:

- Population initialization.
- Tournament selection.
- Crossover.
- Mutation.
- Elitism.

Aralarındaki fark, chromosome'ların nasıl çözümlendiği (decoded) ve değerlendirildiğidir.

## 9.4. Beklenen Avantaj

Hybrid Planner, sembolik bilgiyi kullanarak imkânsız eylemler üzerinde zaman kaybedilmesini önler.

Ancak yasal eylemler her zaman hedefe götürmez.

Genetic Algorithm yine de yararlı bir eylem dizisi bulmak zorundadır.

Hybrid Planner optimal çözümü garanti etmez.

---

# 10. Fitness Function

Dosya: `evolution/fitness.py`

Fitness Function, aday planların kalitesini ölçer.

Aşağıdaki formül kullanılacaktır:

```text
Fitness =
    1000 * GoalReached
    + 20 * GoalProgress
    - 2 * PlanLength
    - 5 * InvalidActions
```

Değişkenler:

- `GoalReached`: Hedef state'e ulaşıldığında 1, aksi durumda 0.
- `GoalProgress`: Hedefteki blok ilişkilerinden mevcut durumda sağlananların sayısı.
- `PlanLength`: Gerçekleştirilen eylem sayısı.
- `InvalidActions`: Geçersiz eylem sayısı.

Hybrid Planner için `InvalidActions` her zaman sıfırdır.

Fitness Function her iki evrimsel planner tarafından ortak kullanılmalıdır.

Katsayılar, ilk deneylerden sonra ayarlanabilir.

Hedefe ulaşan bir çözüm, kısmi ilerleme sağlayan ancak hedefe ulaşmayan bir çözümden her zaman daha yüksek fitness değerine sahip olmalıdır.

---

# 11. Genetic Algorithm Modül Yapısı

Evrimsel algoritmanın bileşenleri ayrı dosyalara bölünecektir.

```text
evolution/
    chromosome.py
    population.py
    fitness.py
    selection.py
    crossover.py
    mutation.py
```

## Dosyaların Sorumlulukları

**chromosome.py**

- Genleri saklamak.
- Rastgele chromosome oluşturmak.
- Chromosome kopyalamak.

**population.py**

- Population oluşturmak.
- Chromosome'ları saklamak.
- Adayları fitness değerine göre sıralamak.

**fitness.py**

- Aday planları simüle etmek.
- Hedefe ulaşmayı değerlendirmek.
- Fitness değerlerini hesaplamak.

**selection.py**

- Tournament Selection uygulamak.

**crossover.py**

- Single-point crossover uygulamak.

**mutation.py**

- Genleri rastgele değiştirmek.

Her iki evrimsel planner da mümkün olduğunca aynı bileşenleri yeniden kullanmalıdır.

---

# 12. 2D Visualization ve Dashboard

Dosya: `visualization/dashboard.py`

Giriş noktası: `app.py`

## Amaç

Kullanıcıların problemleri yapılandırabileceği ve farklı planner'ların çalışma şeklini gözlemleyebileceği görsel bir arayüz geliştirmek.

Streamlit ve Matplotlib kullanılacaktır.

3D görselleştirme kullanılmayacaktır.

## 12.1. Dashboard Yerleşimi

Dashboard beş ana bölümden oluşacaktır.

### Bölüm 1 — Problem Configuration

Kullanıcı aşağıdakileri yapabilmelidir:

- Blok sayısını seçmek.
- Başlangıç düzenini seçmek veya yapılandırmak.
- Hedef düzeni seçmek veya yapılandırmak.
- Planlama algoritmasını seçmek.

Kullanılabilir algoritmalar:

- BFS
- Genetic Algorithm
- Hybrid Genetic Algorithm

### Bölüm 2 — Block Visualization

Üç farklı düzen gösterilecektir:

- Initial State.
- Goal State.
- Current State.

Bloklar, harfleri içeren farklı renklerdeki dikdörtgenlerle gösterilecektir.

Örnek:

```text
       INITIAL STATE

       [A]       [C]
       [B]
-----------------------
         TABLE
```

### Bölüm 3 — Evolution Information

Aşağıdaki bilgiler gösterilecektir:

- Current generation.
- Best fitness score.
- Population size.
- Successful candidates sayısı.
- Invalid actions sayısı.

### Bölüm 4 — Performance Graphs

Aşağıdaki grafikler oluşturulacaktır:

- Generation'lar boyunca fitness değişimi.
- Çalışma süresi karşılaştırması.
- Plan uzunluğu karşılaştırması.
- Goal achievement rate.

### Bölüm 5 — Plan Execution

Aşağıdaki bilgiler gösterilecektir:

- Oluşturulan eylem dizisi.
- Mevcut eylem.
- Eylem ilerleme durumu.
- Planlama sonucu.

Arayüzde aşağıdaki butonlar bulunacaktır:

- Start Planning.
- Next Step.
- Reset.
- Run Again.

## 12.2. Step-by-Step Visualization

Planner, tamamlanmış bir eylem dizisi döndürecektir.

Kullanıcı `Next Step` butonuna bastığında dashboard bu diziyi adım adım çalıştıracaktır.

Her eylemden sonra:

1. Current State güncellenecektir.
2. Bloklar yeniden çizilecektir.
3. Gerçekleştirilen eylem vurgulanacaktır.
4. İlerleme göstergesi güncellenecektir.

Bu yöntem, gereksiz animasyon karmaşıklığını önleyecektir.

## 12.3. Visual Design

Basit ve anlaşılır bir dashboard tasarımı kullanılacaktır.

Önerilen yerleşim:

```text
+-------------------------------------------------------+
|                  SMART BLOCKS PLANNER                 |
+-------------------------------------------------------+
| Algorithm: [Hybrid GA]    Blocks: [3]                 |
|                                                       |
| [START PLANNING]                                      |
+-------------------------------------------------------+
|                                                       |
| INITIAL STATE     GOAL STATE       CURRENT STATE       |
|                                                       |
|   [A]               [A]              [A]              |
|   [B]               [B]              [C]              |
|   [C]               [C]              [B]              |
| ----------------   -------------   -------------      |
|                                                       |
+-------------------------------------------------------+
|                   EVOLUTION PROCESS                   |
|                                                       |
| Generation: 45              Best Fitness: 980         |
|                                                       |
|            [Fitness Progress Graph]                    |
|                                                       |
+-------------------------------------------------------+
| Action: STACK(A, B)       [NEXT STEP] [RESET]          |
+-------------------------------------------------------+
```

Bu şema planlanan arayüzün bir örneğidir; kesin uygulama gereksinimi değildir.

---

# 13. Experimental Evaluation

Dosya: `experiments/benchmark.py`

Dosya: `experiments/metrics.py`

## Amaç

Üç planner'ı aynı test problemleri üzerinde karşılaştırmak.

## 13.1. Test Senaryoları

En az üç senaryo hazırlanmalıdır.

| Senaryo | Blok Sayısı | Zorluk |
|---|---:|---|
| Scenario 1 | 3 | Kolay |
| Scenario 2 | 4 | Orta |
| Scenario 3 | 5 | Zor |

Her senaryo aşağıdakilere sahip olmalıdır:

- Geçerli bir başlangıç state'i.
- Geçerli bir hedef state'i.
- Önceden çözüm bulunabilirliği doğrulanmış bir problem.

Evrimsel deneylerden önce her senaryonun çözülebilir olduğunu doğrulamak için BFS kullanılmalıdır.

## 13.2. Evaluation Metrics

### Valid Plan Rate

Geçersiz eylem içermeyen planların yüzdesi.

### Goal Achievement Rate

Hedef state'e başarıyla ulaşan bağımsız çalıştırmaların yüzdesi.

### Plan Length

Başarılı bir planı tamamlamak için gereken eylem sayısı.

### Execution Time

Bir çözüm bulmak veya aramayı tamamlamak için gereken süre.

### Search Effort

BFS için genişletilen state sayısı kaydedilir.

GA ve Hybrid GA için değerlendirilen chromosome sayısı ve generation sayısı kaydedilir.

Bu değerler farklı arama çabalarını ölçtükleri için ayrı ayrı raporlanmalıdır.

### Fitness Improvement

En iyi fitness değerinin generation'lar boyunca nasıl değiştiği takip edilir.

## 13.3. Experimental Procedure

1. Test senaryolarını hazırlayın.
2. Her senaryoyu BFS ile çalıştırın.
3. Unconstrained GA'yı birden fazla kez çalıştırın.
4. Hybrid GA'yı birden fazla kez çalıştırın.
5. Evrimsel algoritmalarda farklı random seed değerleri kullanın.
6. Bütün ölçümleri kaydedin.
7. Ortalama değerleri ve başarı oranlarını hesaplayın.
8. Karşılaştırma tabloları ve grafikleri oluşturun.

Her senaryo için evrimsel algoritmalar en az beş bağımsız çalıştırma ile test edilmelidir.

Başarısız çalıştırmalar başarı oranı hesaplamasından çıkarılmamalıdır.

Çalışma süresi karşılaştırmalarında algoritmaların planlama süreleri dashboard çizim süresinden bağımsız ölçülmelidir.

## 13.4. Beklenen Sonuçlar

Beklentilerimiz:

- BFS test edilen senaryolar için en kısa çözümleri bulacaktır.
- Unconstrained GA bazı geçersiz eylemler üretecektir.
- Hybrid GA yalnızca geçerli eylem dizileri oluşturacaktır.
- Hybrid GA bazı senaryolarda Unconstrained GA'ya göre arama verimliliğini artırabilir.

Bunlar deneylerle doğrulanması gereken hipotezlerdir; garanti edilmiş sonuçlar değildir.

Nihai raporda, GA veya Hybrid GA'nın BFS'ten daha kötü performans gösterdiği durumlar da dahil olmak üzere gerçek ölçüm sonuçları sunulmalıdır.

---

# 14. Testing Strategy

Entegrasyondan önce bütün bileşenler bağımsız olarak test edilmelidir.

## 14.1. Environment Tests

Test senaryoları:

- Geçerli bir state oluşturmak.
- Geçersiz state'leri reddetmek.
- Boşta olan blokları tespit etmek.
- Tutulan blokları tespit etmek.
- Dairesel blok düzenlerini tespit etmek.

## 14.2. Action Tests

Aşağıdaki işlemler test edilmelidir:

- PICKUP işleminin TABLE üzerinden gerçekleştirilmesi.
- Bir blok tutulurken PUTDOWN yapılması.
- Boşta olan bir bloğun üzerine STACK yapılması.
- Boşta olan bir bloğun UNSTACK yapılması.
- Robotun eli doluyken PICKUP işleminin reddedilmesi.
- Hedef blok boşta değilken STACK işleminin reddedilmesi.

## 14.3. Planner Tests

Aşağıdakiler test edilmelidir:

- BFS'in çözüm bulması.
- BFS'in küçük senaryolarda optimal bir plan bulması.
- GA'nın geçerli bir sonuç yapısı döndürmesi.
- Hybrid GA'nın hiçbir geçersiz eylemi gerçekleştirmemesi.
- Başarılı bütün planların hedef state'e ulaşması.

## 14.4. Dashboard Tests

Aşağıdakiler kontrol edilmelidir:

- Kullanıcının algoritma seçebilmesi.
- Initial ve Goal State'in doğru gösterilmesi.
- Planner sonuçlarının doğru gösterilmesi.
- Step-by-step execution sırasında görselleştirmenin güncellenmesi.

---

# 15. Final Project Structure

Nihai GitHub reposunun aşağıdaki yapıya sahip olması önerilmektedir:

```text
SmartBlocksPlanner/
│
├── environment/
│   ├── __init__.py
│   ├── state.py
│   ├── actions.py
│   └── simulator.py
│
├── planners/
│   ├── __init__.py
│   ├── bfs_planner.py
│   ├── genetic_planner.py
│   └── hybrid_planner.py
│
├── evolution/
│   ├── __init__.py
│   ├── chromosome.py
│   ├── population.py
│   ├── fitness.py
│   ├── selection.py
│   ├── crossover.py
│   └── mutation.py
│
├── experiments/
│   ├── __init__.py
│   ├── benchmark.py
│   └── metrics.py
│
├── visualization/
│   ├── __init__.py
│   └── dashboard.py
│
├── tests/
│   ├── test_state.py
│   ├── test_actions.py
│   ├── test_bfs.py
│   ├── test_genetic.py
│   └── test_hybrid.py
│
├── app.py
├── requirements.txt
├── README.md
└── PLAN.md
```

---

# 16. Takım Sorumlulukları

Proje dört takım üyesi arasında bölünecektir.

## Üye 1 — Yerassyl khan Akhmetov — Environment ve Symbolic Model

**Sorumlu Dosyalar:**

```text
environment/
    state.py
    actions.py
    simulator.py

tests/
    test_state.py
    test_actions.py
```

Görevler:

1. Blok state temsilini geliştirmek.
2. State validation uygulamak.
3. Boşta olan blokları tespit etmek.
4. Robotun elinin boş olup olmadığını kontrol etmek.
5. Dört temel eylemi uygulamak.
6. Eylem preconditions ve effects tanımlamak.
7. Yasal eylem oluşturma mekanizmasını geliştirmek.
8. Goal checking uygulamak.
9. Unit testler yazmak.

**Nihai Teslimat:** Tamamlanmış sembolik eylem modeline sahip çalışan bir Blocks World environment.

## Üye 2 — Raniya Ömeroğlu — Genetic Algorithm

**Sorumlu Dosyalar:**

```text
evolution/
    chromosome.py
    population.py
    fitness.py
    selection.py
    crossover.py
    mutation.py

planners/
    genetic_planner.py

tests/
    test_genetic.py
```

Görevler:

1. Chromosome temsilini geliştirmek.
2. Rastgele population oluşturmak.
3. Chromosome evaluation uygulamak.
4. Fitness Function geliştirmek.
5. Tournament Selection uygulamak.
6. Crossover uygulamak.
7. Mutation uygulamak.
8. Elitism uygulamak.
9. Unconstrained Genetic Planner geliştirmek.
10. Generation'lar boyunca fitness değişimini takip etmek.

**Nihai Teslimat:** Çalışan bir unconstrained evrimsel planner.

## Üye 3 — Hamza Bayır — BFS ve Hybrid Planner

**Sorumlu Dosyalar:**

```text
planners/
    bfs_planner.py
    hybrid_planner.py

tests/
    test_bfs.py
    test_hybrid.py
```

Görevler:

1. BFS algoritmasını geliştirmek.
2. State-space exploration uygulamak.
3. Parent-state tracking geliştirmek.
4. BFS çözümlerini yeniden oluşturmak.
5. Symbolic Model ile evrimsel planlamayı entegre etmek.
6. Legal action preferences kullanarak chromosome decoding uygulamak.
7. Hybrid GA'nın yalnızca geçerli eylemler oluşturmasını sağlamak.
8. Üç planner'ı karşılaştırmak.
9. Planlama sonuçlarını test etmek.

**Nihai Teslimat:** Çalışan bir klasik planner ve hibrit evrimsel-sembolik planner.

## Üye 4 — Ömer Kaya — Dashboard ve Experiments

**Sorumlu Dosyalar:**

```text
visualization/
    dashboard.py

experiments/
    benchmark.py
    metrics.py

app.py
```

Görevler:

1. Streamlit uygulamasını oluşturmak.
2. Kullanıcı giriş kontrollerini geliştirmek.
3. 2D blok görselleştirmesini uygulamak.
4. Initial, Goal ve Current State görüntülerini oluşturmak.
5. Step-by-step execution geliştirmek.
6. Algoritma bilgilerini göstermek.
7. Fitness progress grafiğini oluşturmak.
8. Benchmark çalıştırmalarını uygulamak.
9. Deneysel sonuçları toplamak.
10. Karşılaştırma grafikleri ve tabloları oluşturmak.

**Nihai Teslimat:** Etkileşimli dashboard ve deneysel değerlendirme.

---

# 17. Development Phases

Entegrasyon problemlerini en aza indirmek için geliştirme aşağıdaki sırayla ilerlemelidir.

## Phase 1 — Project Setup

**Amaç:** Repository hazırlamak ve ortak arayüzleri tanımlamak.

Görevler:

1. GitHub repository oluşturmak.
2. Proje klasör yapısını oluşturmak.
3. requirements.txt eklemek.
4. Virtual environment oluşturmak.
5. Ortak State ve Action arayüzlerini tanımlamak.
6. PlanningResult formatında anlaşmak.
7. Temel testleri oluşturmak.

**Tamamlanma Kriterleri:**

Dört takım üyesi de projeyi çalıştırabilmeli ve ortak arayüzleri anlayabilmelidir.

## Phase 2 — Environment Implementation

**Amaç:** Blocks World environment geliştirmek.

Görevler:

1. State sınıfını uygulamak.
2. State validation geliştirmek.
3. Blok ilişkilerini uygulamak.
4. Legal action kontrollerini geliştirmek.
5. Eylem gerçekleştirme mekanizmasını uygulamak.
6. Goal checking geliştirmek.
7. Bütün eylem geçişlerini test etmek.

**Tamamlanma Kriterleri:**

Environment, manuel olarak tanımlanmış geçerli bir planı çalıştırabilmeli ve geçersiz eylemleri reddedebilmelidir.

Örnek:

```text
Initial:
A on TABLE
B on TABLE

Actions:
PICKUP(A)
STACK(A, B)

Result:
A on B
B on TABLE
```

## Phase 3 — Classical BFS

**Amaç:** Temel planlama algoritmasını geliştirmek.

Görevler:

1. State queue oluşturmak.
2. Visited-state tracking uygulamak.
3. Legal successors oluşturmak.
4. Goal detection uygulamak.
5. Planı yeniden oluşturmak.
6. Execution time ve expanded states değerlerini ölçmek.

**Tamamlanma Kriterleri:**

BFS, küçük Blocks World senaryolarını çözebilmeli ve geçerli en kısa planları döndürebilmelidir.

## Phase 4 — Genetic Algorithm

**Amaç:** Unconstrained evolutionary planning geliştirmek.

Görevler:

1. Chromosome yapısını geliştirmek.
2. Rastgele population oluşturmak.
3. Eylem dizilerini simüle etmek.
4. Fitness hesaplamak.
5. Tournament Selection uygulamak.
6. Crossover uygulamak.
7. Mutation uygulamak.
8. Elitism uygulamak.
9. Fitness değişimini generation'lar boyunca takip etmek.

**Tamamlanma Kriterleri:**

GA birden fazla generation boyunca çalışabilmeli, adayları değerlendirebilmeli ve en iyi planını döndürebilmelidir.

## Phase 5 — Hybrid Planner

**Amaç:** Evolutionary Search ile Symbolic Action Validation yaklaşımlarını birleştirmek.

Görevler:

1. GA bileşenlerini yeniden kullanmak.
2. Legal action generation uygulamak.
3. Chromosome decoding geliştirmek.
4. Yalnızca geçerli eylemleri gerçekleştirmek.
5. Oluşturulan planları değerlendirmek.
6. En iyi çözümü takip etmek.
7. Farklı senaryoları test etmek.

**Tamamlanma Kriterleri:**

Hybrid GA, hiçbir geçersiz eylem içermeyen bir eylem dizisi oluşturabilmelidir.

## Phase 6 — Dashboard Development

**Amaç:** Projeyi görsel olarak anlaşılır hale getirmek.

Görevler:

1. Streamlit uygulamasını oluşturmak.
2. Problem configuration arayüzünü geliştirmek.
3. Initial ve Goal State çizimlerini oluşturmak.
4. Current State çizimini oluşturmak.
5. Algoritma seçimini eklemek.
6. Planner'ları arayüze bağlamak.
7. Bulunan planı göstermek.
8. Step-by-step execution eklemek.
9. Fitness ve performans grafiklerini göstermek.

**Tamamlanma Kriterleri:**

Kullanıcı bir problem yapılandırabilmeli, planner çalıştırabilmeli ve çözümü gözlemleyebilmelidir.

## Phase 7 — Experiments and Benchmarking

**Amaç:** Algoritmaların karşılaştırılması için deneysel veriler toplamak.

Görevler:

1. Üç test senaryosu hazırlamak.
2. Her senaryonun çözülebilir olduğunu doğrulamak.
3. BFS çalıştırmak.
4. GA'yı farklı random seed değerleriyle birden fazla kez çalıştırmak.
5. Hybrid GA'yı birden fazla kez çalıştırmak.
6. Execution time ölçmek.
7. Success rate hesaplamak.
8. Plan uzunluklarını karşılaştırmak.
9. Grafikler oluşturmak.

**Tamamlanma Kriterleri:**

Üç algoritma için bütün senaryoları kapsayan tekrarlanabilir deneysel sonuçlar elde edilmelidir.

## Phase 8 — Final Integration and Presentation

Görevler:

1. Bütün modülleri entegre etmek.
2. Test paketinin tamamını çalıştırmak.
3. Entegrasyon hatalarını düzeltmek.
4. Demo senaryoları hazırlamak.
5. Karşılaştırma grafikleri hazırlamak.
6. README.md dosyasını güncellemek.
7. Proje sunumunu hazırlamak.
8. Sınırlamaları ve sonuçları belgelemek.

**Tamamlanma Kriterleri:**

Uygulamanın tamamı sorunsuz çalışmalı ve üç planner'ın işleyişini gösterebilmelidir.

---

# 18. Önerilen Zaman Çizelgesi

Tahmini süre: 15 iş günü.

| Günler | Aşama | Ana Sorumlu |
|---|---|---|
| 1 | Project setup ve arayüzler | Tüm üyeler |
| 2–3 | Environment ve symbolic model | Üye 1 — Yerassyl khan Akhmetov |
| 4–5 | BFS | Üye 3 — Hamza Bayır |
| 4–7 | Genetic Algorithm | Üye 2 — Raniya Ömeroğlu |
| 8–9 | Hybrid Planner | Üye 3 — Hamza Bayır |
| 8–10 | Dashboard | Üye 4 — Ömer Kaya |
| 11–12 | Integration | Tüm üyeler |
| 13–14 | Experiments ve testing | Tüm üyeler |
| 15 | Documentation ve presentation | Tüm üyeler |

Ortak arayüzler tanımlandıktan sonra bazı görevler paralel olarak yürütülebilir.

---

# 19. Git Collaboration Rules

Çakışmaları önlemek için her takım üyesi ayrı bir branch üzerinde çalışmalıdır.

Önerilen branch'ler:

```text
main
feature/environment
feature/genetic-algorithm
feature/planners
feature/dashboard
```

Çalışma akışı:

1. Main branch'teki son değişiklikleri alın.
2. Yalnızca size atanmış branch üzerinde çalışın.
3. Düzenli commit oluşturun.
4. Branch'i GitHub'a gönderin.
5. Pull Request oluşturun.
6. Entegre edilen değişiklikleri test edin.
7. Main branch ile birleştirin.

Önerilen commit isimlendirmesi:

```text
feat(environment): implement block state
feat(environment): add action validation
feat(planner): implement BFS
feat(ga): add chromosome representation
feat(ga): implement mutation
feat(hybrid): add legal action decoding
feat(ui): add 2D block visualization
test(environment): add action transition tests
```

Ortak arayüzler, diğer takım üyelerine bilgi verilmeden bağımsız olarak değiştirilmemelidir.

---

# 20. Definition of Done

Aşağıdaki koşulların tamamı sağlandığında proje bitmiş kabul edilecektir.

### Environment

- [ ] Bloklar doğru şekilde temsil edilebiliyor.
- [ ] Dört temel eylem çalışıyor.
- [ ] Geçersiz eylemler reddediliyor.
- [ ] Goal checking çalışıyor.

### Planning

- [ ] BFS, test edilen küçük problemler için geçerli en kısa planları buluyor.
- [ ] Unconstrained GA aday planları değerlendirebiliyor.
- [ ] Hybrid GA sembolik eylem doğrulaması kullanıyor.
- [ ] Başarılı bütün planlar hedef state'e ulaşıyor.

### Evolution

- [ ] Population initialization çalışıyor.
- [ ] Selection çalışıyor.
- [ ] Crossover çalışıyor.
- [ ] Mutation çalışıyor.
- [ ] Fitness history kaydediliyor.

### Dashboard

- [ ] Kullanıcı problemi yapılandırabiliyor.
- [ ] Kullanıcı algoritma seçebiliyor.
- [ ] Initial ve Goal State görüntülenebiliyor.
- [ ] Her eylemden sonra Current State güncelleniyor.
- [ ] Fitness ve performans grafikleri görüntülenebiliyor.

### Experiments

- [ ] Üç senaryo test edildi.
- [ ] Evrimsel planner'lar farklı random seed değerleriyle çalıştırıldı.
- [ ] Success rate hesaplandı.
- [ ] Execution time kaydedildi.
- [ ] Plan uzunlukları karşılaştırıldı.
- [ ] Gerçek deney sonuçları final rapora eklendi.

---

# 21. Final Demonstration Scenario

Final sunum aşağıdaki sırayla gerçekleştirilmelidir.

**Adım 1 — Problemi Tanıtma**

Başlangıç ve hedef blok düzenlerini gösterin.

**Adım 2 — BFS Çalıştırma**

Klasik aramanın nasıl en kısa planı bulduğunu gösterin.

**Adım 3 — Genetic Algorithm Çalıştırma**

Evrimsel süreci gösterin ve geçersiz eylemlerin aramayı nasıl etkileyebileceğini açıklayın.

**Adım 4 — Hybrid GA Çalıştırma**

Sembolik doğrulamanın ajanı yalnızca geçerli eylemlerle nasıl sınırlandırdığını gösterin.

**Adım 5 — Evolution Sürecini Gösterme**

En iyi fitness değerinin generation'lar boyunca nasıl değiştiğini gösterin.

**Adım 6 — Algoritmaları Karşılaştırma**

Gerçek ölçümler üzerinden aşağıdaki değerleri sunun:

- Success rate.
- Planning time.
- Plan length.
- Search effort.
- Valid plan rate.

**Adım 7 — Sonuçları Açıklama**

Her yaklaşımın güçlü ve zayıf yönlerini değerlendirin.

---

# 22. Beklenen Final Proje Çıktıları

Geliştirme sonunda takım aşağıdaki çıktıları teslim etmelidir:

1. Tam kaynak kodunu içeren GitHub repository.
2. Çalışan Blocks World environment.
3. Üç farklı planlama algoritması.
4. Etkileşimli Streamlit dashboard.
5. 2D blok görselleştirmesi.
6. Unit ve integration testleri.
7. Deneysel sonuçlar ve grafikler.
8. Kurulum ve çalıştırma talimatlarını içeren README.md.
9. Final proje raporu.
10. Sistemi gösteren proje sunumu.

## Final Research Objective

Bu projenin amacı, evrimsel algoritmaların otomatik planlama problemlerini çözmek için sembolik bilgiyle nasıl birleştirilebileceğini göstermektir.

BFS klasik bir karşılaştırma noktası oluştururken, Unconstrained Genetic Algorithm eylem filtrelemesi olmadan evrimsel aramayı göstermektedir. Hybrid Planner ise sembolik kısıtlamaların evrimsel planlamayı nasıl yönlendirebileceğini ortaya koymaktadır.

Nihai değerlendirme, her yaklaşımın pratik avantajlarını ve sınırlamalarını belirleyecektir.


---
# 23. Etap 6 Entegrasyon Teslimi

Takım entegrasyonu için ortak environment sözleşmesi [`docs/CONTRACT.en.md`](CONTRACT.en.md) dosyasında hazırlanmıştır. Bu sözleşme mevcut ve planlanan dosya listesini, standart `State` ve `Action` oluşturma örneklerini, tam plan çalıştırma örneğini, strict ve evaluation simulator kullanımını, ortak planning-result sözleşmesini, exception davranışını, doğrulama komutlarını ve entegrasyon kontrol listesini içerir.

Environment uygulaması; BFS, kısıtlamasız GA, Hybrid GA, deneyler ve dashboard tarafından state veya action kuralları yeniden yazılmadan kullanılmaya hazırdır.

---

# 24. Güncel Uygulama Durumu

Repository şu anda tamamlanmış Blocks World environment modülünü ve bu modülün otomatik testlerini içermektedir. Hazır olan dosyalar `environment/state.py`, `environment/actions.py`, `environment/simulator.py`, `environment/__init__.py`, `tests/test_state.py`, `tests/test_actions.py` ve `tests/test_simulator.py` dosyalarıdır.

Tamamlanan environment özellikleri şunlardır: doğrulanan `State` nesneleri, `TABLE` ve `HAND` destekleri, state kopyalama ve kararlı anahtar üretimi, tam hedef karşılaştırması, clear-block ve hand sorguları, `PICKUP`, `PUTDOWN`, `STACK` ve `UNSTACK` eylemleri, atomik state geçişleri, deterministik legal-action üretimi ve strict/evaluation modlarında plan simülasyonu.

BFS planner, kısıtlamasız GA, Hybrid GA, ortak planning-result yapısı, deney modülleri, görselleştirme, Streamlit uygulaması ve bunların entegrasyon testleri henüz eklenmemiştir. Sonraki uygulama adımları bunlardır ve bu modüller ortak environment sözleşmesini kullanmalı, state veya action kurallarını yeniden yazmamalıdır.
