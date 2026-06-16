# Fundamentos Teóricos del Predictor de Partidos — Mundial 2026

> Modelo de simulación estocástica basado en **Monte Carlo** y **Distribución de Poisson**

---

## 1. Introducción — El problema de predecir el fútbol

El fútbol es uno de los deportes más difíciles de predecir. A diferencia del baloncesto o el béisbol, donde la diferencia de calidad entre equipos se traduce casi siempre en el resultado, el fútbol tiene una característica única: **los goles son eventos raros**.

En un partido de 90 minutos ocurren en promedio **2.6 goles** — aproximadamente uno cada 35 minutos. Esta rareza tiene una consecuencia matemática directa: **la incertidumbre es estructural**, no accidental. No es que los modelos fallen; es que el fútbol es así.

Los resultados "de capote" — España 0-0 Cabo Verde, Marruecos empata con Brasil, Japón iguala a Países Bajos — no son anomalías del sistema. Son la expresión natural de un deporte donde la probabilidad de sorpresa nunca desaparece del todo.

El modelo no pretende eliminar esa incertidumbre. Pretende **medirla y comunicarla** con honestidad.

---

## 2. Las dos herramientas del modelo

El predictor combina dos herramientas matemáticas que son independientes entre sí pero se complementan de forma natural:

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│   DISTRIBUCIÓN DE POISSON   →   modela cómo caen los goles │
│                                                             │
│   SIMULACIÓN MONTE CARLO    →   repite el partido N veces  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

Una responde **qué ocurre en un partido**. La otra responde **con qué frecuencia ocurre cada resultado**.

---

## 3. Distribución de Poisson

### 3.1 Origen y concepto

La distribución de Poisson fue formulada por el matemático francés **Siméon Denis Poisson** en 1837. Describe la probabilidad de que un evento ocurra un número determinado de veces en un intervalo fijo, cuando ese evento es:

- **Raro** — no ocurre en cada instante
- **Independiente** — cada ocurrencia no afecta a la siguiente
- **Con tasa constante** — hay un promedio histórico conocido (λ, lambda)

### 3.2 Por qué el fútbol es Poisson

Los goles en un partido cumplen exactamente estas tres condiciones:

| Condición | En el fútbol |
|---|---|
| **Raro** | Un gol ocurre cada ~35 minutos en promedio |
| **Independiente** | Meter un gol no hace más probable el siguiente |
| **Tasa conocida** | Históricamente ~2.6 goles por partido en Mundiales |

### 3.3 La fórmula

La probabilidad de que ocurran exactamente **k** goles, dado un promedio esperado de **λ** goles, es:

```
         e^(-λ) × λ^k
P(k) =  ──────────────
               k!

Donde:
  λ  = promedio de goles esperados (lambda)
  k  = número de goles a evaluar (0, 1, 2, 3...)
  e  = número de Euler ≈ 2.71828
  k! = factorial de k
```

### 3.4 Ejemplo concreto: Uruguay vs Arabia Saudita

Con Uruguay (fuerza 68.6) vs Arabia Saudita (fuerza 53.4), el modelo calcula:

```
λ_Uruguay       = (68.6 / 122.0) × 2.6  =  1.46 goles esperados
λ_Arabia Saudita = (53.4 / 122.0) × 2.6  =  1.14 goles esperados
```

Aplicando Poisson, la probabilidad de que Uruguay marque exactamente 0, 1, 2 goles:

```
P(0 goles Uruguay) = e^(-1.46) × 1.46^0 / 0!  =  23.2%
P(1 gol  Uruguay) = e^(-1.46) × 1.46^1 / 1!  =  33.8%
P(2 goles Uruguay) = e^(-1.46) × 1.46^2 / 2!  =  24.7%
```

### 3.5 Implementación en el código

En lugar de calcular la fórmula directamente, el programa usa el **algoritmo de Knuth**, que genera números de Poisson de forma eficiente:

```python
def poisson(lam):
    L = math.exp(-lam)   # e^(-λ)
    k = 0
    p = 1.0
    while p > L:
        k += 1
        p *= random.random()   # producto de uniformes aleatorias
    return k - 1
```

Este algoritmo explota una propiedad matemática: el producto de variables uniformes aleatorias decrece exponencialmente de la misma forma que la distribución de Poisson. El resultado es un número entero de goles estadísticamente correcto para cada simulación.

---

