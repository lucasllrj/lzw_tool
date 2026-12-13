# lzw_tool

**Componentes da equipe:**

Lucas Rios Julho, 221215974

## Compilação e execução

Com o terminal na pasta do projeto, executar uma vez:

```
make
```

Uso:

```
./lzw_tool [--debug] <--com|--desc> <arquivo_entrada> <arquivo_saida>
```

Exemplos:

```
./lzw_tool --com original.txt comprimido.lzw         # comprime
./lzw_tool --desc comprimido.lzw restaurado.txt      # descomprime
./lzw_tool --debug --com original.txt comprimido.lzw # comprime e imprime o debug
```

## Versão implementada

- Linguagem: Python 3.12, usando apenas a biblioteca padrão

* Nenhum módulo de compressão pronto (como zlib, gzip, bz2 ou lzma) foi utilizado para a implementação do LZW
* Versão com largura fixa de 12 bits, nos quais cabem 4096 códigos numerados de 0 a 4095. Os 256 primeiros (0 a 255) representam os bytes isolados, cada um com o valor do próprio byte. Os outros 3840 são dedicados às sequências aprendidas durante a compressão.
* Os valores descritos acima estão definidos  em   `constantes.py`

## Estrutura de dados usada na compressão

- O arquivo `compressor.py` contém a compressão dos arquivos com LZW, na função `comprimir`.
- Essa função usa um dicionário do Python (`dict`), que é uma tabela hash: busca e insere em tempo O(1) esperado.
- Cada entrada é identificada pelo par (código do prefixo, byte), e não pela sequência inteira. Assim, cada busca custa o mesmo, qualquer que seja o tamanho da sequência.
- Exemplo, ao comprimir `ABABABA`:
  - `AB` é guardado como (65, 'B') e recebe o código 256;
  - `BA` é guardado como (66, 'A') e recebe o código 257;
  - `ABA` é guardado como (256, 'A') e recebe o código 258: o prefixo `AB` entra pelo seu código, 256, e não como texto.
- O valor guardado é o código da sequência (de 256 a 4095).
- Os códigos de 0 a 255 não são guardados: o código de um byte isolado é o próprio byte.
- Quando o dicionário enche, ele é esvaziado (`clear`) e volta a aprender a partir do 256.
- Com `--debug`, o debug.py mantém uma tabela própria: uma lista indexada pelo código, montada a partir dos pares (prefixo, byte), que traduz cada código para a sequência que ele representa. Sem --debug, essa tabela não existe e a compressão guarda só números.

## Estrutura de dados usada na descompressão

- O arquivo `descompressor.py` contém a descompressão, na função `descomprimir`.
- Essa função usa um vetor (a lista do Python, `list`), em que a posição é o código: `tabela[256]` é a sequência do código 256. O acesso é direto, em tempo O(1).
- Os códigos são criados em ordem a partir do código 256, então cada código novo é simplesmente a próxima posição do vetor.
- Cada posição guarda a sequência completa de bytes, e não o par (prefixo, byte).
- Caso KwKwK: quando o código lido ainda não existe no vetor (é exatamente o próximo código a ser criado), a sequência é montada como a anterior seguida da primeiro byte da anterior: `anterior + anterior[:1]`. Se o código lido for maior que esse, o arquivo está malformado e o programa para com erro.
- Exemplo, ao descomprimir `65 66 256 258`:
  - ao ler 66, guarda `AB` na posição 256;
  - ao ler 256, guarda `BA` na posição 257;
  - ao ler 258, que ainda não existe (caso KwKwK), monta `ABA` a partir da sequência anterior e guarda na posição 258.
- Quando o vetor enche, as posições de 256 a 4095 são apagadas e ele volta a aprender a partir do 256.
- Com `--debug`, o debug.py mantém uma cópia da mesma estrutura: uma lista indexada pelo código, com a sequência de cada entrada. Cada passo mostra o código lido, a sequência escrita e a nova entrada, e marca o caso KwKwK.

## estratégia de tratamento do dicionário cheio

- Estratégia adotada: reset. Nela, quando o dicionário chega a 4096 entradas, ele é esvaziado e volta a aprender a partir do código 256.
- A escolha está definida em `lzw_tool` (`ESTRATEGIA = RESET`) e fica registrada no cabeçalho do arquivo comprimido.
- Na compressão, o reset acontece logo depois de criar a entrada 4095.
- Na descompressão, a entrada 4095 é criada um passo depois, ao ler o código seguinte, e o reset acontece nesse momento.
- O código lido nesse momento é sempre um byte isolado (de 0 a 255), que existe nos dois dicionários. Por isso compressão e descompressão continuam sincronizadas.
- O reset adapta o dicionário quando o conteúdo do arquivo muda.
- Com `--debug`, o reset aparece numa linha própria: `dicionário cheio (4096 entradas): reset, próximo código volta a 256`.

## descrição do formato do arquivo comprimido (cabeçalho, ordem dos bits e término)

- O cabeçalho traz informações importantes à compressão e à descompressão. Ele tem o seguinte formato:

| Bytes | Conteúdo | Valor |
| --- | --- | --- |
| 0 a 2 | Identificador do formato | `LZW` (4C 5A 57) |
| 3 | Versão do formato | 1 |
| 4 | Largura dos códigos, em bits | 12 |
| 5 | Estratégia de dicionário cheio | 1 = reset |
| 6 a 13 | Tamanho do arquivo original, em bytes | inteiro de 8 bytes, com o byte mais significativo primeiro |
| 14 em diante | Códigos de 12 bits | — |

- O cabeçalho é montado e conferido em `formato.py`. Um arquivo com identificador, versão, largura ou estratégia diferentes é recusado como malformado.
- Ordem dos bits: MSB primeiro. Cada código de 12 bits é gravado do bit mais significativo para o menos significativo, logo em seguida ao anterior. O empacotamento está em `bits.py`.
- Término: os bits que sobram no último byte são preenchidos com zeros e descartados na leitura, pois não formam um código de 12 bits.
- Ao fim da descompressão, o tamanho restaurado é comparado com o do cabeçalho. Se forem diferentes, o arquivo está cortado ou corrompido, e o programa para com erro.

## tabela de taxas de compressão

- Taxa = tamanho comprimido ÷ tamanho original, contando o cabeçalho de 14 bytes.
- Abaixo de 1, o arquivo diminuiu. Acima de 1, aumentou.
- Os arquivos utilizados e os seus .lzw estão na pasta exemplos.

| Categoria | Arquivo | Original (bytes) | Comprimido (bytes) | Taxa |
| --- | --- | --: | --: | --: |
| Com redundância | `2dejulho.txt` | 1.365 | 860 | 0,630 |
| Já comprimido | `especificacao.pdf` | 72.218 | 101.761 | 1,409 |
| Já comprimido | `logo_ufba.png` | 35.082 | 49.733 | 1,418 |
| Borda | `vazio.txt` | 0 | 14 | – |
| Borda | `um_byte.txt` | 1 | 16 | 16,000 |
| Borda | `repetido.txt` | 100.000 | 685 | 0,007 |

- No texto, que tem redundância, o tamanho cai para 63% do original.
- O PDF e o PNG já são comprimidos por dentro e quase não têm repetições, por isso crescem cerca de 1,4 vez, como o enunciado prevê.
- No arquivo com um único byte repetido, as sequências aprendidas ficam cada vez mais longas, e 100.000 bytes viram 685.
- Nos arquivos muito pequenos, o cabeçalho de 14 bytes domina o tamanho.
