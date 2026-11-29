# Guía rápida en español

[Anti-Hallucination](https://github.com/Jegoba90/anti-hallucination) revisa los
textos que escribe una IA contra tus datos. Le das tus números y el texto, y te
devuelve el texto con las frases que no se sostienen reemplazadas o quitadas,
junto con el motivo de cada decisión.

> **La IA escribió:** «En octubre las ventas subieron un 20 % hasta 1.500
> unidades, gracias a la nueva web.»<br>
> **Tus datos dicen:** 1.240 unidades en septiembre y 1.440 en octubre.<br>
> **Resultado:** el 20 % y las 1.500 unidades no están en tus datos (la suba
> real es de 16,1 %, y la calcula el programa), y «gracias a» afirma una causa
> que tus datos no registran.

No usa otro modelo para juzgar: son reglas en Python que corren en tu
computadora, sin API key.

## Tres formas de probarlo

### 1. En el navegador, sin instalar nada

1. Abre el [notebook en Colab](https://colab.research.google.com/github/Jegoba90/anti-hallucination/blob/main/examples/quickstart.ipynb).
   Alcanza con una cuenta de Google.
2. Elige **Runtime → Run all** (con Colab en español, **Entorno de ejecución →
   Ejecutar todas**) o el botón **▷ Run all**. Si Colab avisa que el notebook no
   lo escribió Google, elige **Run anyway** (**Ejecutar de todos modos**).
3. Lee la salida de **2. Check it**: qué pasó con cada frase y por qué. Para
   probar tu propia frase, cambia el texto de `my_text` en la parte **4** y
   corre esa celda con su botón **▷**.

### 2. Desde Claude, sin programar

Claude Desktop (la aplicación, no la web) o Claude Code usan la herramienta por
ti. Se configura una sola vez:

1. Instala [uv](https://docs.astral.sh/uv/), el programa que descarga y corre el
   servidor. En macOS o Linux, en una terminal:

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

   En Windows, en PowerShell:

   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

2. Conecta el servidor.

   - **Claude Desktop:** abre la configuración desde el menú de la aplicación,
     no desde un chat: en macOS, **Claude → Settings…** en la barra de arriba;
     en Windows, el menú **☰** arriba a la izquierda → **File → Settings**. Ve a
     **Developer → Edit Config**, pega esto en el archivo y guárdalo. Si el
     archivo ya tiene `"mcpServers"`, agrega solo la entrada
     `"anti-hallucination"` dentro. Con Claude en español, los menús pueden
     aparecer traducidos.

     ```json
     {
       "mcpServers": {
         "anti-hallucination": {
           "command": "uvx",
           "args": ["--with", "antihallucination[mcp]", "antihallucination", "mcp"]
         }
       }
     }
     ```

   - **Claude Code:** corre

     ```bash
     claude mcp add --transport stdio --scope user anti-hallucination -- uvx --with "antihallucination[mcp]" antihallucination mcp
     ```

3. Cierra Claude Desktop del todo, desde su menú o la bandeja del sistema y no
   solo la ventana, y vuelve a abrirlo. El servidor aparece en el botón **+**
   del cuadro de chat (**Add files, connectors, and more**) → **Connectors**. En
   Claude Code, `claude mcp list` lo muestra conectado.
4. Pide lo que necesitas con palabras, junto con tus números. Para que escriba
   un texto:

   > Estos son mis números: ventas de septiembre 1.240 unidades, ventas de
   > octubre 1.440 unidades y 37 clientes nuevos en octubre. Usa
   > anti-hallucination para escribir un resumen de dos oraciones para mi
   > equipo.

   Para revisar un texto que ya tienes:

   > Revisa este texto con anti-hallucination contra mis números. Texto: «En
   > octubre las ventas subieron un 20 % hasta 1.500 unidades, gracias a la
   > nueva web.» Mis números: ventas de septiembre 1.240 unidades, ventas de
   > octubre 1.440 unidades.

   Recibes el texto, qué pasó con cada frase y por qué, y un recibo. En una
   prueba con Claude Code, el primer pedido dio «Las ventas pasaron de 1.240
   unidades en septiembre a 1.440 unidades en octubre, una suba de 16,1 %. En
   octubre además se sumaron 37 clientes.», con el 16,1 % calculado por el
   servidor y no por Claude. El segundo marcó «20 %», «1.500» y «gracias a».

**Si el servidor no aparece**, corre en una terminal el mismo comando de la
configuración: `uvx --with "antihallucination[mcp]" antihallucination mcp`. Si
arranca y se queda esperando en silencio, funciona: detenlo con Ctrl+C y
reinicia Claude. Si la terminal no encuentra `uvx`, abre una terminal nueva
después de instalar uv. Si Claude Desktop sigue sin encontrarlo, pon en
`"command"` la ruta completa que imprime `which uvx` (macOS, Linux) o
`where uvx` (Windows). Los registros de Claude Desktop están en
`~/Library/Logs/Claude` en macOS y en `%APPDATA%\Claude\logs` en Windows.

### 3. Desde Python

Con **Python 3.11 o más nuevo**, el ejemplo corre en tu computadora:

```bash
pip install antihallucination
```

```python
from antihallucination import Fact, compose, verify

datos = [
    Fact("ventas", 1250, unit="unidades", subject="ventas"),
    Fact("variacion_ventas", -3.2, unit="%", change=True, subject="ventas"),
]

# Quien escribe usa marcadores; Python pone las cifras.
borrador = "Las ventas cayeron {variacion_ventas:abs} hasta {ventas}. El próximo trimestre será mejor."
resultado = compose(borrador, datos, locale="es")
print(resultado.text)
# Las ventas cayeron 3,2 % hasta 1.250 unidades.

# Revisar un texto que ya tiene sus cifras.
informe = verify("Las ventas subieron un 5 % hasta 1.300 unidades.", datos, locale="es")
print([(hallazgo.check, hallazgo.span) for hallazgo in informe.findings])
# [('unbacked_number', '5 %'), ('unbacked_number', '1.300'), ('direction_contradiction', 'subieron')]
```

La predicción se quita y la caída medida queda. En el segundo texto se marcan
las dos cifras inventadas y la dirección contraria: dice «subieron» y las
ventas cayeron. `resultado.decisions` explica qué pasó con cada frase y
`resultado.receipt` guarda los datos y las decisiones con un resumen SHA-256.

## Tus datos

El programa solo sabe lo que le das: tus cifras (*facts*), textos tuyos que el
informe puede usar tal cual (*labels*) y la frase que va cuando falla una frase
sobre un tema (*fallbacks*). Con Claude, escribes tus números en el chat y
Claude arma esto por ti. En Python y en la línea de comandos, lo escribes tú:

```json
{
  "locale": "es",
  "facts": [
    {"name": "ventas_sep", "value": 1240, "unit": "unidades", "subject": "ventas"},
    {"name": "ventas_oct", "value": 1440, "unit": "unidades", "subject": "ventas"},
    {"name": "variacion_ventas", "compute": "percent_change", "from": "ventas_sep", "to": "ventas_oct", "subject": "ventas"},
    {"name": "clientes_nuevos", "value": 37, "subject": "clientes"}
  ],
  "labels": [{"name": "mes", "text": "octubre"}],
  "fallbacks": {"ventas": "Las ventas fueron {ventas_oct} ({variacion_ventas:signed})."}
}
```

| Campo de un dato | Qué es |
|---|---|
| `name` | Tu nombre para el dato, sin espacios. Los marcadores lo usan: `{ventas_oct}` |
| `value` | El número pelado: `1440`, no `"1.440 unidades"`. Python lo escribe con el formato del texto |
| `unit` | `unidades`, `USD`, `%`, `pp`… |
| `subject` | Qué mide, con las palabras que usa el texto (`"ventas"`), para que «las ventas subieron» se compare con este dato. Una palabra o una lista |
| `change` | `true` cuando el valor ya es una variación, una suba o una caída |
| `decimals` | Cuántos decimales escribe Python |
| `compute`, `from`, `to` | Una variación que calcula el programa a partir de dos datos: `"percent_change"` (porcentaje) o `"difference"` (diferencia). Nadie la escribe a mano |

Guardado como `datos.json`, revisa un texto con
`antihallucination verify texto.txt --data datos.json`. Para «En octubre las
ventas subieron un 20 % hasta 1.500 unidades. Sumamos 37 clientes nuevos.», la
primera frase se reemplaza por «Las ventas fueron 1.440 unidades (+16,1 %).» y
la segunda queda.

Una etiqueta también puede elegirse según umbrales a partir de un dato («caída
leve»), y `sources`, `known_names` y `checks` guardan documentos citados, los
nombres que el texto puede usar y los chequeos que quieras apagar.
[`antihallucination/data.py`](https://github.com/Jegoba90/anti-hallucination/blob/main/antihallucination/data.py)
documenta cada campo. El programa confía en estos valores: hace que el texto
diga lo mismo que tus datos, no que tus datos sean correctos.

### Desde una base de datos o una planilla

El programa no se conecta a nada. Tu código lee las cifras y se las pasa, así
el modelo nunca las toca:

```python
import sqlite3

from antihallucination import Fact, percent_change, verify

db = sqlite3.connect("ventas.db")  # o tu conexión a Postgres, MySQL...
unidades = dict(db.execute("SELECT mes, unidades FROM ventas WHERE mes IN ('2026-09', '2026-10')"))

sep = Fact("ventas_sep", unidades["2026-09"], unit="unidades", subject="ventas")
oct_ = Fact("ventas_oct", unidades["2026-10"], unit="unidades", subject="ventas")
variacion = percent_change("variacion_ventas", sep, oct_, subject="ventas")

informe = verify("En octubre las ventas subieron un 20 % hasta 1.500 unidades.", [sep, oct_, variacion], locale="es")
print([(hallazgo.check, hallazgo.span) for hallazgo in informe.findings])
# [('unbacked_number', '20 %'), ('unbacked_number', '1.500')]
```

Con `write()` en lugar de `verify()`, un modelo escribe el borrador con
marcadores, y las cifras van de tu base al texto sin pasar por el modelo. Sin
programar, exporta la consulta o la planilla a CSV y pégala en el chat con
Claude.

## Lo que no hace

- No sabe si tus datos son correctos: revisa que el texto diga lo mismo que
  ellos.
- Usa reglas y listas de palabras, así que algunas formas de escribir se le
  escapan. Los límites están en
  [Scope and limitations](https://github.com/Jegoba90/anti-hallucination#scope-and-limitations).
- Desde un chat, necesita un asistente que pueda usar servidores MCP locales,
  como Claude Desktop o Claude Code. Si no, se usa desde Python o desde la
  línea de comandos.

## Más información

- El [README](https://github.com/Jegoba90/anti-hallucination#readme), en
  inglés, explica cómo funciona, qué revisa cada chequeo, el servicio HTTP y la
  imagen Docker.
- [Un informe de ventas en español](https://github.com/Jegoba90/anti-hallucination/tree/main/examples/sales),
  con sus datos, un borrador y un texto con cifras.
- ¿Encontraste una frase que no detecta? [Abre un issue](https://github.com/Jegoba90/anti-hallucination/issues/new/choose)
  con un ejemplo corto.