## 4. Simulación de Monte Carlo

### 4.1 Origen histórico

Monte Carlo nació en el **Proyecto Manhattan** (Los Álamos, 1940s). Los físicos nucleares —entre ellos Stanislaw Ulam y John von Neumann— necesitaban calcular el comportamiento de neutrones en una reacción en cadena, un problema demasiado complejo para resolverse analíticamente.

La solución fue radical: **simular el experimento miles de veces y promediar los resultados**.

El nombre es un homenaje al Casino de Montecarlo (Mónaco) — porque la esencia del método es la repetición masiva de experimentos aleatorios, igual que girar la ruleta miles de veces para estimar probabilidades.

### 4.2 El principio fundamental

Monte Carlo se basa en la **Ley de los Grandes Números**: si repetimos un experimento aleatorio suficientes veces, la frecuencia observada converge a la probabilidad real.

```
Experimento: lanzar una moneda justa

  10 lanzamientos  →  60% caras   (puede alejarse mucho)
  1,000            →  51% caras   (se acerca)
  100,000          →  50.03% caras (converge a la realidad)
  1,000,000        →  49.998% caras (casi exacto)
```

### 4.3 Por qué no calculamos la probabilidad directamente

Podría parecer más simple calcular la probabilidad de cada resultado con fórmulas. El problema es que los resultados posibles son teóricamente infinitos:

```
0-0, 0-1, 0-2, 0-3, ... 0-∞
1-0, 1-1, 1-2, 1-3, ... 1-∞
2-0, 2-1, 2-2, 2-3, ... 2-∞
...
```

Monte Carlo evita ese problema: simplemente **simula y cuenta**. No necesita enumerar todos los casos posibles.

### 4.4 Convergencia del modelo

El número de simulaciones determina la precisión del resultado:

```
┌──────────────────┬─────────────────────────────────────────┐
│  Simulaciones    │  Variación entre ejecuciones            │
├──────────────────┼─────────────────────────────────────────┤
│     10,000       │  ± 2-3%  (modo Rápido)                 │
│    100,000       │  ± 0.5%  (modo Estándar — recomendado) │
│  1,000,000       │  ± 0.1%  (modo Preciso)                │
└──────────────────┴─────────────────────────────────────────┘
```

Con 100,000 simulaciones, si Uruguay tiene 52.3% de probabilidades de ganar en una ejecución, en la siguiente tendrá entre 51.8% y 52.8% — variación irrelevante para la interpretación.

---

## 5. Cómo trabajan juntos en el programa

El flujo de cada simulación es el siguiente:

```
Para cada uno de los N partidos simulados:
│
├─ POISSON genera goles para el Equipo A
│    λ_A = (fuerza_A / fuerza_total) × 2.6
│    → resultado: 0, 1, 2, 3... goles
│
├─ POISSON genera goles para el Equipo B
│    λ_B = (fuerza_B / fuerza_total) × 2.6
│    → resultado: 0, 1, 2, 3... goles
│
├─ Se comparan los goles → Victoria A / Empate / Victoria B
│
└─ MONTE CARLO acumula el resultado en los contadores

Al final de los N partidos:
  P(Victoria A) = victorias_A / N
  P(Empate)     = empates     / N
  P(Victoria B) = victorias_B / N
```

### 5.1 Ejemplo con 5 simulaciones (simplificado)

```
Partido #1:  Uruguay 2 - 1 Arabia   →  Victoria Uruguay
Partido #2:  Uruguay 0 - 0 Arabia   →  Empate
Partido #3:  Uruguay 1 - 2 Arabia   →  Victoria Arabia
Partido #4:  Uruguay 1 - 0 Arabia   →  Victoria Uruguay
Partido #5:  Uruguay 2 - 0 Arabia   →  Victoria Uruguay

Resultado preliminar:
  Uruguay  3/5 = 60%
  Empate   1/5 = 20%
  Arabia   1/5 = 20%
```

Con solo 5 partidos la estimación es muy ruda. Con 100,000 partidos, la estimación converge a los valores reales de probabilidad.

---

## 6. Los otros componentes del modelo

### 6.1 Índice de Fuerza FIFA

El ranking FIFA (número ordinal) se convierte en un índice de fuerza continuo mediante una **escala logarítmica**:

```python
fuerza = 100 - (log(ranking) / log(200)) × 60
```

