# Teoría: E91 y por qué detecta al espía

Las referencias [n] son las del guion del trabajo y están al final.

## 1. Piezas

**El problema.** El cifrado de un solo uso es perfecto si la clave es aleatoria, tan larga como el mensaje y no se reutiliza [1]. Falta repartirla.

**No clonación [2].** Si existiera un unitario $U$ con $U|\psi\rangle|0\rangle=|\psi\rangle|\psi\rangle$ para todo $\psi$, al conservar productos escalares daría $\langle\psi|\phi\rangle=\langle\psi|\phi\rangle^2$, que solo vale para estados iguales u ortogonales. Eva no puede copiar el qubit y guardarse la copia: tiene que interactuar con el original.

**Singlete.** La fuente emite

$$|\Psi^-\rangle=\tfrac{1}{\sqrt2}(|01\rangle-|10\rangle)$$

Si Alice mide en la dirección $a$ y Bob en $b$ (plano XZ de la esfera de Bloch), la media del producto de resultados $\pm1$ es

$$E(a,b)=-\cos(a-b)$$

Con $a=b$ siempre salen opuestos: Bob invierte su bit y comparten clave.

**Desigualdad CHSH [5].** Si los resultados $A_1,A_3,B_1,B_3=\pm1$ estuvieran fijados de antemano,

$$A_1(B_1-B_3)+A_3(B_1+B_3)=\pm2$$

porque uno de los paréntesis vale 0 y el otro $\pm2$. Promediando, $|S|\le2$. La mecánica cuántica llega a $2\sqrt2$.

## 2. El protocolo [4]

| | 1 | 2 | 3 |
|---|---|---|---|
| Alice | 0° | 45° | 90° |
| Bob | 45° | 90° | 135° |

1. La fuente reparte un singlete por ronda.
2. Cada uno mide en una de sus tres direcciones, al azar.
3. Publican las direcciones, no los resultados.
4. Direcciones iguales ($a_2b_1$, $a_3b_2$; 2/9 de las rondas): **clave**.
5. Las cuatro de CHSH ($a_1b_1,a_1b_3,a_3b_1,a_3b_3$; 4/9): publican resultados y calculan

$$S=E(a_1,b_1)-E(a_1,b_3)+E(a_3,b_1)+E(a_3,b_3)$$

   Sin espía, $S=-4\cos45°=-2\sqrt2$. El 3/9 restante se descarta.

## 3. Demostración: el espía baja $S$

**Simplificar $S$.** $a_1$ es Z, $a_3$ es X, $b_1=(Z+X)/\sqrt2$ y $b_3=(X-Z)/\sqrt2$. Entonces $b_1-b_3=\sqrt2\,Z$, $b_1+b_3=\sqrt2\,X$ y

$$S=\sqrt2\,\big(\langle Z\otimes Z\rangle+\langle X\otimes X\rangle\big)$$

**Cota para cualquier medida de Eva.** Tras medir Eva un qubit del par, el estado es separable: una mezcla de productos con vectores de Bloch $\vec u,\vec v$. En cada producto

$$|u_zv_z+u_xv_x|\le|\vec u||\vec v|\le1\;\Rightarrow\;|S|\le\sqrt2<2\qquad\blacksquare$$

El límite $2$ es el que no exige confiar en los aparatos; con estas medidas, un espía que mide todo se queda en $\sqrt2$.

**Valor exacto.** Si Eva mide el qubit de Bob en el ángulo $\varphi$, $E(a,b)=-\cos(a-\varphi)\cos(\varphi-b)$, y $|S|=\sqrt2(\cos^2\varphi+\sin^2\varphi)=\sqrt2$. No depende de $\varphi$: **no hay ángulo con el que se esconda**.

**Espía parcial.** Si solo intercepta una fracción $f$,

$$|S|=2\sqrt2(1-f)+\sqrt2 f=\sqrt2\,(2-f)$$

Baja de 2 solo si $f>2-\sqrt2\approx0{,}586$.

> **Matiz sobre el guion.** «Si alguien mide, $|S|\le2$» vale si intercepta todo. Interceptando menos del 58,6 % se sigue violando CHSH aunque Eva conozca parte de la clave. La implicación correcta es: $|S|\le2\Rightarrow$ no hay seguridad. $|S|>2$ por sí solo no basta.

