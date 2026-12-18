# Smart Blocks Planner
## Hibrit Evrimsel Planlama Ajanı

### 1. Projeye Genel Bakış

**Proje başlığı:** Smart Blocks Planner: Hibrit Evrimsel Planlama Ajanı

**Ders:** Yapay Zekâ — Evrimsel Otomatik Planlama (Evolutionary Automated Planning)

**Teorik arka plan:** AIMA, 4. ve 11. Bölümler

**Programlama dili:** Python

**Takım üye sayısı:** 4 kişi

### 1.1. Problemin Tanımı

Blocks World problemi, yapay zekâ alanındaki klasik planlama problemlerinden biridir.

Ortam, bir masa üzerine yerleştirilmiş veya birbirlerinin üzerine istiflenmiş birkaç bloktan oluşur. Bir ajanın görevi, bir eylem dizisini gerçekleştirerek başlangıçtaki blok düzenini hedeflenen düzene dönüştürmektir.

Ancak her eylem her durumda gerçekleştirilemez. Örneğin, başka bir blok üzerine yerleştirilmiş bir blok doğrudan hareket ettirilemez.

Amacımız, aşağıdaki yaklaşımları bir araya getiren hibrit bir planlama ajanı geliştirmektir:

- Eylem dizilerini aramak ve iyileştirmek için Genetik Algoritma (Genetic Algorithm — GA).
- Durumları, eylemleri, ön koşulları ve etkileri temsil etmek için Sembolik Planlama (Symbolic Planning).
- Temel karşılaştırma planlama algoritması olarak Klasik BFS (Breadth-First Search — Genişlik Öncelikli Arama).

Sistem, bu yaklaşımları karşılaştıracak ve performanslarını değerlendirecektir.

### 1.2. Temel Araştırma Sorusu

Hibrit evrimsel-sembolik bir planlama ajanı, geçerli planları verimli bir şekilde bulabilir mi? Performansı klasik BFS ve kısıtlamasız evrimsel planlayıcıyla karşılaştırıldığında nasıldır?

---

# 2. Ortam: Blocks World

### 2.1. Ortamın Açıklaması

Ortam, harflerle tanımlanan bir blok kümesinden oluşur:

A, B, C, D, E.

Her blok şu konumlardan birinde bulunabilir:
- Masanın üzerinde.
- Başka bir bloğun üzerinde.
- Üzerinde başka blok bulunmayan (clear) durumda.

Yalnızca üzerinde başka blok bulunmayan bloklar hareket ettirilebilir.

Başlangıçta üç blok kullanacağız ve zorluk seviyesini aşamalı olarak beş bloğa kadar artıracağız.

### 2.2. Örnek Problem

**Başlangıç Durumu (Initial State):**

```text
    [A]       [B]       [C]
    -----------------------
             TABLE
```

**Hedef Durum (Goal State):**

```text
             [A]
             [B]
             [C]
    -----------------------
             TABLE
```

Ajan, başlangıç durumunu hedef duruma dönüştüren bir eylem dizisini bulmalıdır.

### 2.3. Durumun Temsili (State Representation)

Ortamı sembolik önermeler (predicates) kullanarak temsil edeceğiz.

Örnek:

```text
ON(A, TABLE)
ON(B, TABLE)
ON(C, TABLE)
CLEAR(A)
CLEAR(B)
CLEAR(C)
HAND_EMPTY
```

Durum, bir Python veri yapısı içerisinde saklanacaktır.

Örnek:

```python
{
    "A": "TABLE",
    "B": "TABLE",
    "C": "TABLE"
}
```

Buradaki değer, ilgili bloğu destekleyen bloğu veya yüzeyi ifade eder.

---

# 3. Sembolik Planlama Modeli

Bu bileşen, ajanın hangi eylemleri gerçekleştirebileceğini ve hangilerini gerçekleştiremeyeceğini tanımlar.

### 3.1. Kullanılabilir Eylemler

Dört temel eylem uygulanacaktır.

