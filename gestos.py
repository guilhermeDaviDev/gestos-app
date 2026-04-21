import cv2
import mediapipe as mp
import pyautogui
import time
import os
import urllib.request
from collections import deque

# ===================== CONFIGURAÇÕES =====================
pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0.0

# Debounce: tempo mínimo entre duas ações do mesmo tipo (segundos)
DEBOUNCE = {
    "down": 0.3,
    "up": 0.3,
    "L": 0.5,
    "space": 0.5,
    "playpause": 0.5,
    "alttab": 0.8  # Debounce maior para Alt+Tab para não ficar trocando muito rápido
}

# Tempo mínimo que o gesto deve ser mantido para ser reconhecido (segundos)
HOLD_TIME = {
    "down": 0.2,
    "up": 0.2,
    "L": 0.3,
    "space": 0.3,
    "playpause": 0.4,
    "alttab": 0.1  # Tempo bem curto para detectar rapidamente
}

# Dicionários para controle de tempo
last_action_time = {k: 0 for k in DEBOUNCE}
gesture_start_time = {}  # quando o gesto atual começou a ser feito
last_gesture = None

# ===================== MEDIA PIPE =====================
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

model_path = "hand_landmarker.task"
if not os.path.exists(model_path):
    print("📥 Baixando modelo Hand Landmarker...")
    urllib.request.urlretrieve(
        "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task",
        model_path
    )
    print("✅ Modelo baixado!")

base_options = python.BaseOptions(model_asset_path=model_path)
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    running_mode=vision.RunningMode.IMAGE,
    num_hands=2,  # Alterado para 2 mãos
    min_hand_detection_confidence=0.5,
    min_hand_presence_confidence=0.5,
    min_tracking_confidence=0.5
)

# ===================== FUNÇÕES DOS GESTOS =====================
def is_hand_open(lm):
    """Mão aberta: todos os dedos estendidos"""
    thumb_ext = lm[4].y < lm[3].y
    index_ext = lm[8].y < lm[6].y
    middle_ext = lm[12].y < lm[10].y
    ring_ext = lm[16].y < lm[14].y
    pinky_ext = lm[20].y < lm[18].y
    return thumb_ext and index_ext and middle_ext and ring_ext and pinky_ext

def is_only_pinky(lm):
    """Apenas o mindinho estendido (outros dedos fechados)"""
    index_ext = lm[8].y < lm[6].y
    middle_ext = lm[12].y < lm[10].y
    ring_ext = lm[16].y < lm[14].y
    pinky_ext = lm[20].y < lm[18].y
    return (not index_ext) and (not middle_ext) and (not ring_ext) and pinky_ext

def is_peace_sign(lm):
    """✌️: indicador e médio estendidos, anelar e mindinho fechados"""
    index_ext = lm[8].y < lm[6].y
    middle_ext = lm[12].y < lm[10].y
    ring_ext = lm[16].y < lm[14].y
    pinky_ext = lm[20].y < lm[18].y
    return index_ext and middle_ext and (not ring_ext) and (not pinky_ext)

def is_pinky_ring(lm):
    """Mindinho + anelar estendidos (outros dedos fechados)"""
    index_ext = lm[8].y < lm[6].y
    middle_ext = lm[12].y < lm[10].y
    ring_ext = lm[16].y < lm[14].y
    pinky_ext = lm[20].y < lm[18].y
    return (not index_ext) and (not middle_ext) and ring_ext and pinky_ext

def is_fist(lm):
    """Murro: todos os dedos fechados"""
    thumb_closed = lm[4].y > lm[3].y
    index_closed = lm[8].y > lm[6].y
    middle_closed = lm[12].y > lm[10].y
    ring_closed = lm[16].y > lm[14].y
    pinky_closed = lm[20].y > lm[18].y
    return thumb_closed and index_closed and middle_closed and ring_closed and pinky_closed

# ===================== FUNÇÃO PARA VERIFICAR ALT+TAB =====================
def check_two_hands(hands_landmarks):
    """Verifica se duas mãos estão visíveis e retorna True"""
    return len(hands_landmarks) >= 2

# ===================== LOOP PRINCIPAL =====================
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

