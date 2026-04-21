# Gesture Control App (Python)

## Descrição

Este projeto é um **aplicativo de controle por gestos usando visão computacional em Python**, criado para facilitar a navegação em plataformas como TikTok sem precisar tocar no teclado.

A ideia é simples: a câmera captura sua mão, o sistema reconhece o gesto e executa uma ação no computador (como mudar vídeo, dar play/pause, etc).

---

## Objetivo

O objetivo principal foi criar uma forma prática de:

* navegar em vídeos (TikTok, Reels, Shorts)
* controlar reprodução de mídia
* alternar janelas
* testar visão computacional aplicada a interação humano-computador

---

## Tecnologias utilizadas

* Python 3.x
* OpenCV (captura de vídeo)
* MediaPipe (detecção de mãos)
* PyAutoGUI (simulação de teclado)

---

## Como funciona

O sistema:

1. Captura a imagem da webcam
2. Detecta as mãos usando MediaPipe
3. Analisa a posição dos dedos
4. Identifica o gesto atual
5. Executa uma ação correspondente no teclado

Também inclui:

* sistema de debounce (evita spam de comandos)
* tempo mínimo de hold (evita falsos positivos)
* suporte para até duas mãos

---

## Gestos disponíveis

| Gesto               | Ação                            |
| ------------------- | ------------------------------- |
| Mão aberta          | Seta para baixo (próximo vídeo) |
| Apenas mindinho     | Seta para cima (voltar vídeo)   |
| Sinal de paz (V)    | Pressiona tecla L               |
| Mindinho + anelar   | Barra de espaço                 |
| Mão fechada (murro) | Play/Pause                      |
| Duas mãos visíveis  | Alt + Tab                       |

---

## Estrutura do projeto

```
/projeto
 ├── main.py
 ├── hand_landmarker.task
 └── README.md
```

---

## Instalação

1. Clone o repositório:

```bash
git clone https://github.com/seu-usuario/seu-repo.git
cd seu-repo
```

2. Instale as dependências:

```bash
pip install opencv-python mediapipe pyautogui
```

---

## Execução

```bash
python main.py
```

Na primeira execução, o modelo do MediaPipe será baixado automaticamente.

---

## Configurações importantes

### Debounce

Define o tempo mínimo entre ações repetidas:

```python
DEBOUNCE = {
    "down": 0.3,
    "up": 0.3,
    "L": 0.5,
    "space": 0.5,
    "playpause": 0.5,
    "alttab": 0.8
}
```

### Hold Time

Tempo que o gesto precisa ser mantido:

```python
HOLD_TIME = {
    "down": 0.2,
    "up": 0.2,
    "L": 0.3,
    "space": 0.3,
    "playpause": 0.4,
    "alttab": 0.1
}
```

---

## Observações

* Funciona melhor com boa iluminação
* Evite fundo muito poluído
* A câmera deve estar estável
* Gestos precisam ser claros para melhor precisão

---

## Limitações

* Pode falhar com baixa iluminação
* Reconhecimento depende da posição da mão
* Latência varia conforme hardware

---

## Possíveis melhorias

* Treinar modelo próprio para gestos personalizados
* Adicionar interface gráfica
* Mapear gestos configuráveis
* Melhorar precisão com múltiplos frames

---

## Uso responsável

Este projeto é apenas para fins educacionais e experimentais.
Não deve ser utilizado em sistemas críticos ou sem supervisão.

---

## Autor

Desenvolvido por Guilherme Davi Alves Sousa