| Eylem | Açıklama |
|---|---|
| `PICKUP(A)` | A bloğunu masadan kaldırır. |
| `PUTDOWN(A)` | A bloğunu masanın üzerine bırakır. |
| `STACK(A,B)` | A bloğunu B bloğunun üzerine yerleştirir. |
| `UNSTACK(A,B)` | A bloğunu B bloğunun üzerinden kaldırır. |

### 3.2. Ön Koşullar ve Etkiler (Preconditions and Effects)

Her eylemin gerçekleştirilmeden önce karşılanması gereken ön koşulları vardır.

**`PICKUP(A)`**

Ön koşullar:
- A masanın üzerinde olmalıdır.
- A bloğunun üzerinde başka bir blok bulunmamalıdır (`CLEAR(A)`).
- Robotun eli boş olmalıdır.

Etkiler:
- `ON(A, TABLE)` ilişkisi kaldırılır.
- `CLEAR(A)` kaldırılır.
- `HOLDING(A)` eklenir.

**`PUTDOWN(A)`**

Ön koşul:
- Robot A bloğunu tutuyor olmalıdır.

Etkiler:
- `ON(A, TABLE)` eklenir.
- `CLEAR(A)` eklenir.
- `HOLDING(A)` kaldırılır.

**`STACK(A,B)`**

Ön koşullar:
- Robot A bloğunu tutuyor olmalıdır.
- B bloğunun üzerinde başka bir blok bulunmamalıdır (`CLEAR(B)`).
- A ve B farklı bloklar olmalıdır.

Etkiler:
- `ON(A,B)` eklenir.
- `CLEAR(A)` eklenir.
- `CLEAR(B)` kaldırılır.
- `HOLDING(A)` kaldırılır.

**`UNSTACK(A,B)`**

Ön koşullar:
- A bloğu B bloğunun üzerinde olmalıdır.
- A bloğunun üzerinde başka bir blok bulunmamalıdır (`CLEAR(A)`).
- Robotun eli boş olmalıdır.

Etkiler:
- `ON(A,B)` kaldırılır.
- `CLEAR(A)` kaldırılır.
- `CLEAR(B)` eklenir.
- `HOLDING(A)` eklenir.

Sembolik model, her eylemi doğrulayacak ve başarılı bir şekilde gerçekleştirilen eylemden sonra ortamın durumunu güncelleyecektir.

---

# 4. Üç Planlama Yaklaşımı

Projenin temel deneysel bölümünde üç yaklaşım karşılaştırılacaktır.

### 4.1. Yaklaşım 1: Klasik BFS Planlayıcısı (Classical BFS Planner)

BFS, hedef koşulunu sağlayan bir durum bulana kadar olası durumları araştırır.

İşleyiş:

1. Başlangıç durumundan başla.
2. Gerçekleştirilebilen tüm yasal eylemleri oluştur.
3. Yeni durumlar oluşturmak için her eylemi uygula.
4. Durumları seviye seviye araştır.
5. Hedef duruma ulaşıldığında dur.

BFS, klasik karşılaştırma algoritmamız (baseline) olarak kullanılacaktır.

Avantajları:
- Tüm eylemlerin maliyeti eşit olduğunda optimal bir plan bulur.
- Sonlu ve erişilebilir bir durum uzayında çözüm varsa bu çözümü bulmayı garanti eder.

Dezavantajları:
- Çok sayıda durumu araştırmak zorunda kalabilir.
- Blok sayısı arttıkça hesaplama maliyeti yükselir.

### 4.2. Yaklaşım 2: Kısıtlamasız Evrimsel Planlayıcı (Unconstrained Evolutionary Planner)

Bu yaklaşım, eylem dizileri oluşturmak için bir Genetik Algoritma kullanır.

Her kromozom (chromosome), olası bir planı temsil eder.

Örnek:

```text
Kromozom:
PICKUP(A)
STACK(A,B)
UNSTACK(C,B)
PUTDOWN(C)
```

Algoritmanın işleyişi:

