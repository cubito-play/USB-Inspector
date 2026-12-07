# USB Inspector

Ferramenta de linha de comando, somente leitura, para inventariar dispositivos
USB e unidades montadas no Windows, analisar diretórios escolhidos pelo usuário
e gerar relatórios JSON e TXT. Usa apenas a biblioteca padrão do Python e
Windows PowerShell/CIM.

## Requisitos

- Windows com Windows PowerShell (`powershell.exe`) e cmdlets CIM disponíveis.
- Python 3.10 ou superior.

## Uso

Na pasta do projeto, execute:

```powershell
python -m usb_inspector
```

Também é possível executar diretamente o arquivo da interface:

```powershell
python .\usb_inspector\cli.py
```

Isso gera inventários de dispositivos USB e unidades removíveis/fixas na pasta
`reports`. Para também analisar um ou mais diretórios, informe cada caminho:

```powershell
python -m usb_inspector --path "E:\Documentos" --path "C:\Dados"
```

Para escolher outra pasta de saída:

```powershell
python -m usb_inspector --path "E:\Documentos" --output-dir "C:\Relatorios"
```

A análise de arquivos não é iniciada automaticamente em todas as unidades. Os
caminhos analisados são sempre informados explicitamente com `--path`. O
relatório registra caminhos, nomes, extensões, tamanho, datas de criação e
modificação, atributos básicos e eventuais erros de leitura; o conteúdo dos
arquivos não é aberto.

## Testes

```powershell
python -m unittest discover -s tests -v
```
