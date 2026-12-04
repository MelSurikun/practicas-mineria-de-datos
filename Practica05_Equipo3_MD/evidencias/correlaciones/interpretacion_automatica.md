# Interpretación automática de las correlaciones

Generada por `scripts/correlaciones.py` el 2026-12-03 18:37:03. Es un **borrador**: cada frase
sale de reglas fijas y se revisa a mano en `interpretacion_revisada.md` antes de usarla en el reporte.

Reglas: |r| menor a 0.1 es despreciable, menor a 0.3 débil, menor a 0.5 moderada y desde 0.5 fuerte.
r es el coeficiente de Pearson y ρ el de Spearman. Una asociación no prueba que una variable cause la otra.

Casos leídos: 876,377. Nacional: 876,377, Ciudad de México: 205,182, 60 años y más: 88,324.

## 1. Los pares del enunciado

### Nacional

- La edad y la defunción tienen una asociación débil y se mueven a la par en todo el país (r = 0.20, ρ = 0.15, n = 876,377). Con rangos (Spearman) la asociación es más débil. Pearson pesa más los valores extremos, así que la asociación se concentra en ellos (por ejemplo, en las edades más altas) y no en un aumento parejo.

- La edad y la neumonía tienen una asociación débil y se mueven a la par en todo el país (r = 0.17, ρ = 0.13, n = 876,377).

- La obesidad y la defunción prácticamente no se asocian en todo el país (r = 0.02, ρ = 0.02, n = 876,377). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 2.00 % contra 1.06 % de quien no la tiene (1.9 veces). El coeficiente queda bajo porque solo el 6.6 % la tiene.

- La diabetes y la defunción tienen una asociación débil y se mueven a la par en todo el país (r = 0.14, ρ = 0.14, n = 876,377). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 6.95 % contra 0.75 % de quien no la tiene (9.3 veces). El coeficiente queda bajo porque solo el 6.0 % la tiene.

- La edad y la hospitalización (tipo de paciente) tienen una asociación débil y se mueven a la par en todo el país (r = 0.22, ρ = 0.16, n = 876,377). Con rangos (Spearman) la asociación es más débil. Pearson pesa más los valores extremos, así que la asociación se concentra en ellos (por ejemplo, en las edades más altas) y no en un aumento parejo.

### Ciudad de México

- La edad y la defunción tienen una asociación débil y se mueven a la par en la Ciudad de México (r = 0.13, ρ = 0.10, n = 205,182).

- La edad y la neumonía prácticamente no se asocian en la Ciudad de México (r = 0.09, ρ = 0.07, n = 205,182).

- La obesidad y la defunción prácticamente no se asocian en la Ciudad de México (r = 0.01, ρ = 0.01, n = 205,182). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 0.78 % contra 0.44 % de quien no la tiene (1.8 veces). El coeficiente queda bajo porque solo el 6.1 % la tiene.

- La diabetes y la defunción prácticamente no se asocian en la Ciudad de México (r = 0.08, ρ = 0.08, n = 205,182). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 2.80 % contra 0.33 % de quien no la tiene (8.6 veces). El coeficiente queda bajo porque solo el 5.5 % la tiene.

- La edad y la hospitalización (tipo de paciente) tienen una asociación débil y se mueven a la par en la Ciudad de México (r = 0.14, ρ = 0.11, n = 205,182).

### 60 años y más

- La edad y la defunción tienen una asociación débil y se mueven a la par en las personas de 60 años y más (r = 0.26, ρ = 0.23, n = 88,324).

- La edad y la neumonía tienen una asociación débil y se mueven a la par en las personas de 60 años y más (r = 0.25, ρ = 0.23, n = 88,324).

- La obesidad y la defunción prácticamente no se asocian en las personas de 60 años y más (r = 0.03, ρ = 0.03, n = 88,324). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 11.28 % contra 8.27 % de quien no la tiene (1.4 veces). El coeficiente queda bajo porque solo el 8.3 % la tiene.

- La diabetes y la defunción tienen una asociación débil y se mueven a la par en las personas de 60 años y más (r = 0.11, ρ = 0.11, n = 88,324). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 14.05 % contra 6.85 % de quien no la tiene (2.0 veces).

- La edad y la hospitalización (tipo de paciente) tienen una asociación moderada y se mueven a la par en las personas de 60 años y más (r = 0.33, ρ = 0.30, n = 88,324).