1. Rastgele eylem dizilerinden oluşan bir popülasyon oluştur.
2. Her diziyi simüle et.
3. Fitness değerini hesapla.
4. En iyi kromozomları seç.
5. Crossover (çaprazlama) ve mutation (mutasyon) uygula.
6. Yeni bir nesil oluştur.
7. Bir çözüm bulunana veya nesil sınırına ulaşılana kadar işlemi tekrarla.

Geçersiz eylemler cezalandırılır ve sembolik simülatör bu eylemlerin etkilerini uygulamaz.

Bu yaklaşım, evrimsel aramanın eylemlerin yasallığını dikkate alan bir planlama mekanizması olmadan nasıl çalıştığını göstermektedir.

### 4.3. Yaklaşım 3: Hibrit Evrimsel-Sembolik Planlayıcı (Hybrid Evolutionary-Symbolic Planner)

Bu yaklaşım, projenin temel önerisidir.

Genetik aramayı sembolik eylem doğrulamasıyla birleştirir.

Kısıtlamasız planlayıcıdan farklı olarak hibrit planlayıcı, plan çözümleme (decoding) aşamasında yalnızca yasal eylemler üretir.

Her kromozom, eylem tercihlerini temsil eden tam sayı türünde genlerden oluşur.

Örnek:

```text
Kromozom:
[2, 0, 3, 1, 2, 0]
```

Her adımda:

1. Sembolik model, mevcut durumda hangi eylemlerin yasal olduğunu belirler.
2. Yasal eylemler deterministik bir sıraya göre sıralanır.
3. Mevcut gen, bu eylemlerden birini seçer.
4. Seçilen eylem gerçekleştirilir.
5. Ortamın durumu güncellenir.
6. Sonraki gen, yeni durum dikkate alınarak yorumlanır.

Bu nedenle aynı gen, farklı durumlarda farklı eylemleri temsil edebilir.

Crossover ve mutation işlemleri genleri değiştirerek algoritmanın farklı geçerli eylem dizilerini araştırmasını sağlar.

Planlayıcı, ortaya çıkan planları değerlendirir ve daha iyi kromozomlar geliştirmeye çalışır.

**Önemli:** Hibrit planlayıcı, çözümlenen kromozomların yalnızca yasal eylemler üretmesini garanti eder. Ancak oluşturulan her planın hedefe ulaşacağını veya bulunan çözümün optimal olacağını garanti etmez.

---

# 5. Genetik Algoritma Tasarımı

### 5.1. Kromozomun Temsili (Chromosome Representation)

Bir kromozom, eylem tercihlerinden oluşan bir diziyi temsil eder.

Örnek:

```text
[1, 3, 0, 2, 1, 0]
```

Başlangıç parametreleri:

| Parametre | Değer |
|---|---:|
| Popülasyon büyüklüğü (Population size) | 100 |
| Maksimum nesil sayısı (Maximum generations) | 200 |
| Kromozom uzunluğu (Chromosome length) | 20 |
| Mutasyon oranı (Mutation rate) | 10% |
| Çaprazlama oranı (Crossover rate) | 80% |
| Seçim yöntemi (Selection method) | Tournament Selection |
| Elitizm (Elitism) | En iyi 2 kromozom |

Bunlar başlangıç için belirlenen deneysel parametrelerdir ve testlerden sonra ayarlanabilir.

### 5.2. Seçim (Selection)

Tournament Selection, rastgele birkaç kromozom seçer ve bunların arasından fitness değeri en yüksek olanı belirler.

Daha iyi planların seçilme olasılığı daha yüksektir.

### 5.3. Çaprazlama (Crossover)

İki ebeveyn kromozom, dizilerinin belirli bölümlerini birbiriyle değiştirir.

Örnek:

```text
Ebeveyn 1: [1, 2, 3, 4, 5, 6]
Ebeveyn 2: [6, 5, 4, 3, 2, 1]

Çocuk 1:   [1, 2, 3, 3, 2, 1]
Çocuk 2:   [6, 5, 4, 4, 5, 6]
```

