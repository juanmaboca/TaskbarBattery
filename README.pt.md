# TaskbarBattery

[English](README.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · **Português**

**A bateria dos seus periféricos, na barra de tarefas do Windows.**

Criado por **juanmaboca** com o **Claude**.

## Demonstração

![TaskbarBattery](docs/demo.gif)

## O que faz
- Mostra a bateria dos seus periféricos na barra de tarefas
- Percentagem de bateria e um ícone de carregamento enquanto carrega
- Um X vermelho quando não há dados
- O ícone desaparece ao desligar o periférico ou o respetivo recetor
- Deteta automaticamente novos periféricos; há também um botão para atualizar, se for preciso
- Nome e bateria ao passar o rato por cima
- Escolher que periféricos mostrar

## Instalação
1. Transfira o `TaskbarBattery-Setup.exe` em **Releases**.
2. Execute-o e escolha o idioma, a pasta, o ícone no ambiente de trabalho e o arranque com o Windows.
3. O instalador não está assinado: se aparecer "O Windows protegeu o seu PC", clique em
   **Mais informações → Executar mesmo assim**, apenas se o transferiu deste repositório.

Não é necessário instalar o Python.

## Utilização
| Ação | Resultado |
|---|---|
| Passar o rato sobre um ícone | Nome e bateria |
| Botão direito → Personalizar | Escolher periféricos, percentagem e atualizar |
| Botão direito → Definições | Idioma e arranque com o Windows |
| Botão direito → Sair | Fechar a aplicação |

## Compatibilidade
Cada fabricante comunica a bateria de forma diferente e esta aplicação não foi testada com muitas marcas. Se não conseguir ver a bateria de uma marca específica, deixe um comentário ou um issue.

| Periférico | Estado |
|---|---|
| Auscultadores HyperX Cloud III S Wireless | Testado: bateria e carregamento |
| Rato Razer DeathAdder V3 HyperSpeed | Testado: bateria e carregamento |
| Rato MCHOSE K7 Ultra | Testado: bateria e carregamento |
| Outros periféricos e marcas | Por testar |

Dois dispositivos exatamente do mesmo modelo aparecem como um só.

## Privacidade
A única ligação à internet é ao GitHub, para procurar e transferir atualizações. Guarda as suas opções no registo do Windows, em
`HKEY_CURRENT_USER\Software\TaskbarBattery`.

## Adicionar o seu periférico
Abra um issue com a marca, o modelo e os códigos VID e PID
(Gestor de Dispositivos → Propriedades → Detalhes → IDs de hardware).

## Executar a partir do código
Windows e Python 3.12:

    pip install -r requirements.txt
    python taskbar_battery.py

## Criar o instalador
1. Instale o [NSIS](https://nsis.sourceforge.io).
2. Crie uma pasta `runtime/` com o Python 3.12 para Windows, Tk e as
   dependências de `requirements.txt` (Tcl/Tk em `runtime/Library/`).
3. Execute `makensis -INPUTCHARSET UTF8 setup.nsi`.

## Aviso
Esta aplicação é fornecida "tal como está", sem garantias. A utilização é por sua conta e risco.
O autor não é responsável por erros, leituras de bateria incorretas ou danos decorrentes
da sua utilização, na medida permitida por lei.

## Licença
[MIT](LICENSE) © 2026 juanmaboca. O Python e as bibliotecas incluídas no instalador têm as suas próprias licenças: ver
[THIRD_PARTY_LICENSES.txt](THIRD_PARTY_LICENSES.txt).

## Créditos
- [MchoseBatteryTray](https://github.com/HifumiDaisuki01/MchoseBatteryTray) (MIT): MCHOSE
- [OpenRazer](https://github.com/openrazer/openrazer): protocolo de bateria dos ratos
- [HeadsetControl](https://github.com/Sapd/HeadsetControl) e o respetivo
  [issue #486](https://github.com/Sapd/HeadsetControl/issues/486): protocolo dos auscultadores

As marcas pertencem aos respetivos proprietários. Projeto independente, sem relação com elas e sem garantias.