## 2. Antecedentes más asociados con la defunción

Solo variables que se conocen al llegar a la unidad médica, ordenadas por |r|.

### Nacional

- La edad y la defunción tienen una asociación débil y se mueven a la par en todo el país (r = 0.20, ρ = 0.15, n = 876,377). Con rangos (Spearman) la asociación es más débil. Pearson pesa más los valores extremos, así que la asociación se concentra en ellos (por ejemplo, en las edades más altas) y no en un aumento parejo.
- El número de comorbilidades y la defunción tienen una asociación débil y se mueven a la par en todo el país (r = 0.18, ρ = 0.15, n = 876,377).
- La enfermedad renal crónica y la defunción tienen una asociación débil y se mueven a la par en todo el país (r = 0.15, ρ = 0.15, n = 876,377). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 19.43 % contra 0.99 % de quien no la tiene (19.6 veces). El coeficiente queda bajo porque solo el 0.7 % la tiene.
- La hipertensión y la defunción tienen una asociación débil y se mueven a la par en todo el país (r = 0.14, ρ = 0.14, n = 876,377). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 5.92 % contra 0.66 % de quien no la tiene (9.0 veces). El coeficiente queda bajo porque solo el 8.8 % la tiene.
- La diabetes y la defunción tienen una asociación débil y se mueven a la par en todo el país (r = 0.14, ρ = 0.14, n = 876,377). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 6.95 % contra 0.75 % de quien no la tiene (9.3 veces). El coeficiente queda bajo porque solo el 6.0 % la tiene.

### Ciudad de México

- La edad y la defunción tienen una asociación débil y se mueven a la par en la Ciudad de México (r = 0.13, ρ = 0.10, n = 205,182).
- El número de comorbilidades y la defunción tienen una asociación débil y se mueven a la par en la Ciudad de México (r = 0.11, ρ = 0.09, n = 205,182).
- La enfermedad renal crónica y la defunción tienen una asociación débil y se mueven a la par en la Ciudad de México (r = 0.11, ρ = 0.11, n = 205,182). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 10.88 % contra 0.41 % de quien no la tiene (26.3 veces). El coeficiente queda bajo porque solo el 0.5 % la tiene.
- La hipertensión y la defunción prácticamente no se asocian en la Ciudad de México (r = 0.09, ρ = 0.09, n = 205,182). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 2.53 % contra 0.29 % de quien no la tiene (8.8 veces). El coeficiente queda bajo porque solo el 7.9 % la tiene.
- La diabetes y la defunción prácticamente no se asocian en la Ciudad de México (r = 0.08, ρ = 0.08, n = 205,182). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 2.80 % contra 0.33 % de quien no la tiene (8.6 veces). El coeficiente queda bajo porque solo el 5.5 % la tiene.

### 60 años y más

- La edad y la defunción tienen una asociación débil y se mueven a la par en las personas de 60 años y más (r = 0.26, ρ = 0.23, n = 88,324).
- El número de comorbilidades y la defunción tienen una asociación débil y se mueven a la par en las personas de 60 años y más (r = 0.16, ρ = 0.16, n = 88,324).
- La enfermedad renal crónica y la defunción tienen una asociación débil y se mueven a la par en las personas de 60 años y más (r = 0.13, ρ = 0.13, n = 88,324). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 30.05 % contra 7.86 % de quien no la tiene (3.8 veces). El coeficiente queda bajo porque solo el 3.0 % la tiene.
- La diabetes y la defunción tienen una asociación débil y se mueven a la par en las personas de 60 años y más (r = 0.11, ρ = 0.11, n = 88,324). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 14.05 % contra 6.85 % de quien no la tiene (2.0 veces).
- La hipertensión y la defunción tienen una asociación débil y se mueven a la par en las personas de 60 años y más (r = 0.10, ρ = 0.10, n = 88,324). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 12.60 % contra 6.42 % de quien no la tiene (2.0 veces).

## 3. Variables de la atención y defunción

Se reportan aparte porque son consecuencia de la gravedad y no entran al modelo.

### Nacional