### 5.4. Mutasyon (Mutation)

Mutasyon, bir veya daha fazla geni rastgele değiştirir.

Örnek:

```text
Önce: [1, 2, 3, 4, 5, 6]
Sonra: [1, 2, 0, 4, 5, 6]
```

Mutasyon, popülasyon çeşitliliğinin korunmasına ve erken yakınsamanın (premature convergence) önlenmesine yardımcı olur.

### 5.5. Fitness Function

Fitness Function, her aday planın kalitesini değerlendirir.

Önerdiğimiz formül:

```text
Fitness =
    1000 × GoalReached
    + 10 × GoalProgress
    - 2 × PlanLength
    - 5 × InvalidActions
```

Burada:

- `GoalReached` = Hedefe ulaşıldıysa 1, aksi durumda 0.
- `GoalProgress` = Gerçekleştirilen hedef ilişkilerinin sayısı.
- `PlanLength` = Gerçekleştirilen eylemlerin sayısı.
- `InvalidActions` = Geçersiz eylemlerin sayısı.

Hibrit planlayıcıda, geçersiz eylemler decoding aşamasında elendiği için `InvalidActions` değeri her zaman sıfır olmalıdır.

Fitness Function, hedefe ulaşmayı ödüllendirir, hedefe yönelik ilerlemeyi teşvik eder ve gereksiz yere uzun planları cezalandırır.

Katsayılar, ön deneyler sonucunda ayarlanacaktır.

---

# 6. Geçersiz Eylemlerin Ele Alınması

En önemli zorluklardan biri, gerçekleştirilemeyen eylemlerin nasıl ele alınacağıdır.

Örnek:

```text
Başlangıç Durumu:
A, B'nin üzerinde
B, TABLE üzerinde

Eylem:
PICKUP(B)
```

B bloğunun üzerinde başka bir blok bulunduğu için bu eylem geçersizdir; B boşta değildir (`CLEAR(B)` koşulunu sağlamaz).

Sistemimiz, kullanılan planlama yaklaşımına göre bu durumu farklı şekilde ele alır.

| Planlayıcı | Geçersiz eylemlerin ele alınması |
|---|---|
| BFS | Geçersiz eylemleri hiçbir zaman üretmez. |
| Unconstrained GA | Geçersiz eylemleri cezalandırır. |
| Hybrid GA | Yalnızca yasal eylemler üretir. |

Bu karşılaştırma, evrimsel aramanın sembolik bilgiyle birleştirilmesinin önemini göstermektedir.

---

# 7. Sistem Mimarisi

Proje aşağıdaki modüllerden oluşacaktır:

```text
SmartBlocksPlanner/
│
├── environment/
│   ├── state.py
│   ├── actions.py
│   └── simulator.py
│
├── planners/
│   ├── bfs_planner.py
│   ├── genetic_planner.py
│   └── hybrid_planner.py
│
├── evolution/
│   ├── chromosome.py
│   ├── population.py
│   ├── selection.py
│   ├── crossover.py
│   ├── mutation.py
│   └── fitness.py
│
├── experiments/
│   ├── benchmark.py
│   └── metrics.py
│
├── visualization/
│   └── dashboard.py
│
├── tests/
│
└── main.py
```

### Modüllerin Sorumlulukları

**Environment:** Blokları, durumları ve yasal eylemleri temsil eder.

**Planners:** BFS, kısıtlamasız GA ve hibrit GA algoritmalarını uygular.

**Evolution:** Genetik algoritmanın işlemlerini içerir.

**Experiments:** Test senaryolarını çalıştırır ve metrikleri hesaplar.

**Visualization:** Blok düzenlerini, eylem dizilerini ve performans grafiklerini gösterir.

---

# 8. Kullanıcı Arayüzü ve Görselleştirme

Projenin kaynak kodu incelenmeden de anlaşılabilir olmasını istiyoruz.

