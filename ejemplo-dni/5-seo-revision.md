## Revisión SEO de trabajo/renovar-dni-espana/articulo.md (08/12/2026)

Archivos leídos: trabajo/renovar-dni-espana/ficha.md, articulo.md y 4-escritor.md, más config.json. No he editado el artículo.

### Lo que cumple
- **Título y primera frase:** responden a «cuánto cuesta renovar el DNI» y dicen «España», como pedía el plan para que no se mezcle con Argentina ni Perú. La primera frase da los 12 euros. El título no promete nada que el cuerpo no dé, «en 2026» incluido: el cuerpo explica qué se sabe del importe en 2026.
- **Secciones:** están todas las del plan. Las variantes («tasa DNI», «requisitos», «documentación») quedan cubiertas sin forzarlas.
- **Huecos:**
  - Hueco 1 (cómo se paga): cubierto con tabla y fuente.
  - Hueco 2 (si vives fuera): cubierto y resuelto con fuentes oficiales fechadas.
  - Hueco 3 (MiDNI): cubierto.
  - Hueco 5 (tabla por caso): cubierto.
  - Hueco 4 (lo que pagas en total): flojo, ver E2.
- **Líneas del plan marcadas [desfasado]:**
  - Línea 28: la vigencia para mayores de 70 ya no es «permanente» según el RD 255/2025. Ahí sí había un hueco de actualidad que el plan no vio. El texto lo cubre bien con la aclaración bajo la tabla de vigencias.
  - Línea 36 (cita por teléfono): no da ningún número. Correcto.
  - Línea 40 (DNI y pasaporte en la misma cita): esa pregunta se cambió por la de la foto del pasaporte. Correcto.
- **Abuso de contenido a escala:** no aplica. Es una sola página hecha a mano, con fuentes primarias y fechas, y no es una plantilla repetida.
- **Contenido útil:** aporta algo que no tienen los de arriba en WebSearch (08/12/2026). Resuelve con la fuente oficial lo que #3, #4, #5, #6 y #7 se contradicen sobre el pago y sobre renovar desde el extranjero, y separa lo confirmado de lo no confirmado. No parece hecho deprisa.

### A. Lo que afecta a datos

**D1. Fila «Pérdida, robo o deterioro» de la tabla.**
- Texto: «12 euros | No tiene tasa propia: se paga la general, porque ninguna de las exenciones encontradas cubre estos casos».
- Problema: parece que una familia numerosa paga el duplicado. Según el dato [5a], su exención vale «para cualquier expedición del DNI». El dato [2] solo dice que perder el DNI no da derecho a una exención por sí mismo.
- Qué hace falta: poner en «Condición» «Salvo que tengas alguna exención (por ejemplo, familia numerosa)», como en las filas de caducidad y de primera vez, y cambiar la explicación por «perderlo no te exime de pagar».

**D2. MiDNI.**
- Texto: «la app MiDNI, que es gratuita y de la Policía Nacional» y «Solo funciona si tienes el DNI físico en vigor».
- Problema: que la app es «de la Policía Nacional» no tiene cita literal en la ficha (la cita de La Moncloa solo dice «libre y gratuita»). Además, falta una condición que sí está en la fuente: que «sus certificados electrónicos [estén] activos».
- Qué hace falta: o el buscador trae una cita que diga quién publica la app, o se quita «y de la Policía Nacional». Y añadir lo de los certificados activos.

**D3. «Si vives fuera de España».**
- Texto: «los consulados decían después que aún no era posible».
- Problema: la ficha tiene dos consulados, no todos. El de Stuttgart habla de su propio consulado y de que el servicio está «en fase de desarrollo».
- Qué hace falta: «dos consulados (Houston y Stuttgart) decían después…».

**D4. «Cómo pedir la cita», por teléfono.**
- Texto: «ninguna con fecha reciente» y «Comprueba el número en la propia web de cita previa».
- Problemas:
  - La primera frase es imprecisa: según [18b], una fuente es de 2015 y la otra no tiene fecha.
  - La segunda da a entender que citapreviadnie.es publica un teléfono, y eso no se ha visto: WebFetch no pudo leer esa web.
- Qué hace falta: «una es de 2015 y la otra no tiene fecha» y algo como «si necesitas un teléfono, búscalo en la web oficial de cita previa», sin dar por hecho que lo tenga.