- La hospitalización (tipo de paciente) y la defunción tienen una asociación fuerte y se mueven a la par en todo el país (r = 0.58, ρ = 0.58, n = 876,377). Las dos son binarias, así que r es el coeficiente phi. Es una variable de la atención. Ocurre en los casos graves, así que se asocia con el desenlace pero no sirve para predecirlo antes de la atención.
- La neumonía y la defunción tienen una asociación moderada y se mueven a la par en todo el país (r = 0.46, ρ = 0.46, n = 876,377). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 34.12 % contra 0.40 % de quien no la tiene (85.0 veces). Es una variable de la atención. Ocurre en los casos graves, así que se asocia con el desenlace pero no sirve para predecirlo antes de la atención.
- La intubación y la defunción tienen una asociación moderada y se mueven a la par en todo el país (r = 0.35, ρ = 0.35, n = 876,377). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 77.58 % contra 0.94 % de quien no la tiene (82.5 veces). Es una variable de la atención. Ocurre en los casos graves, así que se asocia con el desenlace pero no sirve para predecirlo antes de la atención.
- El ingreso a UCI y la defunción tienen una asociación débil y se mueven a la par en todo el país (r = 0.20, ρ = 0.20, n = 876,377). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 49.76 % contra 1.03 % de quien no la tiene (48.4 veces). El coeficiente queda bajo porque solo el 0.2 % la tiene. Es una variable de la atención. Ocurre en los casos graves, así que se asocia con el desenlace pero no sirve para predecirlo antes de la atención.

### Ciudad de México

- La hospitalización (tipo de paciente) y la defunción tienen una asociación fuerte y se mueven a la par en la Ciudad de México (r = 0.51, ρ = 0.51, n = 205,182). Las dos son binarias, así que r es el coeficiente phi. Es una variable de la atención. Ocurre en los casos graves, así que se asocia con el desenlace pero no sirve para predecirlo antes de la atención.
- La intubación y la defunción tienen una asociación moderada y se mueven a la par en la Ciudad de México (r = 0.37, ρ = 0.37, n = 205,182). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 68.31 % contra 0.37 % de quien no la tiene (185.1 veces). Es una variable de la atención. Ocurre en los casos graves, así que se asocia con el desenlace pero no sirve para predecirlo antes de la atención.
- La neumonía y la defunción tienen una asociación moderada y se mueven a la par en la Ciudad de México (r = 0.36, ρ = 0.36, n = 205,182). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 19.37 % contra 0.15 % de quien no la tiene (130.7 veces). Es una variable de la atención. Ocurre en los casos graves, así que se asocia con el desenlace pero no sirve para predecirlo antes de la atención.
- El ingreso a UCI y la defunción tienen una asociación débil y se mueven a la par en la Ciudad de México (r = 0.22, ρ = 0.22, n = 205,182). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 48.97 % contra 0.42 % de quien no la tiene (117.4 veces). El coeficiente queda bajo porque solo el 0.1 % la tiene. Es una variable de la atención. Ocurre en los casos graves, así que se asocia con el desenlace pero no sirve para predecirlo antes de la atención.

### 60 años y más

- La hospitalización (tipo de paciente) y la defunción tienen una asociación fuerte y se mueven a la par en las personas de 60 años y más (r = 0.65, ρ = 0.65, n = 88,324). Las dos son binarias, así que r es el coeficiente phi. Es una variable de la atención. Ocurre en los casos graves, así que se asocia con el desenlace pero no sirve para predecirlo antes de la atención.
- La neumonía y la defunción tienen una asociación fuerte y se mueven a la par en las personas de 60 años y más (r = 0.53, ρ = 0.53, n = 88,324). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 51.09 % contra 3.33 % de quien no la tiene (15.3 veces). Es una variable de la atención. Ocurre en los casos graves, así que se asocia con el desenlace pero no sirve para predecirlo antes de la atención.
- La intubación y la defunción tienen una asociación moderada y se mueven a la par en las personas de 60 años y más (r = 0.34, ρ = 0.34, n = 88,324). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 84.87 % contra 7.37 % de quien no la tiene (11.5 veces). Es una variable de la atención. Ocurre en los casos graves, así que se asocia con el desenlace pero no sirve para predecirlo antes de la atención.
- El ingreso a UCI y la defunción tienen una asociación débil y se mueven a la par en las personas de 60 años y más (r = 0.19, ρ = 0.19, n = 88,324). Las dos son binarias, así que r es el coeficiente phi. La letalidad de quien la tiene es de 59.75 % contra 7.95 % de quien no la tiene (7.5 veces). El coeficiente queda bajo porque solo el 1.1 % la tiene. Es una variable de la atención. Ocurre en los casos graves, así que se asocia con el desenlace pero no sirve para predecirlo antes de la atención.