Bu nedenle Streamlit kullanarak basit ve etkileşimli bir dashboard geliştireceğiz.

### 8.1. Ana Dashboard

Arayüz aşağıdaki bölümlerden oluşacaktır:

**1. Ortam Yapılandırması (Environment Configuration)**

- Blok sayısını seçme.
- Başlangıç durumunu tanımlama.
- Hedef durumu tanımlama.
- Planlama algoritmasını seçme.

**2. Planlama Süreci (Planning Process)**

Aşağıdaki bilgiler gösterilecektir:
- Mevcut nesil (Current generation).
- En iyi fitness puanı (Best fitness score).
- Mevcut en iyi kromozom (Current best chromosome).
- Başarılı planların sayısı.
- Planlama durumu.

**3. Blok Görselleştirmesi (Block Visualization)**

Başlangıç düzeni, hedef düzen ve elde edilen düzen gösterilecektir.

Kullanıcıya, elde edilen planı adım adım yürütme olanağı sunulacaktır.

**4. Performans Grafikleri (Performance Graphs)**

Aşağıdaki bilgiler gösterilecektir:
- Nesiller boyunca fitness değerindeki gelişim.
- Çalışma süresi karşılaştırması.
- Keşfedilen durum sayısı.
- Çözüm uzunluğu.
- Hedefe ulaşma oranı.

Dashboard, yalnızca nihai sonucu göstermek yerine evrimsel sürecin de görünür olmasını sağlayacaktır.

---

# 9. Deneysel Değerlendirme

Amaç yalnızca bir ajan geliştirmek değil, aynı zamanda evrimsel planlamanın pratik faydalar sağlayıp sağlamadığını değerlendirmektir.

### 9.1. Karşılaştırılacak Algoritmalar

| Algoritma | Açıklama |
|---|---|
| BFS | Klasik durum uzayı planlaması |
| GA | Eylemlerin yasallığını dikkate alan decoding olmadan evrimsel planlama |
| Hybrid GA | Sembolik eylem doğrulaması kullanan evrimsel planlama |

Bütün algoritmalar aynı başlangıç durumlarını, hedefleri ve eylem tanımlarını kullanacaktır.

### 9.2. Test Senaryoları

Zorluk seviyesi giderek artan birkaç senaryo hazırlayacağız.

| Senaryo | Blok Sayısı | Açıklama |
|---|---:|---|
| Kolay (Easy) | 3 | Basit bir yeniden düzenleme |
| Orta (Medium) | 4 | Birden fazla blok hareketi |
| Zor (Hard) | 5 | Daha karmaşık blok istifleme düzenleri |

Her senaryo için önceden tanımlanmış bir başlangıç durumu ve hedef durum bulunacaktır.

### 9.3. Değerlendirme Metrikleri

**1. Geçerli Plan Oranı (Valid Plan Rate)**

Geçersiz eylem içermeyen planların, oluşturulan tüm planlara oranı.

**2. Hedefe Ulaşma Oranı (Goal Achievement Rate)**

Hedef duruma başarıyla ulaşan çalıştırmaların toplam çalıştırma sayısına oranı.

**3. Plan Uzunluğu (Plan Length)**

Hedefe ulaşmak için gereken eylem sayısı.

**4. Çalışma Süresi (Execution Time)**

Bir çözüm bulmak için gereken süre.

**5. Arama Eforu (Search Effort)**

BFS için genişletilen durumların sayısı; evrimsel yaklaşımlar için değerlendirilen kromozomların sayısı.

**6. Fitness Gelişimi (Fitness Improvement)**

En iyi fitness puanının nesiller boyunca nasıl değiştiği.

### 9.4. Deneysel Yöntem

Evrimsel algoritmalar için farklı random seed değerleri kullanarak birden fazla çalıştırma gerçekleştireceğiz.

Ortalama çalışma süresini, ortalama plan uzunluğunu ve başarı oranını raporlayacağız.

Uygun olduğu durumlarda en iyi sonuçları ve ortalama sonuçları da raporlayacağız.

