# Paso 1 · Buscador (08/12/2026)

He rellenado la ficha `trabajo/renovar-dni-espana/ficha.md`. De los 25 datos, quedan 21 filas con `Coinciden: sí`, 8 con una sola fuente, 1 fallo, 1 negativa y 7 puntos sin confirmar (dos datos enteros y cinco partes de datos). No he ejecutado `comprobar.py`. El hook vigilante dejó pasar todas las direcciones salvo una que llevaba mal escrita (sin «www.»); la corregí.

**Fuentes que no pude abrir**
- **Ministerio del Interior, página de tasas del DNI:** 403 también hoy, en las versiones es, gl e `index.html`. Las otras páginas de interior.gob.es que intenté dieron también 403: documentación necesaria, cómo obtener su DNI y las notas de prensa sobre VIDOC y sobre el aniversario del RD 255/2025.
- **citapreviadnie.es:** la portada salió vacía y `/citaPreviaDniExp/` dio 404.
- Las sustituí por el BOE (Ley 84/1978, Real Decreto 255/2025, Ley 19/2021, Ley Orgánica 4/2015 y Real Decreto 896/2003), por dnielectronico.es (Policía Nacional), por lamoncloa.gob.es, por Exteriores (consulado de Houston), por administracion.gob.es y por one.gob.es.

**Hay que cambiar el plan.** El Real Decreto 1553/2005 está derogado desde el 02/04/2025. Ahora rige el Real Decreto 255/2025, y para los mayores de 70 ya no dice «permanente». Dice «Más de diez años», consignando una fecha. Lo confirman dos fuentes.

**Con `Coinciden: sí` (21 filas):**
- [1] La tasa es de 12 € (Ley 84/1978, art. 6).
- [2] La pérdida o el robo pagan la tasa general. Ojo: es la regla general sin excepción para ese caso; ninguna fuente dice «el duplicado cuesta 12 €».
- [3] y [4] El cambio de domicilio y el de otros datos son gratis solo con el DNI en vigor.
- [5a] La familia numerosa paga 0 €.
- [6] La exención del ingreso mínimo vital vale para menores de 14 años de una unidad de convivencia que lo «solicite», no que lo cobre.
- [8] En la oficina se paga en efectivo o con tarjeta.
- [9] Se puede pagar online con tarjeta al pedir la cita.
- [10a] Para la renovación ordinaria hacen falta el DNI anterior y una foto.
- [10b] Solo las oficinas que tienen el equipo pueden hacer la foto.
- [11a] La foto es de 32 x 26 mm con fondo blanco.
- [12a] El empadronamiento no puede tener más de 3 meses.
- [13] El certificado del Registro Civil no puede tener más de 6 meses.
- [14] En caso de pérdida o robo hace falta denuncia, y se puede poner en la propia oficina.
- [15a] El menor va acompañado de quien tenga la patria potestad o la tutela.
- [16] Se puede renovar en los últimos 180 días de vigencia.
- [17] La vigencia por edades.
- [18a] La cita se pide en citapreviadnie.es.
- [18b] La cita también se pide en el 060. Una fuente es de 2015 y la otra no tiene fecha y además da el 902 247 364.
- [20] Desde el extranjero no se puede: solo en España. El RD 255/2025 permite expedirlo en consulados, pero Exteriores decía el 08/05/2025 que ningún consulado tenía medios. No encontré nada de 2026 que lo cambie.
- [21a] El DNI digital solo existe si el físico está vigente, y caduca con él.

**Con una sola fuente (8):**
- [5b] Cómo se acredita la familia numerosa.
- [11b] La antigüedad máxima de 2 años de la foto: la da la Policía; el RD solo dice «reciente».
- [12b] El volante no hace falta si no te opones a que lo consulten.
- [15b] El documento que lleva quien acompaña al menor.
- [21b] MiDNI no sustituye al DNI físico.
- [21c] Al renovar el físico hay que volver a activar el digital.
- [22a] DNI y pasaporte en el acto: solo en los vehículos VIDOC.
- [22b] La foto del pasaporte tiene los mismos requisitos que la del DNI.

**Fallo del buscador (1):**
- [7] La lista de exenciones no coincide. La Ley 84/1978 incluye los Padrones Municipales de Beneficencia y la página de la Policía no. A la vez, el ingreso mínimo vital aparece en la Policía y en la Ley 19/2021, pero no en el texto consolidado de la Ley 84/1978.

**Negativa (1):**
- [25] No encontré ninguna sanción específica por llevar el DNI caducado. Constan las infracciones leves (art. 37.10 y 37.11 de la Ley Orgánica 4/2015, multa de 100 a 600 €) como contexto. Si llevarlo caducado entra en el 37.10 es interpretación: ninguna fuente oficial lo dice.

**Sin confirmar (7):**
- [1, parte] Si la tasa se ha actualizado para 2026.
- [9, parte] Si el pago online exige certificado digital. Un resumen de WebSearch decía que la página de Interior lo exige, pero esa página dio 403, así que no cuenta como fuente.
- [18, parte] Si te atienden sin cita.
- [19] Si el DNI se entrega en el acto en las oficinas fijas.
- [22, parte] DNI y pasaporte en la misma cita en una oficina fija.
- [23] El precio de las fotos y si hay cabinas gratuitas.
- [24] El coste del empadronamiento: depende de cada ayuntamiento.

**Avisos para el verificador:**
- WebFetch corta las citas literales a unos 125 caracteres, así que van troceadas.
- Las citas de [15b] y de los artículos 4.2 y 6.2.d de la Ley 84/1978 me llegaron en parte parafraseadas.
- En [18b] y [20] las fuentes son de 2015 y de 2025.
- Tres pares de fuentes son dos páginas distintas del mismo sitio, dnielectronico.es: [8], [9] y [18a].