with vision.HandLandmarker.create_from_options(options) as landmarker:
    print("🎥 Gestos disponíveis:")
    print("   - Mão aberta → seta para BAIXO (segure 0.2s)")
    print("   - Apenas mindinho → seta para CIMA (segure 0.2s)")
    print("   - ✌️ (paz) → tecla L (segure 0.3s)")
    print("   - Mindinho + anelar → BARRA DE ESPAÇO (segure 0.3s)")
    print("   - Murro (mão fechada) → PLAY/PAUSE (segure 0.4s)")
    print("   - ✨ DUAS MÃOS VISÍVEIS → ALT+TAB (rápido) ✨")
    print("Pressione ESC para sair.\n")

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        results = landmarker.detect(mp_image)

        annotated_frame = frame.copy()
        current_gesture = None
        
        # Variável para controlar se detectamos duas mãos
        two_hands_detected = False

        if results.hand_landmarks:
            # Verifica se tem duas mãos
            if len(results.hand_landmarks) >= 2:
                two_hands_detected = True
                current_gesture = "TWO_HANDS"
            
            # Se tiver apenas uma mão, detecta os gestos individuais
            elif len(results.hand_landmarks) == 1:
                hand_lm = results.hand_landmarks[0]
                # Desenhar pontos
                for lm in hand_lm:
                    x = int(lm.x * frame.shape[1])
                    y = int(lm.y * frame.shape[0])
                    cv2.circle(annotated_frame, (x, y), 5, (0, 255, 0), -1)

                # Detectar qual gesto está sendo feito (prioridade)
                if is_fist(hand_lm):
                    current_gesture = "FIST"
                elif is_pinky_ring(hand_lm):
                    current_gesture = "PINKY_RING"
                elif is_peace_sign(hand_lm):
                    current_gesture = "PEACE"
                elif is_hand_open(hand_lm):
                    current_gesture = "OPEN_HAND"
                elif is_only_pinky(hand_lm):
                    current_gesture = "ONLY_PINKY"
            
            # Desenhar landmarks para todas as mãos detectadas
            for hand_idx, hand_lm in enumerate(results.hand_landmarks):
                for lm in hand_lm:
                    x = int(lm.x * frame.shape[1])
                    y = int(lm.y * frame.shape[0])
                    # Usar cores diferentes para cada mão
                    color = (0, 255, 0) if hand_idx == 0 else (255, 0, 0)
                    cv2.circle(annotated_frame, (x, y), 5, color, -1)

        # ==================== LÓGICA DE HOLD E DEBOUNCE ====================
        now = time.time()
        action_triggered = False
        action_name = None

        if current_gesture is not None:
            # Se o gesto mudou, reinicia o timer de hold
            if current_gesture != last_gesture:
                gesture_start_time[current_gesture] = now

            # Verifica se o gesto está sendo mantido pelo tempo necessário
            hold_required = {
                "FIST": HOLD_TIME["playpause"],
                "PINKY_RING": HOLD_TIME["space"],
                "PEACE": HOLD_TIME["L"],
                "OPEN_HAND": HOLD_TIME["down"],
                "ONLY_PINKY": HOLD_TIME["up"],
                "TWO_HANDS": HOLD_TIME["alttab"]
            }.get(current_gesture, 0.2)

            started = gesture_start_time.get(current_gesture, now)
            if now - started >= hold_required:
                # Mapeia gesto para ação e debounce key
                if current_gesture == "FIST":
                    action_key = "playpause"
                    action = lambda: pyautogui.press('space')
                    display_text = "MURRO -> PLAY/PAUSE"
                elif current_gesture == "PINKY_RING":
                    action_key = "space"
                    action = lambda: pyautogui.press('space')
                    display_text = "MINDINHO+ANELAR -> ESPACO"
                elif current_gesture == "PEACE":
                    action_key = "L"
                    action = lambda: pyautogui.press('l')
                    display_text = "PAZ -> L"
                elif current_gesture == "OPEN_HAND":
                    action_key = "down"
                    action = lambda: pyautogui.press('down')
                    display_text = "MAO ABERTA -> DOWN"
                elif current_gesture == "ONLY_PINKY":
                    action_key = "up"
                    action = lambda: pyautogui.press('up')
                    display_text = "MINDINHO -> UP"
                elif current_gesture == "TWO_HANDS":
                    action_key = "alttab"
                    action = lambda: pyautogui.hotkey('alt', 'tab')
                    display_text = "DUAS MAOS -> ALT+TAB"
                else:
                    action_key = None

                if action_key and (now - last_action_time[action_key] >= DEBOUNCE[action_key]):
                    action()
                    last_action_time[action_key] = now
                    action_triggered = True
                    print(f"✅ {display_text} (segurou {hold_required:.1f}s)")

        # Atualiza último gesto
        last_gesture = current_gesture

        # ==================== EXIBIÇÃO NA TELA ====================
        # Mostra o gesto atual e o tempo de hold (se aplicável)
        if current_gesture:
            started = gesture_start_time.get(current_gesture, now)
            hold_progress = now - started
            hold_needed = {
                "FIST": HOLD_TIME["playpause"],
                "PINKY_RING": HOLD_TIME["space"],
                "PEACE": HOLD_TIME["L"],
                "OPEN_HAND": HOLD_TIME["down"],
                "ONLY_PINKY": HOLD_TIME["up"],
                "TWO_HANDS": HOLD_TIME["alttab"]
            }.get(current_gesture, 0.2)
            
            # Texto amigável para exibição
            gesture_display = {
                "FIST": "MURRO",
                "PINKY_RING": "MINDINHO+ANELAR",
                "PEACE": "PAZ (V)",
                "OPEN_HAND": "MAO ABERTA",
                "ONLY_PINKY": "APENAS MINDINHO",
                "TWO_HANDS": "DUAS MAOS"
            }.get(current_gesture, current_gesture)
            
            if hold_progress < hold_needed:
                cv2.putText(annotated_frame, f"Segure {gesture_display}... {hold_progress:.1f}/{hold_needed:.1f}s", 
                            (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 255), 2)
            else:
                cv2.putText(annotated_frame, f"{gesture_display} pronto!", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Mostra contagem de mãos detectadas
        if results.hand_landmarks:
            num_hands = len(results.hand_landmarks)
            cv2.putText(annotated_frame, f"Maos detectadas: {num_hands}", (10, 90), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 0), 2)

        cv2.putText(annotated_frame, "ESC p/ sair", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        cv2.imshow("Controle por Gestos", annotated_frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break
cap.release()
cv2.destroyAllWindows()
print("👋 App encerrado.")