BFS, test edilen senaryolar için optimal çözüm referansı sağlayacaktır.

Bir evrimsel algoritma, belirlenen nesil sınırı içinde bir senaryoyu çözemediğinde bu çalıştırma sonuçlardan çıkarılmayacak; başarısız bir çalıştırma olarak raporlanacaktır.

Çalışma sürelerini karşılaştırırken aynı durdurma koşullarını ve aynı hesaplama ortamını kullanacağız.

---

# 10. Beklenen Sonuçlar

Aşağıdaki sonuçları bekliyoruz:

- BFS, küçük test senaryoları için optimal çözümler bulmalıdır.
- Kısıtlamasız GA çok sayıda geçersiz eylem üretebilir.
- Hybrid GA, yasal eylem dizileri üretmelidir.
- Genetik algoritmalar bazı senaryolarda daha az durum araştırması gerektirebilir; ancak BFS'ten daha iyi performans gösterecekleri garanti değildir.
- Hibrit planlama, evrimsel aramanın sembolik kısıtlamalarla birleştirilmesinin değerini göstermelidir.

Bu beklentilerin deneysel olarak doğrulanıp doğrulanmadığını testler belirleyecektir.

---

# 11. Kullanılacak Teknolojiler

| Teknoloji | Kullanım Amacı |
|---|---|
| Python | Ana programlama dili |
| NumPy | Sayısal işlemler |
| Matplotlib | Performans grafikleri |
| Streamlit | Etkileşimli dashboard |
| Pytest | Birim ve entegrasyon testleri |
| GitHub | Sürüm kontrolü ve takım çalışması |

Harici bir AI API'si veya önceden eğitilmiş bir makine öğrenmesi modeli gerekmemektedir.

---

# 12. Takım Organizasyonu

Proje, dört bağımsız sorumluluk alanına bölünecektir.

### Üye 1 — Yerassyl khan Akhmetov — Environment ve Sembolik Planlama

**Ana sorumluluk:** Blocks World ortamını ve mantıksal eylem modelini geliştirmek.

Görevler:
- State representation yapısını geliştirmek.
- Bloklar arasındaki ilişkileri uygulamak.
- Dört temel eylemi uygulamak.
- Eylemlerin preconditions ve effects tanımlarını yapmak.
- Yasal eylem oluşturma mekanizmasını uygulamak.
- Durum karşılaştırmasını ve hedef kontrolünü uygulamak.
- Durum geçişleri için birim testleri yazmak.

**Teslimat:** Eylemleri gerçekleştirebilen ve doğrulayabilen, çalışan bir sembolik ortam.

### Üye 2 — Raniya Ömeroğlu — Genetic Algorithm

**Ana sorumluluk:** Evrimsel algoritmayı geliştirmek.

Görevler:
- Chromosome representation tasarlamak.
- Başlangıç popülasyonları oluşturmak.
- Fitness evaluation uygulamak.
- Tournament Selection uygulamak.
- Crossover uygulamak.
- Mutation uygulamak.
- Elitism uygulamak.
- Nesiller boyunca fitness değişimini takip etmek.

**Teslimat:** Çalışan bir kısıtlamasız evrimsel planlayıcı.

### Üye 3 — Hamza Bayır — Hybrid Planner ve Klasik Karşılaştırma Algoritması

**Ana sorumluluk:** Diğer iki planlama yaklaşımını geliştirmek.

Görevler:
- BFS uygulamak.
- Hibrit evrimsel planlayıcıyı geliştirmek.
- Sembolik ortamı genetik arama ile entegre etmek.
- Legal action decoding mekanizmasını uygulamak.
- Üç yaklaşımı karşılaştırmak.
- Bütün planlayıcıların aynı state ve goal tanımlarını kullanmasını sağlamak.

**Teslimat:** Aynı planlama problemlerini çözebilen üç çalışan planlayıcı.

### Üye 4 — Ömer Kaya — Dashboard ve Deneysel Değerlendirme