## 4. Antecedentes más asociados con la hospitalización

Objetivo secundario. Solo antecedentes, ordenados por |r|.

### Nacional

- El número de comorbilidades y la hospitalización (tipo de paciente) tienen una asociación débil y se mueven a la par en todo el país (r = 0.24, ρ = 0.20, n = 876,377).
- La edad y la hospitalización (tipo de paciente) tienen una asociación débil y se mueven a la par en todo el país (r = 0.22, ρ = 0.16, n = 876,377). Con rangos (Spearman) la asociación es más débil. Pearson pesa más los valores extremos, así que la asociación se concentra en ellos (por ejemplo, en las edades más altas) y no en un aumento parejo.
- La enfermedad renal crónica y la hospitalización (tipo de paciente) tienen una asociación débil y se mueven a la par en todo el país (r = 0.20, ρ = 0.20, n = 876,377). Las dos son binarias, así que r es el coeficiente phi.
- La diabetes y la hospitalización (tipo de paciente) tienen una asociación débil y se mueven a la par en todo el país (r = 0.19, ρ = 0.19, n = 876,377). Las dos son binarias, así que r es el coeficiente phi.
- La hipertensión y la hospitalización (tipo de paciente) tienen una asociación débil y se mueven a la par en todo el país (r = 0.18, ρ = 0.18, n = 876,377). Las dos son binarias, así que r es el coeficiente phi.

### Ciudad de México

- El número de comorbilidades y la hospitalización (tipo de paciente) tienen una asociación débil y se mueven a la par en la Ciudad de México (r = 0.16, ρ = 0.13, n = 205,182).
- La enfermedad renal crónica y la hospitalización (tipo de paciente) tienen una asociación débil y se mueven a la par en la Ciudad de México (r = 0.14, ρ = 0.14, n = 205,182). Las dos son binarias, así que r es el coeficiente phi.
- La edad y la hospitalización (tipo de paciente) tienen una asociación débil y se mueven a la par en la Ciudad de México (r = 0.14, ρ = 0.11, n = 205,182).
- La hipertensión y la hospitalización (tipo de paciente) tienen una asociación débil y se mueven a la par en la Ciudad de México (r = 0.12, ρ = 0.12, n = 205,182). Las dos son binarias, así que r es el coeficiente phi.
- La diabetes y la hospitalización (tipo de paciente) tienen una asociación débil y se mueven a la par en la Ciudad de México (r = 0.11, ρ = 0.11, n = 205,182). Las dos son binarias, así que r es el coeficiente phi.

### 60 años y más

- La edad y la hospitalización (tipo de paciente) tienen una asociación moderada y se mueven a la par en las personas de 60 años y más (r = 0.33, ρ = 0.30, n = 88,324).
- El número de comorbilidades y la hospitalización (tipo de paciente) tienen una asociación débil y se mueven a la par en las personas de 60 años y más (r = 0.26, ρ = 0.25, n = 88,324).
- La enfermedad renal crónica y la hospitalización (tipo de paciente) tienen una asociación débil y se mueven a la par en las personas de 60 años y más (r = 0.20, ρ = 0.20, n = 88,324). Las dos son binarias, así que r es el coeficiente phi.
- La diabetes y la hospitalización (tipo de paciente) tienen una asociación débil y se mueven a la par en las personas de 60 años y más (r = 0.17, ρ = 0.17, n = 88,324). Las dos son binarias, así que r es el coeficiente phi.
- La hipertensión y la hospitalización (tipo de paciente) tienen una asociación débil y se mueven a la par en las personas de 60 años y más (r = 0.16, ρ = 0.16, n = 88,324). Las dos son binarias, así que r es el coeficiente phi.

## 5. Antecedentes asociados entre sí

Pares de antecedentes con |r| de 0.3 o más. Si dos variables se mueven juntas, el modelo
puede repartir su efecto entre ellas, y sus coeficientes se leen con cuidado.

### Nacional