La escala logarítmica refleja una realidad del fútbol: la diferencia entre el #1 y el #10 es mucho mayor que entre el #40 y el #50. No es una escala lineal.

```
Ranking #1   →  Fuerza 100.0  (Argentina)
Ranking #10  →  Fuerza  80.3  (Croacia)
Ranking #50  →  Fuerza  55.7  (Uzbekistán)
Ranking #100 →  Fuerza  40.0  (aprox.)
```

### 6.2 Factor Head-to-Head (H2H)

El historial de enfrentamientos directos ajusta la fuerza de cada equipo multiplicativamente:

```python
factor_A = 1.0 + (tasa_victorias_A - 0.5) × 0.4 + diferencial_goles × 0.05
```

Donde:
- `tasa_victorias_A` = proporción de partidos ganados (con 0.5 por empate)
- `diferencial_goles` = promedio de goles a favor menos goles en contra

Un equipo que históricamente domina el enfrentamiento recibe un factor > 1.0 que amplifica su lambda de Poisson, haciéndolo más probable que marque más goles en la simulación.

### 6.3 El Semáforo de Interpretación

El resultado de Monte Carlo es un vector de tres probabilidades. El semáforo traduce ese vector en lenguaje natural:

```
┌─────────────────────────────────────────────────────────────┐
│  🟢 VERDE      max(P) > 70%   →  Favorito sólido           │
│  🟡 AMARILLO   max(P) > 55%   →  Ligero favorito           │
│  🟠 NARANJA    max(P) > 45%   →  Partido abierto           │
│  🔴 ROJO       max(P) ≤ 45%   →  Alta incertidumbre        │
└─────────────────────────────────────────────────────────────┘
```

El umbral crítico es que **ningún resultado supere el 55%** — en ese rango, la probabilidad complementaria (los otros dos resultados combinados) es tan alta que señalar un favorito sería estadísticamente irresponsable.

---

## 7. Limitaciones del modelo

Todo modelo es una simplificación de la realidad. Este tiene limitaciones conocidas:

| Limitación | Descripción |
|---|---|
| **Sin forma reciente** | No considera si un equipo lleva 5 victorias seguidas o viene de 3 derrotas |
| **Sin bajas** | No incorpora ausencias de jugadores clave (lesiones, sanciones) |
| **Sin contexto** | No distingue fase de grupos de una final (la presión cambia el juego) |
| **Ranking estático** | El ranking FIFA es una foto fija, no captura momentum |
| **Independencia de goles** | Poisson asume que los goles son independientes; en la realidad, ir perdiendo cambia la táctica |

Estas limitaciones no invalidan el modelo — lo contextualizan. Es una herramienta de análisis probabilístico, no un oráculo.

---

## 8. Resumen conceptual

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│  El modelo responde una pregunta honesta:                       │
│                                                                 │
│  "Si Uruguay y Arabia Saudita jugaran este partido              │
│   100,000 veces con sus características actuales,              │
│   ¿qué distribución de resultados obtendríamos?"               │
│                                                                 │
│  La respuesta no es una predicción — es una distribución        │
│  de probabilidades que respeta la incertidumbre intrínseca      │
│  del fútbol.                                                    │
│                                                                 │
│  Poisson    →  modela la rareza e independencia de los goles   │
│  Monte Carlo →  acumula miles de "universos posibles"          │
│  Ranking FIFA →  cuantifica la diferencia de calidad           │
│  H2H         →  incorpora la historia entre los equipos        │
│  Semáforo    →  traduce la matemática a lenguaje humano        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

> *"El modelo no elimina la incertidumbre del fútbol. La mide, la respeta y la comunica. Que España empate con Cabo Verde no es un fallo del modelo — es el 24% haciéndose presente."*

---

*Documento generado para el Predictor de Partidos — Mundial 2026*
*Modelo: Monte Carlo + Distribución de Poisson + Ranking FIFA*

---

## 9. Lambda (λ) — El parámetro central de Poisson

### 9.1 Qué significa

Lambda es la letra griega (λ) que la estadística usa para nombrar la **tasa promedio de ocurrencia** de un evento. En el modelo representa el número promedio de goles que un equipo esperaría marcar en un partido concreto contra un rival específico.

No es un número fijo — **cambia en cada partido** según el rival:

```
λ_Argentina vs Argelia  =  1.59 goles esperados
λ_Argentina vs Francia  =  1.30 goles esperados   (rival más fuerte)
λ_Argentina vs Haití    =  1.89 goles esperados   (rival más débil)
```