**Ana sorumluluk:** Kullanıcı arayüzünü geliştirmek ve algoritmaları değerlendirmek.

Görevler:
- Streamlit dashboard geliştirmek.
- Blok düzenlerini görselleştirmek.
- Eylem dizilerini göstermek.
- Planın adım adım yürütülmesini sağlamak.
- Fitness ve performans grafikleri oluşturmak.
- Benchmark senaryolarını çalıştırmak.
- Deneysel sonuçları toplamak ve sunmak.

**Teslimat:** Etkileşimli bir dashboard ve deneysel değerlendirme raporu.

---

# 13. Entegrasyon ve Takım İş Akışı

Entegrasyon sorunlarını önlemek için bütün takım üyeleri aynı arayüzleri kullanmalıdır.

Önerilen ortak arayüzler:

```text
State:
    get_legal_actions()
    apply_action(action)
    is_goal(goal)
    copy()

Planner:
    solve(initial_state, goal)

Result:
    plan
    success
    execution_time
    explored_states
    fitness_history
```

Geliştirme sırası:

**Aşama 1 — Environment**

Üye 1 (Yerassyl khan Akhmetov) sembolik modeli geliştirir. Diğer üyeler veri yapıları ve arayüzler üzerinde ortak karara varır.

**Aşama 2 — Planlama Algoritmaları**

Üye 2 (Raniya Ömeroğlu) ve Üye 3 (Hamza Bayır), ortak ortamı kullanarak GA, BFS ve Hybrid GA algoritmalarını geliştirir.

**Aşama 3 — Entegrasyon**

Üye 4 (Ömer Kaya), planlayıcıları dashboard'a bağlar.

**Aşama 4 — Test**

Takım, bütün algoritmaları aynı senaryolar üzerinde test eder.

**Aşama 5 — Final Sunumu**

Demonstrasyon, karşılaştırma grafikleri ve sonuçlar hazırlanır.

Tüm kaynak kodu, her sorumluluk alanı için ayrı branch'ler kullanılarak tek bir GitHub repository içerisinde tutulacaktır.

---

# 14. Proje Takvimi

| Aşama | Çalışma | Tahmini Süre |
|---|---|---|
| 1 | Environment ve eylem modeli | 2 gün |
| 2 | Genetik algoritma | 3 gün |
| 3 | BFS ve hibrit planlayıcı | 3 gün |
| 4 | Dashboard ve görselleştirme | 3 gün |
| 5 | Entegrasyon ve test | 2 gün |
| 6 | Deneyler ve dokümantasyon | 2 gün |

**Toplam tahmini süre:** 15 iş günü.

---

# 15. Final Demonstration

Sunum sırasında aşağıdaki adımlar gösterilecektir:

1. Başlangıç blok düzenini gösterin.
2. Hedef blok düzenini tanımlayın.
3. BFS algoritmasını çalıştırın ve bulduğu çözümü gösterin.
4. Kısıtlamasız genetik planlayıcıyı çalıştırın ve geçersiz eylemleri gösterin.
5. Hibrit planlayıcıyı çalıştırın ve sembolik doğrulamanın geçersiz eylemleri nasıl engellediğini gösterin.
6. Nesiller boyunca fitness değerinin gelişimini gösterin.
7. Çalışma süresini, plan uzunluğunu ve başarı oranını karşılaştırın.
8. Test senaryolarımızda hangi yaklaşımın daha iyi performans gösterdiğini açıklayın.

### Projenin Nihai Amacı

Projenin nihai amacı, evrimsel algoritmaların otomatik planlama problemlerini çözmek için sembolik bilgiyle nasıl birleştirilebileceğini göstermektir.

Ajanımız yalnızca rastgele aramaya dayanmak yerine, etkili eylem dizilerini ararken eylemlerin geçerliliğini sağlamak için ortamın mantıksal modelini kullanır.

Proje, ölçülebilir deneyler aracılığıyla evrimsel planlamanın hem yeteneklerini hem de sınırlamalarını ortaya koyacaktır.