**D5. «Lo que pagas en total»: falta el certificado del Registro Civil.**
- Problema: quien cambia de datos de filiación tiene que llevar ese certificado (dato [13]), y su coste no aparece en la tabla. El plan hablaba de «tasa + foto + certificados», pero mi lista de datos solo pedía el empadronamiento ([24]). Es un fallo del plan, no del escritor.
- Qué hace falta: un dato nuevo para el buscador: «si el certificado del Registro Civil que se pide para el cambio de filiación es gratuito o tiene tasa, según fuente oficial». Si no se confirma, se pone como fila «no confirmado».

### B. Lo que es de estructura o redacción

**E1. «Cómo se paga» no cumple lo que prometía el plan.**
- Texto: «Hay webs que dicen que en la comisaría solo se acepta efectivo. No es lo que dice la Policía Nacional».
- Problema: el plan pedía también «por qué hay webs que dicen otra cosa», y el texto no lo explica. Tampoco dice qué tipo de páginas son ni de cuándo.
- Qué hace falta: o se añade algo concreto y comprobable, por ejemplo «algunas guías publicadas hace años», sin nombrar a nadie ni afirmar más de lo que se sabe, o se da por cerrado con lo que dice la fuente oficial. Lo que no vale es dejar la promesa a medias.

**E2. «Lo que pagas en total» es la sección más floja: el hueco 4 casi no se cubre.**
- Problema: la tabla repite la tasa y luego pone «no hemos encontrado» y «depende». No hay ningún total «según tu caso», que era lo que prometía el plan.
- Qué hace falta: rehacerla por casos, solo con lo que ya está verificado. Por ejemplo:
  - Renovación normal: 12 € + la foto, si tu oficina no la hace.
  - Cambio de domicilio con el DNI en vigor: 0 € + el volante (precio según el ayuntamiento), o nada si se consulta el padrón.
  - Cambio de filiación: 0 € + el certificado (ver D5).
  - Familia numerosa: 0 €.
- Si no se rehace, conviene meterla en la primera tabla y quitar el H2, para que el título de la sección no prometa más de lo que da.

**E3. «Gratis» y «0 euros» mezclados en la primera tabla.**
- Problema: la fila de familia numerosa pone «0 euros» y las demás exentas ponen «Gratis».
- Qué hace falta: usar una sola forma en toda la tabla.

**E4. Medidas de la foto escritas de dos maneras.**
- Problema: «32 por 26 milímetros» en «Qué llevar» y «32 x 26 milímetros» en las preguntas frecuentes.
- Qué hace falta: escribirlas igual en los dos sitios.

**E5. Menores: la frase es confusa.**
- Texto: «acompañados de quien tenga la patria potestad o la tutela, la medida de apoyo, o de una persona apoderada por ellos».
- Problema: «la medida de apoyo» no se entiende sin contexto, y «por ellos» no deja claro a quién se refiere.
- Qué hace falta: algo como «de su padre, madre o tutor (o de quien tenga una medida de apoyo), o de una persona a la que estos hayan autorizado». Sin cambiar el dato.

**E6. La fila «Primera vez» va sin documentación.**
- Problema: el lector que llega por esa fila no encuentra qué llevar, porque «Qué llevar» solo trata la renovación. El escritor ya lo avisa.
- Qué hace falta: o quitar la fila, porque la búsqueda objetivo es «renovar», o pedir al buscador la documentación de la primera expedición y añadir un bloque breve. Recomiendo quitarla o dejarla con «documentación aparte, no tratada aquí».

**E7. Fiabilidad según Google («quién, cómo, por qué»): no hay enlaces ni autor.**
- Problema: el texto nombra las fuentes (BOE, dnielectronico.es, ONE, La Moncloa, consulados) pero no las enlaza, y no dice quién lo escribe. Las preguntas de Google sobre contenido fiable valoran que las fuentes se puedan comprobar y que se vea quién está detrás.
- Qué hace falta:
  - Enlazar al menos las páginas de la Ley 84/1978 y del RD 255/2025 en el BOE, la página de tasas de la Policía (REF_480), la de documentación (REF_420) y las notas de La Moncloa y de los consulados.
  - Añadir autoría o una línea sobre cómo se hizo el texto, junto a la nota final de fecha.

### Aparte, no es del artículo
En config.json, el campo `lector` sigue con el texto de la plantilla. El escritor ya lo avisa. Conviene rellenarlo antes de la próxima pieza.

RECUENTO: 12 para cambiar