### 9.2 Cómo se calcula

```
λ_Equipo_A = (fuerza_A / fuerza_total) × 2.6

Donde:
  fuerza_A     = índice de fuerza FIFA del equipo A
  fuerza_total = fuerza_A + fuerza_B
  2.6          = promedio histórico de goles por partido en Mundiales
```

Ejemplo para Argentina (#1) vs Argelia (#28):

```
fuerza_Argentina  = 100.0
fuerza_Argelia    =  63.8
fuerza_total      = 163.8

λ_Argentina = (100.0 / 163.8) × 2.6  =  1.59 goles esperados
λ_Argelia   = ( 63.8 / 163.8) × 2.6  =  1.01 goles esperados
```

### 9.3 Lo que lambda NO significa

Lambda no es el marcador predicho. Es el **centro de gravedad** alrededor del cual Poisson genera resultados aleatorios:

```
λ_Argentina = 1.59

  0 goles  →  20.4%   — ocurre 1 de cada 5 simulaciones
  1 gol    →  32.4%   — resultado más frecuente
  2 goles  →  25.7%   — muy probable
  3 goles  →  13.6%   — posible
  4 goles  →   5.4%   — infrecuente pero real
  5+ goles →   2.5%   — raro pero existe
```

Incluso con λ alto, el equipo puede marcar 0. Incluso con λ bajo, puede marcar 3. Esa es la esencia de la incertidumbre del fútbol.

### 9.4 Por qué lambda baja con rivales fuertes

El denominador `fuerza_total` crece cuando el rival es fuerte, reduciendo la proporción del equipo A:

```
Argentina vs Haití    →  100 / (100 + 42)  =  70.4%  →  λ = 1.83
Argentina vs Argelia  →  100 / (100 + 63.8) =  61.1%  →  λ = 1.59
Argentina vs Francia  →  100 / (100 + 84.2) =  54.3%  →  λ = 1.41
```

El modelo captura automáticamente que contra rivales más fuertes hay menos espacio, menos ocasiones, menos goles esperados — exactamente como ocurre en la realidad.

---

## 10. Alta Incertidumbre — ¿Fallo del modelo o resultado correcto?

### 10.1 La pregunta

Partidos como **Irak vs Noruega** o **Austria vs Jordania** arrojan 🔴 ROJO — Alta Incertidumbre. ¿Es esto un fallo del modelo por falta de datos H2H, o es un resultado estadísticamente correcto?

### 10.2 El H2H vacío no distorsiona nada

Cuando no hay historial de enfrentamientos, el modelo asigna factores neutros:

```python
factor_A = 1.0   # sin efecto
factor_B = 1.0   # sin efecto
```

Esto significa que λ_A y λ_B se calculan **únicamente desde el ranking FIFA**, sin ningún ajuste. La ausencia de H2H no penaliza ni favorece a ningún equipo — simplemente no aporta información adicional. El resultado es estadísticamente honesto.

### 10.3 La Alta Incertidumbre viene del ranking, no del H2H

Veamos los números de esos partidos:

```
Irak      #57  →  fuerza 54.8
Noruega   #31  →  fuerza 62.1
Diferencia:  7.3 puntos

Austria   #24  →  fuerza 65.2
Jordania  #63  →  fuerza 52.9
Diferencia: 12.3 puntos
```

Compáralo con un partido que sí genera favoritismo claro:

```
Argentina  #1   →  fuerza 100.0
Haití      #83  →  fuerza  42.0
Diferencia: 58.0 puntos  →  🟢 VERDE
```

La diferencia de fuerza en Irak-Noruega y Austria-Jordania es pequeña. El modelo lo refleja correctamente: cuando dos equipos están cerca en calidad, **ningún resultado domina** y los tres — victoria local, empate, victoria visitante — son igualmente plausibles.

### 10.4 El modelo es correcto en estos casos

```
┌──────────────────────────────────────────────────────────────────┐
│                                                                  │
│  🔴 Alta Incertidumbre en Irak vs Noruega                       │
│                                                                  │
│  Traducción: "Son dos selecciones de nivel similar.             │
│  El ranking no da ventaja decisiva a ninguna.                   │
│  En un partido único de 90 minutos, cualquier                   │
│  resultado es perfectamente plausible."                          │
│                                                                  │
│  Eso ES la realidad de ese partido.                              │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

### 10.5 Dónde sí hay una limitación real

El modelo no distingue entre:

```
Partido parejo porque ambos son mediocres  →  Irak vs Jordania
Partido parejo porque ambos son élite      →  Argentina vs Francia
```

En ambos casos las probabilidades pueden ser similares, pero la naturaleza del partido — ritmo, calidad técnica, intensidad — es completamente diferente. Incorporar el **nivel absoluto** además de la diferencia relativa sería una mejora futura del modelo.

### 10.6 Resumen

```
┌─────────────────────────────────────────────────────────────────┐
│  Alta Incertidumbre en Irak vs Noruega  →  ✅ correcto         │
│  El ranking los pone parejos → el modelo lo refleja            │
│                                                                 │
│  Alta Incertidumbre "falsa" por H2H vacío  →  ❌ no ocurre    │
│  El H2H ausente deja factores en 1.0 → efecto neutro           │
└─────────────────────────────────────────────────────────────────┘
```

---

## 11. Por qué Argentina no es Verde contra Argelia

### 11.1 La pregunta intuitiva

Argentina es #1 del mundo. Argelia es #28. Intuitivamente parece que Argentina debería ganar con alta probabilidad — ¿por qué el modelo da solo 🟡 AMARILLO?

### 11.2 La escala logarítmica comprime las diferencias

```
Argentina   #1   →  fuerza 100.0
Argelia     #28  →  fuerza  63.8
Diferencia:  36.2 puntos
```

En términos de goles esperados esa diferencia se traduce en:

```
λ_Argentina = 1.59 goles
λ_Argelia   = 1.01 goles
Diferencia:   0.58 goles por partido
```

Media vuelta de gol por partido no es devastadora. Poisson tiene cola larga: incluso con λ = 1.01, Argelia tiene probabilidad real de marcar 2 o 3 goles si Argentina tiene un mal día.

### 11.3 Poisson es "generosa" con los equipos débiles

```
Argelia con λ = 1.01:

  P(0 goles) = 36.4%
  P(1 gol)   = 36.8%   ← casi igual que cero
  P(2 goles) = 18.6%   ← nada despreciable
  P(3 goles) =  6.3%   ← posible
```

Esos 18.6% de marcar 2 goles más 6.3% de marcar 3 le dan a Argelia opciones reales de ganar si Argentina tiene un día gris.

### 11.4 El fútbol real lo confirma

```
Arabia Saudita #51  venció a Argentina  #1   →  Qatar 2022
Camerún        #43  venció a Brasil     #1   →  Qatar 2022
Japón          #20  venció a Alemania   #9   →  Qatar 2022
España          #3  empató con Cabo Verde #67 →  Mundial 2026
```

Estos resultados no son anomalías — son la norma del fútbol moderno. El modelo los captura correctamente porque **no exagera la ventaja del favorito**.

### 11.5 Qué se necesita para llegar a Verde

Para cruzar el umbral del 70%, Argentina necesita enfrentar a alguien con diferencia de fuerza mucho mayor:

```
Argentina #1  (fuerza 100)  vs  Haití    #83  (fuerza 42)
→ diferencia de 58 puntos  →  🟢 VERDE probable

Argentina #1  (fuerza 100)  vs  Argelia  #28  (fuerza 63.8)
→ diferencia de 36 puntos  →  🟡 AMARILLO — correcto
```

### 11.6 El mensaje real

```
┌────────────────────────────────────────────────────────────────┐
│                                                                │
│  🟡 AMARILLO no significa "partido parejo"                     │
│                                                                │
│  Significa: "Argentina es favorita, pero en UN partido        │
│  concreto de 90 minutos, con once jugadores de cada lado,     │
│  Argelia tiene opciones reales."                              │
│                                                                │
│  Si jugaran 100 veces  →  Argentina gana ~60                  │
│  Si juegan 1 vez       →  puede pasar cualquier cosa          │
│                                                                │
│  Esa tensión entre "favorito en serie" y "cualquier cosa      │
│  en un partido único" es exactamente lo que hace al fútbol    │
│  tan apasionante — y lo que el modelo refleja con honestidad. │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

---

*Documento generado para el Predictor de Partidos — Mundial 2026*
*Modelo: Monte Carlo + Distribución de Poisson + Ranking FIFA*
*Actualizado con secciones 9, 10 y 11*