**Errores (QBER).** En una dirección de clave $\theta$, el error es $\tfrac12\sin^2(\theta-\varphi)$. Eligiendo entre las bases de Bob al azar, Eva produce 5/24 ≈ 20,8 %. Con $\varphi=67{,}5°$, en medio de las dos direcciones de clave (45° y 90°), solo $\tfrac12\sin^2 22{,}5°\approx7{,}3\,\%$.

## 4. ¿Cuándo aceptar la clave?

Lo que sabe Eva se acota con $S$, y lo que cuesta corregir errores con el QBER $Q$. Cota asintótica independiente del dispositivo [7]:

$$r\ge1-h(Q)-h\!\left(\frac{1+\sqrt{(S/2)^2-1}}2\right)$$

con $h$ la entropía binaria. El código acepta si $r>0$ y $|S|$ supera 2 en más de $3\sigma$. No se implementan la corrección de errores ni la amplificación de privacidad que extraerían esos $r$ bits.

## 5. Ruido frente a espía

Un canal que contrae los ejes X y Z de Bob por $t_x,t_z$ da $|S|=\sqrt2(t_x+t_z)$:

| Canal | $t_x$ | $t_z$ | $\lvert S\rvert=2$ en | $r=0$ en |
|---|---|---|---|---|
| Despolarizante | $1-p$ | $1-p$ | p = 0,293 | p = 0,143 |
| Bit-flip | $1$ | $1-2p$ | p = 0,293 | p = 0,180 |
| Phase-flip | $1-2p$ | $1$ | p = 0,293 | p = 0,121 |
| Amortiguamiento | $\sqrt{1-p}$ | $1-p$ | p = 0,376 | p = 0,199 |

Con $S$ y $Q$ **no se puede distinguir en general** espía de ruido: un espía parcial al azar sigue casi la misma curva que el ruido despolarizante. Tampoco hace falta: toda degradación se atribuye a Eva y se aborta si $r=0$.

## 6. E91 y BB84

| | BB84 [3] | E91 [4] |
|---|---|---|
| Recurso | qubits sueltos | pares entrelazados |
| Quién fija el bit | Alice, al preparar | nadie hasta medir |
| Rondas útiles para clave | 1/2 | 2/9 |
| Prueba de seguridad | QBER | CHSH (y QBER) |
| QBER con intercepción total | 25 % | 7,3 % a 20,8 %, según el ángulo de Eva |
| Confianza en los aparatos | necesaria | camino hacia DI-QKD |

El espía a 67,5° muestra por qué importa CHSH: acierta el 96,3 % de los bits de Bob y deja un QBER por debajo del 11 %, el umbral habitual de BB84. Mirando solo errores pasaría; $|S|=\sqrt2$ lo delata. La contrapartida es que E91 aprovecha menos rondas.

## 7. Futuro

Con DI-QKD [7] la violación de Bell certifica la clave sin confiar en los aparatos, pero exige detectores muy eficientes y poco ruido. Repartir entrelazamiento a distancia es también la base del internet cuántico [8].

## Referencias

1. Shannon (1949). *Communication theory of secrecy systems*. doi:10.1002/j.1538-7305.1949.tb00928.x
2. Wootters y Zurek (1982). *A single quantum cannot be cloned*. doi:10.1038/299802a0
3. Bennett y Brassard (2014). *Quantum cryptography: Public key distribution and coin tossing*. doi:10.1016/j.tcs.2014.05.025
4. Ekert (1991). *Quantum cryptography based on Bell's theorem*. doi:10.1103/PhysRevLett.67.661
5. Clauser, Horne, Shimony y Holt (1969). *Proposed experiment to test local hidden-variable theories*. doi:10.1103/PhysRevLett.23.880
6. Gisin, Ribordy, Tittel y Zbinden (2002). *Quantum cryptography*. doi:10.1103/RevModPhys.74.145
7. Acín et al. (2007). *Device-independent security of quantum cryptography against collective attacks*. doi:10.1103/PhysRevLett.98.230501
8. Kimble (2008). *The quantum internet*. Nature 453, 1023–1030.