- La hipertensión y el número de comorbilidades tienen una asociación fuerte y se mueven a la par en todo el país (r = 0.72, ρ = 0.68, n = 876,377).
- La diabetes y el número de comorbilidades tienen una asociación fuerte y se mueven a la par en todo el país (r = 0.65, ρ = 0.56, n = 876,377). Con rangos (Spearman) la asociación es más débil. Pearson pesa más los valores extremos, así que la asociación se concentra en ellos (por ejemplo, en las edades más altas) y no en un aumento parejo.
- La obesidad y el número de comorbilidades tienen una asociación fuerte y se mueven a la par en todo el país (r = 0.55, ρ = 0.56, n = 876,377).
- La diabetes y la hipertensión tienen una asociación moderada y se mueven a la par en todo el país (r = 0.39, ρ = 0.39, n = 876,377). Las dos son binarias, así que r es el coeficiente phi.
- La edad y la hipertensión tienen una asociación moderada y se mueven a la par en todo el país (r = 0.34, ρ = 0.32, n = 876,377).
- La edad y el número de comorbilidades tienen una asociación moderada y se mueven a la par en todo el país (r = 0.33, ρ = 0.31, n = 876,377).
- La enfermedad renal crónica y el número de comorbilidades tienen una asociación moderada y se mueven a la par en todo el país (r = 0.30, ρ = 0.20, n = 876,377). Con rangos (Spearman) la asociación es más débil. Pearson pesa más los valores extremos, así que la asociación se concentra en ellos (por ejemplo, en las edades más altas) y no en un aumento parejo.

### Ciudad de México

- La hipertensión y el número de comorbilidades tienen una asociación fuerte y se mueven a la par en la Ciudad de México (r = 0.71, ρ = 0.66, n = 205,182). Con rangos (Spearman) la asociación es más débil. Pearson pesa más los valores extremos, así que la asociación se concentra en ellos (por ejemplo, en las edades más altas) y no en un aumento parejo.
- La diabetes y el número de comorbilidades tienen una asociación fuerte y se mueven a la par en la Ciudad de México (r = 0.63, ρ = 0.55, n = 205,182). Con rangos (Spearman) la asociación es más débil. Pearson pesa más los valores extremos, así que la asociación se concentra en ellos (por ejemplo, en las edades más altas) y no en un aumento parejo.
- La obesidad y el número de comorbilidades tienen una asociación fuerte y se mueven a la par en la Ciudad de México (r = 0.55, ρ = 0.55, n = 205,182).
- La diabetes y la hipertensión tienen una asociación moderada y se mueven a la par en la Ciudad de México (r = 0.35, ρ = 0.35, n = 205,182). Las dos son binarias, así que r es el coeficiente phi.
- La edad y la hipertensión tienen una asociación moderada y se mueven a la par en la Ciudad de México (r = 0.32, ρ = 0.31, n = 205,182).
- La edad y el número de comorbilidades tienen una asociación moderada y se mueven a la par en la Ciudad de México (r = 0.31, ρ = 0.30, n = 205,182).

### 60 años y más

- La hipertensión y el número de comorbilidades tienen una asociación fuerte y se mueven a la par en las personas de 60 años y más (r = 0.75, ρ = 0.79, n = 88,324).
- La diabetes y el número de comorbilidades tienen una asociación fuerte y se mueven a la par en las personas de 60 años y más (r = 0.69, ρ = 0.68, n = 88,324).
- La obesidad y el número de comorbilidades tienen una asociación moderada y se mueven a la par en las personas de 60 años y más (r = 0.47, ρ = 0.41, n = 88,324). Con rangos (Spearman) la asociación es más débil. Pearson pesa más los valores extremos, así que la asociación se concentra en ellos (por ejemplo, en las edades más altas) y no en un aumento parejo.
- La diabetes y la hipertensión tienen una asociación moderada y se mueven a la par en las personas de 60 años y más (r = 0.38, ρ = 0.38, n = 88,324). Las dos son binarias, así que r es el coeficiente phi.
- La enfermedad renal crónica y el número de comorbilidades tienen una asociación moderada y se mueven a la par en las personas de 60 años y más (r = 0.37, ρ = 0.27, n = 88,324). Con rangos (Spearman) la asociación es más débil. Pearson pesa más los valores extremos, así que la asociación se concentra en ellos (por ejemplo, en las edades más altas) y no en un aumento parejo.
- La enfermedad cardiovascular y el número de comorbilidades tienen una asociación moderada y se mueven a la par en las personas de 60 años y más (r = 0.36, ρ = 0.28, n = 88,324). Con rangos (Spearman) la asociación es más débil. Pearson pesa más los valores extremos, así que la asociación se concentra en ellos (por ejemplo, en las edades más altas) y no en un aumento parejo.
