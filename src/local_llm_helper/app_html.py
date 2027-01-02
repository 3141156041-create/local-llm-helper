# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-078f4c32-14504308
"""Clean minimal window page for one-click local model deployment.

White, quiet, lots of whitespace: light sidebar, hairline separators,
rounded app icon and pill buttons. Same visual language as our other apps.
``__UI_JSON__`` / ``__ICON_SVG__`` are replaced at render time.
"""

# key order matters only for readability; every language has every key.
_KEYS = [
    "title", "sub", "nav_discover", "nav_installed", "nav_chat",
    "search", "all", "use_chinese", "use_code", "use_reasoning",
    "use_general", "use_vision", "tier_fast", "tier_ok", "tier_no",
    "get", "deployed", "deploying", "back", "size", "params",
    "platform", "tag", "confirm_title", "confirm_body", "cancel",
    "confirm_get", "installing", "pulling", "done", "failed",
    "ollama_ready", "ollama_missing", "hardware", "ram", "vram",
    "installed_empty", "chat_ph", "send", "chat_empty", "pick_model",
    "remove", "confirm_remove", "refresh", "recommended", "all_models",
    "privacy", "thinking", "chat_first", "lang", "details",
]
_ROWS = {
    "zh-CN": ["本地大模型助手", "检测硬件 · 推荐能跑的模型 · 一键部署 · 直接聊天",
              "发现", "已部署", "聊天", "搜索模型…", "全部", "中文", "代码",
              "推理", "通用", "看图", "全速", "能跑", "跑不动", "获取", "已部署",
              "部署中", "返回", "体积", "参数", "出品", "模型标识",
              "一键部署？", "将自动安装 Ollama（如未装）并下载 {name}（约 {size} GB）。下载只在本机进行。",
              "取消", "开始部署", "正在安装 Ollama…", "正在下载模型…",
              "部署完成，可以聊天了", "部署失败，检查网络后重试",
              "Ollama 已就绪", "未检测到 Ollama，部署时自动安装", "这台电脑",
              "内存", "显存", "还没有部署的模型，去「发现」里获取一个吧",
              "输入消息，Enter 发送…", "发送", "选一个已部署模型开始聊天",
              "选择模型", "删除", "删除这个模型？释放的空间不可恢复。",
              "刷新", "为你推荐", "全部模型",
              "全部在本机运行，不上传任何数据", "思考中…",
              "先部署一个模型才能聊天", "语言", "详情"],
    "en": ["Local LLM Helper", "Detect hardware · models that fit · one-click deploy · chat",
           "Discover", "Installed", "Chat", "Search models…", "All", "Chinese",
           "Code", "Reasoning", "General", "Vision", "Full speed", "Runnable",
           "Too big", "Get", "Installed", "Deploying", "Back", "Size", "Params",
           "By", "Model tag", "Deploy in one click?",
           "Ollama will be installed if needed and {name} (~{size} GB) downloaded to this computer.",
           "Cancel", "Deploy", "Installing Ollama…", "Downloading model…",
           "Done — ready to chat", "Deploy failed — check network and retry",
           "Ollama ready", "Ollama not found — auto-installed on deploy",
           "This computer", "RAM", "VRAM",
           "Nothing installed yet — get a model from Discover",
           "Message, Enter to send…", "Send", "Pick an installed model to chat",
           "Pick a model", "Remove", "Remove this model? Freed space cannot be undone.",
           "Refresh", "Recommended for you", "All models",
           "Runs fully on this computer; nothing is uploaded", "Thinking…",
           "Deploy a model first to chat", "Language", "Details"],
    "ja": ["ローカルLLMアシスタント", "ハード検出 · 合うモデル · ワンクリック導入 · チャット",
           "発見", "導入済み", "チャット", "モデル検索…", "すべて", "中国語",
           "コード", "推論", "汎用", "画像", "フル速度", "動作可", "大きすぎ",
           "入手", "導入済み", "導入中", "戻る", "サイズ", "パラメータ", "提供",
           "モデルタグ", "ワンクリック導入？",
           "必要ならOllamaを入れ、{name}（約{size}GB）をこのPCにダウンロードします。",
           "キャンセル", "導入開始", "Ollama導入中…", "モデルDL中…",
           "完了 — チャットできます", "失敗 — ネットワークを確認して再試行",
           "Ollama準備OK", "Ollamaなし — 導入時に自動インストール", "このPC",
           "メモリ", "VRAM", "まだありません — 「発見」から入手してください",
           "メッセージ、Enterで送信…", "送信", "導入済みモデルを選んでチャット",
           "モデル選択", "削除", "このモデルを削除しますか？",
           "更新", "おすすめ", "全モデル", "すべてローカル実行、アップロードなし",
           "考え中…", "まずモデルを導入してください", "言語", "詳細"],
    "ko": ["로컬 LLM 도우미", "하드웨어 감지 · 맞는 모델 · 원클릭 배포 · 채팅",
           "탐색", "설치됨", "채팅", "모델 검색…", "전체", "중국어", "코드",
           "추론", "일반", "비전", "풀속도", "실행 가능", "너무 큼", "받기",
           "설치됨", "배포 중", "뒤로", "크기", "파라미터", "제공", "모델 태그",
           "원클릭 배포?", "필요하면 Ollama를 설치하고 {name}(약 {size}GB)을 이 PC에 다운로드합니다.",
           "취소", "배포 시작", "Ollama 설치 중…", "모델 다운로드 중…",
           "완료 — 채팅 가능", "실패 — 네트워크 확인 후 재시도", "Ollama 준비됨",
           "Ollama 없음 — 배포 시 자동 설치", "이 컴퓨터", "메모리", "VRAM",
           "아직 없음 — 탐색에서 받으세요", "메시지, Enter 전송…", "전송",
           "설치된 모델을 골라 채팅하세요", "모델 선택", "삭제",
           "이 모델을 삭제할까요?", "새로고침", "추천", "전체 모델",
           "전부 이 PC에서 실행, 업로드 없음", "생각 중…",
           "먼저 모델을 배포하세요", "언어", "상세"],
    "es": ["Asistente de LLM local", "Detecta hardware · modelos compatibles · un clic · chat",
           "Descubrir", "Instalados", "Chat", "Buscar modelos…", "Todo", "Chino",
           "Código", "Razonamiento", "General", "Visión", "Velocidad total",
           "Funciona", "Demasiado grande", "Obtener", "Instalado", "Instalando",
           "Atrás", "Tamaño", "Parámetros", "De", "Etiqueta", "¿Instalar en un clic?",
           "Se instalará Ollama si hace falta y se descargará {name} (~{size} GB) en este equipo.",
           "Cancelar", "Instalar", "Instalando Ollama…", "Descargando modelo…",
           "Listo — a chatear", "Falló — revisa la red y reintenta",
           "Ollama listo", "Sin Ollama — se instala al desplegar", "Este equipo",
           "RAM", "VRAM", "Nada aún — obtén un modelo en Descubrir",
           "Mensaje, Enter para enviar…", "Enviar", "Elige un modelo instalado",
           "Elige modelo", "Eliminar", "¿Eliminar este modelo?",
           "Actualizar", "Recomendados", "Todos los modelos",
           "Todo corre en este equipo; nada se sube", "Pensando…",
           "Instala primero un modelo", "Idioma", "Detalles"],
    "fr": ["Assistant LLM local", "Matériel détecté · modèles adaptés · un clic · chat",
           "Découvrir", "Installés", "Chat", "Rechercher…", "Tout", "Chinois",
           "Code", "Raisonnement", "Général", "Vision", "Pleine vitesse",
           "Fonctionne", "Trop grand", "Obtenir", "Installé", "Installation",
           "Retour", "Taille", "Paramètres", "Par", "Étiquette", "Installer en un clic ?",
           "Ollama sera installé si besoin et {name} (~{size} Go) téléchargé sur cet ordinateur.",
           "Annuler", "Installer", "Installation d'Ollama…", "Téléchargement du modèle…",
           "Terminé — prêt à discuter", "Échec — vérifiez le réseau et réessayez",
           "Ollama prêt", "Ollama absent — installé au déploiement", "Cet ordinateur",
           "RAM", "VRAM", "Rien encore — obtenez un modèle dans Découvrir",
           "Message, Entrée pour envoyer…", "Envoyer", "Choisissez un modèle installé",
           "Choisir un modèle", "Supprimer", "Supprimer ce modèle ?",
           "Actualiser", "Recommandés", "Tous les modèles",
           "Tout tourne sur cet ordinateur ; rien n'est envoyé", "Réflexion…",
           "Installez d'abord un modèle", "Langue", "Détails"],
    "de": ["Lokaler LLM-Assistent", "Hardware erkennen · passende Modelle · ein Klick · Chat",
           "Entdecken", "Installiert", "Chat", "Modelle suchen…", "Alle",
           "Chinesisch", "Code", "Reasoning", "Allgemein", "Vision", "Volle Geschwindigkeit",
           "Läuft", "Zu groß", "Holen", "Installiert", "Installiert…", "Zurück",
           "Größe", "Parameter", "Von", "Modell-Tag", "Per Klick installieren?",
           "Ollama wird bei Bedarf installiert und {name} (~{size} GB) auf diesen Rechner geladen.",
           "Abbrechen", "Installieren", "Ollama wird installiert…", "Modell wird geladen…",
           "Fertig — bereit zum Chatten", "Fehlgeschlagen — Netzwerk prüfen",
           "Ollama bereit", "Kein Ollama — wird beim Deploy installiert",
           "Dieser Rechner", "RAM", "VRAM",
           "Noch nichts — hol ein Modell unter Entdecken",
           "Nachricht, Enter zum Senden…", "Senden", "Installiertes Modell wählen",
           "Modell wählen", "Entfernen", "Dieses Modell entfernen?",
           "Aktualisieren", "Empfohlen", "Alle Modelle",
           "Läuft komplett auf diesem Rechner; nichts wird hochgeladen",
           "Denkt nach…", "Zuerst ein Modell installieren", "Sprache", "Details"],
    "pt": ["Assistente de LLM local", "Detecta hardware · modelos compatíveis · um clique · chat",
           "Descobrir", "Instalados", "Chat", "Buscar modelos…", "Tudo", "Chinês",
           "Código", "Raciocínio", "Geral", "Visão", "Velocidade total",
           "Funciona", "Grande demais", "Obter", "Instalado", "Instalando",
           "Voltar", "Tamanho", "Parâmetros", "De", "Tag do modelo",
           "Instalar em um clique?",
           "O Ollama será instalado se preciso e {name} (~{size} GB) baixado neste computador.",
           "Cancelar", "Instalar", "Instalando Ollama…", "Baixando modelo…",
           "Pronto — pode conversar", "Falhou — verifique a rede e tente de novo",
           "Ollama pronto", "Sem Ollama — instala ao implantar", "Este computador",
           "RAM", "VRAM", "Nada ainda — pegue um modelo em Descobrir",
           "Mensagem, Enter para enviar…", "Enviar", "Escolha um modelo instalado",
           "Escolher modelo", "Remover", "Remover este modelo?",
           "Atualizar", "Recomendados", "Todos os modelos",
           "Tudo roda neste computador; nada é enviado", "Pensando…",
           "Instale um modelo primeiro", "Idioma", "Detalhes"],
    "ru": ["Помощник локальной LLM", "Железо · подходящие модели · один клик · чат",
           "Обзор", "Установлено", "Чат", "Поиск моделей…", "Все", "Китайский",
           "Код", "Рассуждения", "Общий", "Зрение", "Полная скорость", "Работает",
           "Слишком большая", "Получить", "Установлено", "Установка", "Назад",
           "Размер", "Параметры", "От", "Тег модели", "Установить в один клик?",
           "Ollama будет установлен при необходимости, а {name} (~{size} ГБ) скачается на этот компьютер.",
           "Отмена", "Установить", "Установка Ollama…", "Скачивание модели…",
           "Готово — можно общаться", "Ошибка — проверьте сеть и повторите",
           "Ollama готов", "Ollama нет — установится при развёртывании",
           "Этот компьютер", "ОЗУ", "Видеопамять",
           "Пока пусто — получите модель в Обзоре",
           "Сообщение, Enter — отправить…", "Отправить",
           "Выберите установленную модель", "Выбрать модель", "Удалить",
           "Удалить эту модель?", "Обновить", "Рекомендуем", "Все модели",
           "Всё работает на этом компьютере; ничего не загружается",
           "Думает…", "Сначала установите модель", "Язык", "Подробнее"],
    "ar": ["مساعد النموذج المحلي", "كشف العتاد · نماذج مناسبة · نقرة واحدة · محادثة",
           "اكتشاف", "المثبّتة", "محادثة", "ابحث عن نموذج…", "الكل", "الصينية",
           "برمجة", "استدلال", "عام", "رؤية", "سرعة كاملة", "يعمل", "كبير جدًا",
           "احصل", "مثبّت", "جارٍ التثبيت", "رجوع", "الحجم", "المعاملات", "من",
           "وسم النموذج", "التثبيت بنقرة واحدة؟",
           "سيُثبّت Ollama عند الحاجة ويُنزّل {name} (نحو {size} غيغابايت) على هذا الحاسوب.",
           "إلغاء", "ابدأ التثبيت", "جارٍ تثبيت Ollama…", "جارٍ تنزيل النموذج…",
           "تم — جاهز للمحادثة", "فشل — تحقق من الشبكة وحاول مجددًا",
           "Ollama جاهز", "لا يوجد Ollama — يُثبّت عند النشر", "هذا الحاسوب",
           "الذاكرة", "ذاكرة الرسوميات", "لا شيء بعد — احصل على نموذج من اكتشاف",
           "اكتب رسالة، Enter للإرسال…", "إرسال", "اختر نموذجًا مثبّتًا للمحادثة",
           "اختر نموذجًا", "حذف", "حذف هذا النموذج؟", "تحديث", "موصى به",
           "كل النماذج", "كل شيء يعمل على هذا الحاسوب؛ لا يُرفع شيء",
           "يفكّر…", "ثبّت نموذجًا أولًا للمحادثة", "اللغة", "التفاصيل"],
}
UI = {lang: dict(zip(_KEYS, row)) for lang, row in _ROWS.items()}
assert all(len(row) == len(_KEYS) for row in _ROWS.values())


_EXTRA_KEYS = ["detecting", "redetect", "disk_free", "best_title",
               "best_deploy", "update_catalog", "check_update",
               "catalog_updated", "up_to_date", "new_version",
               "download_update", "updating", "disk_low", "serve_failed",
               "cancel_deploy", "hw_failed", "version_label", "busy",
               "use_video", "use_embedding", "downloaded_label",
               "remaining_label", "speed_label", "eta_label",
               "elapsed_label", "how_install", "comfyui_note",
               "comfyui_steps", "engine_label", "models_count"]
_EXTRA_ROWS = {
 "zh-CN": ["正在自动检测这台电脑…", "重新检测", "磁盘可用", "最适合这台电脑",
   "一键部署这个模型", "更新模型列表", "检查软件更新", "模型列表已更新",
   "已是最新版", "有新版", "下载新版", "正在更新…",
   "磁盘空间不足：需要约 {need} GB，可用 {free} GB",
   "Ollama 服务启动失败，请重试或重启电脑后再试", "取消部署",
   "没检测到硬件信息，推荐可能不准，可点重新检测", "版本",
   "已有模型正在部署，等它完成或先取消",
   "视频剪辑/生成", "知识库", "已下载", "还剩", "速度", "预计还需", "已等待", "安装方法", "这是视频生成模型，Ollama 装不了，需要 ComfyUI 引擎", "安装方法：1）装 ComfyUI（或用我们的「本地AI工具箱」，已内置视频生成）；2）在 ComfyUI 里下载对应模型权重；3）文生/图生视频。上面的「视频剪辑」Ollama 模型可直接一键部署，做看画面、写分镜、字幕和脚本。", "运行引擎", "{count} 个模型"],
 "en": ["Detecting this computer…", "Re-detect", "Disk free", "Best for this computer",
   "Deploy this model in one click", "Update model list", "Check for updates",
   "Model list updated", "Already up to date", "New version", "Download update",
   "Updating…", "Not enough disk: needs ~{need} GB, {free} GB free",
   "Ollama service failed to start — retry or restart the computer",
   "Cancel deploy", "Hardware not detected; picks may be off — try re-detect",
   "Version", "Another model is deploying; wait or cancel it first",
   "Video edit/gen", "Knowledge base", "Downloaded", "Remaining", "Speed", "ETA", "Elapsed", "How to install", "Video-generation model — needs the ComfyUI engine, not Ollama", "How: 1) Install ComfyUI (or our Local AI Studio, which has video generation built in); 2) download the model weights in ComfyUI; 3) generate text/image-to-video. The Ollama video-editing models above deploy in one click for scene analysis, storyboards, subtitles and scripts.", "Engine", "{count} models"],
 "ja": ["このPCを検出中…", "再検出", "ディスク空き", "このPCに最適",
   "このモデルをワンクリック導入", "モデル一覧を更新", "ソフトウェア更新を確認",
   "モデル一覧を更新しました", "最新版です", "新バージョン", "新版をダウンロード",
   "更新中…", "ディスク不足：約{need}GB必要、空き{free}GB",
   "Ollamaサービス起動失敗 — 再試行してください", "導入をキャンセル",
   "ハードウェア未検出 — 再検出してください", "バージョン",
   "別のモデルを導入中です",
   "動画編集/生成", "ナレッジ", "ダウンロード済み", "残り", "速度", "残り時間", "経過", "導入方法", "動画生成モデルです。Ollamaでは入らずComfyUIが必要です", "方法：1）ComfyUIを導入（または動画生成内蔵のLocal AI Studio）；2）ComfyUIで重みをダウンロード；3）テキスト/画像から動画生成。上のOllama動画編集モデルはワンクリック導入できます。", "エンジン", "{count} モデル"],
 "ko": ["이 컴퓨터 감지 중…", "다시 감지", "디스크 여유", "이 컴퓨터에 최적",
   "이 모델 원클릭 배포", "모델 목록 업데이트", "소프트웨어 업데이트 확인",
   "모델 목록 업데이트됨", "최신 버전입니다", "새 버전", "새 버전 다운로드",
   "업데이트 중…", "디스크 부족: 약 {need}GB 필요, 여유 {free}GB",
   "Ollama 서비스 시작 실패 — 다시 시도하세요", "배포 취소",
   "하드웨어 감지 실패 — 다시 감지해 보세요", "버전", "다른 모델 배포 중입니다",
   "영상 편집/생성", "지식베이스", "다운로드됨", "남음", "속도", "예상 시간", "경과", "설치 방법", "영상 생성 모델입니다. Ollama가 아닌 ComfyUI 엔진이 필요합니다", "방법: 1) ComfyUI 설치(또는 영상 생성이 내장된 Local AI Studio); 2) ComfyUI에서 가중치 다운로드; 3) 텍스트/이미지→영상 생성. 위 Ollama 영상 편집 모델은 원클릭 배포됩니다.", "엔진", "모델 {count}개"],
 "es": ["Detectando este equipo…", "Volver a detectar", "Disco libre", "Ideal para este equipo",
   "Instalar este modelo en un clic", "Actualizar lista de modelos",
   "Buscar actualizaciones", "Lista de modelos actualizada", "Ya está actualizado",
   "Nueva versión", "Descargar actualización", "Actualizando…",
   "Disco insuficiente: necesita ~{need} GB, libres {free} GB",
   "Ollama no arrancó — reintenta o reinicia el equipo", "Cancelar instalación",
   "Hardware no detectado; prueba volver a detectar", "Versión",
   "Otro modelo se está instalando",
   "Vídeo editar/gen", "Base de conocimiento", "Descargado", "Restante", "Velocidad", "Tiempo restante", "Transcurrido", "Cómo instalar", "Modelo de generación de vídeo: necesita ComfyUI, no Ollama", "Cómo: 1) Instala ComfyUI (o nuestro Local AI Studio con vídeo integrado); 2) descarga los pesos en ComfyUI; 3) genera vídeo desde texto/imagen. Los modelos Ollama de edición de arriba se instalan en un clic.", "Motor", "{count} modelos"],
 "fr": ["Détection de cet ordinateur…", "Redétecter", "Disque libre", "Idéal pour cet ordinateur",
   "Installer ce modèle en un clic", "Mettre à jour la liste des modèles",
   "Rechercher des mises à jour", "Liste des modèles mise à jour", "Déjà à jour",
   "Nouvelle version", "Télécharger la mise à jour", "Mise à jour…",
   "Disque insuffisant : ~{need} Go requis, {free} Go libres",
   "Ollama n'a pas démarré — réessayez ou redémarrez", "Annuler l'installation",
   "Matériel non détecté ; essayez de redétecter", "Version",
   "Un autre modèle est en cours d'installation",
   "Vidéo montage/gén", "Base de connaissances", "Téléchargé", "Restant", "Vitesse", "Temps restant", "Écoulé", "Comment installer", "Modèle de génération vidéo : il faut ComfyUI, pas Ollama", "Comment : 1) Installez ComfyUI (ou notre Local AI Studio avec vidéo intégrée) ; 2) téléchargez les poids dans ComfyUI ; 3) générez la vidéo. Les modèles Ollama de montage ci-dessus s'installent en un clic.", "Moteur", "{count} modèles"],
 "de": ["Dieser Rechner wird erkannt…", "Erneut erkennen", "Festplatte frei",
   "Am besten für diesen Rechner", "Dieses Modell per Klick installieren",
   "Modellliste aktualisieren", "Nach Updates suchen", "Modellliste aktualisiert",
   "Bereits aktuell", "Neue Version", "Update herunterladen", "Aktualisiert…",
   "Zu wenig Speicher: ~{need} GB nötig, {free} GB frei",
   "Ollama-Dienst startete nicht — erneut versuchen oder neu starten",
   "Installation abbrechen", "Hardware nicht erkannt; erneut erkennen",
   "Version", "Ein anderes Modell wird gerade installiert",
   "Video Schnitt/Gen", "Wissensbasis", "Heruntergeladen", "Übrig", "Geschwindigkeit", "Restzeit", "Verstrichen", "So geht's", "Videogenerierungsmodell — braucht ComfyUI, nicht Ollama", "So geht's: 1) ComfyUI installieren (oder unser Local AI Studio mit Video); 2) Gewichte in ComfyUI laden; 3) Video generieren. Die Ollama-Videoschnittmodelle oben installieren sich per Klick.", "Engine", "{count} Modelle"],
 "pt": ["Detectando este computador…", "Detectar de novo", "Disco livre",
   "Ideal para este computador", "Instalar este modelo em um clique",
   "Atualizar lista de modelos", "Verificar atualizações",
   "Lista de modelos atualizada", "Já está atualizado", "Nova versão",
   "Baixar atualização", "Atualizando…",
   "Disco insuficiente: precisa de ~{need} GB, livres {free} GB",
   "Ollama não iniciou — tente de novo ou reinicie", "Cancelar instalação",
   "Hardware não detectado; tente detectar de novo", "Versão",
   "Outro modelo está sendo instalado",
   "Vídeo editar/gerar", "Base de conhecimento", "Baixado", "Restante", "Velocidade", "Tempo restante", "Decorrido", "Como instalar", "Modelo de geração de vídeo: precisa do ComfyUI, não do Ollama", "Como: 1) Instale o ComfyUI (ou nosso Local AI Studio com vídeo); 2) baixe os pesos no ComfyUI; 3) gere o vídeo. Os modelos Ollama de edição acima instalam em um clique.", "Motor", "{count} modelos"],
 "ru": ["Определение этого компьютера…", "Определить снова", "Свободно на диске",
   "Лучшее для этого компьютера", "Установить эту модель в один клик",
   "Обновить список моделей", "Проверить обновления", "Список моделей обновлён",
   "Уже последняя версия", "Новая версия", "Скачать обновление", "Обновление…",
   "Мало места: нужно ~{need} ГБ, свободно {free} ГБ",
   "Служба Ollama не запустилась — повторите или перезагрузите компьютер",
   "Отменить установку", "Железо не определено; попробуйте снова", "Версия",
   "Другая модель уже устанавливается",
   "Видео монтаж/ген", "База знаний", "Скачано", "Осталось", "Скорость", "Осталось времени", "Прошло", "Как установить", "Модель генерации видео: нужен ComfyUI, а не Ollama", "Как: 1) Установите ComfyUI (или наш Local AI Studio с видео); 2) скачайте веса в ComfyUI; 3) генерируйте видео. Ollama-модели видеомонтажа выше ставятся в один клик.", "Движок", "Моделей: {count}"],
 "ar": ["جارٍ كشف هذا الحاسوب…", "إعادة الكشف", "مساحة القرص الحرة", "الأفضل لهذا الحاسوب",
   "تثبيت هذا النموذج بنقرة واحدة", "تحديث قائمة النماذج", "التحقق من تحديثات البرنامج",
   "حُدّثت قائمة النماذج", "أنت على أحدث إصدار", "إصدار جديد", "تنزيل التحديث",
   "جارٍ التحديث…", "مساحة غير كافية: يلزم نحو {need} غيغابايت، الحر {free}",
   "فشل بدء خدمة Ollama — حاول مجددًا أو أعد تشغيل الحاسوب", "إلغاء التثبيت",
   "لم يُكشف العتاد؛ جرّب إعادة الكشف", "الإصدار", "نموذج آخر قيد التثبيت",
   "فيديو تحرير/توليد", "قاعدة المعرفة", "تم التنزيل", "المتبقي", "السرعة", "الوقت المتبقي", "المنقضي", "طريقة التثبيت", "نموذج توليد فيديو: يحتاج محرك ComfyUI لا Ollama", "الطريقة: 1) ثبّت ComfyUI (أو Local AI Studio لدينا مع توليد الفيديو)؛ 2) نزّل الأوزان في ComfyUI؛ 3) ولّد الفيديو. نماذج تحرير الفيديو Ollama أعلاه تُثبّت بنقرة واحدة.", "المحرك", "{count} نموذج"],
}
for _lang, _row in _EXTRA_ROWS.items():
    assert len(_row) == len(_EXTRA_KEYS), _lang
    UI[_lang].update(dict(zip(_EXTRA_KEYS, _row)))

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>本地大模型助手</title>
<link rel="icon" href="data:image/svg+xml,__ICON_URI__">
<style>
:root{--bg:#fff;--side:#f5f5f7;--text:#1d1d1f;--sub:#86868b;--line:#e8e8ed;
--blue:#0071e3;--link:#0066cc;--pill:#f0f0f5;--hover:#ececf1;--sel:#e3e3ea;
--search:#e8e8ed;--card:#fbfbfd;--green:#248a3d;--amber:#b25000;--red:#d70015}
@media (prefers-color-scheme:dark){:root{--bg:#1c1c1e;--side:#242426;--text:#f5f5f7;
--sub:#98989f;--line:#38383a;--link:#2997ff;--pill:#3a3a3c;--hover:#323234;
--sel:#3a3a3c;--search:#3a3a3c;--card:#242426}}
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%}
body{font-family:system-ui,"Segoe UI","Microsoft YaHei",sans-serif;background:var(--bg);
color:var(--text);-webkit-font-smoothing:antialiased;font-size:14px}
button{font:inherit;cursor:pointer;background:none;border:0;color:inherit}
#app{display:flex;height:100vh;overflow:hidden}
#side{width:248px;flex:0 0 248px;background:var(--side);border-right:1px solid var(--line);
padding:18px 14px;display:flex;flex-direction:column;gap:2px;overflow-y:auto}
.brand{display:flex;gap:11px;align-items:center;padding:2px 8px 16px}
.brand .bicon{width:44px;height:44px;border-radius:10px;overflow:hidden;flex:0 0 44px}
.brand .bicon svg{width:100%;height:100%;display:block}
.brand b{font-size:15px;letter-spacing:-.01em;display:block}
.brand span{font-size:11px;color:var(--sub);line-height:1.4;display:block;margin-top:2px}
.nav{display:flex;align-items:center;gap:9px;width:100%;text-align:left;padding:6px 10px;
border-radius:7px;font-size:14px}
.nav:hover{background:var(--hover)} .nav.on{background:var(--sel);font-weight:600}
.sidehead{font-size:11px;font-weight:600;color:var(--sub);padding:16px 10px 5px}
.hw{padding:4px 10px;font-size:12px;color:var(--sub);line-height:1.7}
.hw b{color:var(--text);font-weight:600}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--amber);margin-inline-end:6px}
.dot.ok{background:var(--green)}
#side .spacer{flex:1}
#lang{width:100%;border:1px solid var(--line);background:var(--bg);color:var(--text);
border-radius:8px;padding:6px 8px;font-size:13px;outline:0}
.sidefoot{font-size:11px;color:var(--sub);padding:10px 10px 0;line-height:1.5}
#main{flex:1;overflow-y:auto;scroll-behavior:smooth;display:flex;flex-direction:column}
.page{max-width:980px;width:100%;margin:0 auto;padding:36px 44px 64px;animation:fade .18s ease}
@keyframes fade{from{opacity:0}to{opacity:1}}
h1{font-size:32px;font-weight:700;letter-spacing:-.02em}
.lede{color:var(--sub);font-size:15px;margin-top:6px}
.searchbox{position:relative;margin-top:22px;max-width:460px}
.searchbox input{width:100%;border:0;outline:0;background:var(--search);border-radius:9px;
padding:9px 12px;font-size:14px;color:var(--text)}
.tabs{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}
.tab{padding:6px 15px;border-radius:999px;background:var(--pill);font-size:13px;font-weight:500}
.tab.on{background:var(--text);color:var(--bg)}
section{margin-top:34px}
.sec-head{border-bottom:1px solid var(--line);padding-bottom:10px;margin-bottom:6px}
.sec-head h2{font-size:21px;font-weight:700;letter-spacing:-.01em}
.grid{display:grid;grid-template-columns:1fr 1fr;column-gap:44px}
.row{display:flex;align-items:center;gap:14px;padding:14px 2px;border-bottom:1px solid var(--line);
text-align:left;width:100%}
.row:hover .rname{color:var(--link)}
.icon{width:62px;height:62px;flex:0 0 62px;border-radius:14px;display:flex;align-items:center;
justify-content:center;color:#fff;font-weight:700;font-size:17px;overflow:hidden;
box-shadow:inset 0 0 0 1px rgba(0,0,0,.06)}
.rmid{flex:1;min-width:0}
.rname{font-size:15px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rtag{font-size:13px;color:var(--sub);margin-top:2px;display:-webkit-box;-webkit-line-clamp:2;
-webkit-box-orient:vertical;overflow:hidden;line-height:1.35}
.rmeta{font-size:12px;color:var(--sub);margin-top:3px}
.tier-fast{color:var(--green);font-weight:600}.tier-ok{color:var(--amber);font-weight:600}
.tier-no{color:var(--red);font-weight:600}
.get{flex:0 0 auto;background:var(--pill);color:var(--link);font-weight:700;font-size:13px;
border-radius:999px;padding:6px 20px;min-width:78px}
.get:hover{background:var(--hover)} .get:disabled{color:var(--sub);cursor:default}
.get.big{background:var(--blue);color:#fff;padding:9px 32px;font-size:14px}
.get.big:hover{opacity:.88}
.ghost{border:1px solid var(--line);border-radius:999px;padding:7px 18px;font-size:13px;font-weight:500}
.sidebtn{display:block;width:100%;text-align:left;padding:6px 10px;border-radius:7px;
font-size:13px;color:var(--link)}
.sidebtn:hover{background:var(--hover)} .sidebtn:disabled{color:var(--sub)}
.hero{background:var(--card);border:1px solid var(--line);border-radius:16px;
padding:22px;margin-top:26px;display:flex;gap:18px;align-items:center}
.hero h2{font-size:19px} .hero .rmid{min-width:0}
.banner{display:none;background:var(--pill);border-radius:12px;padding:12px 16px;
margin-top:20px;font-size:13px;align-items:center;gap:12px}
.banner.show{display:flex} .banner b{flex:1}
.note{color:var(--sub);font-size:13px;padding:26px 2px;text-align:center}
.back{color:var(--link);font-size:14px;margin-bottom:22px;display:inline-block}
.dhead{display:flex;gap:24px;align-items:center}
.dicon{width:124px;height:124px;flex:0 0 124px;border-radius:27px;font-size:34px}
.dactions{display:flex;gap:10px;margin-top:16px;align-items:center;flex-wrap:wrap}
.desc{font-size:15px;line-height:1.65;margin-top:8px;max-width:760px}
.info{display:grid;grid-template-columns:repeat(4,1fr);margin-top:8px}
.info div{padding:12px 14px 12px 0;border-bottom:1px solid var(--line)}
.info dt{font-size:11px;color:var(--sub);text-transform:uppercase;letter-spacing:.04em}
.info dd{font-size:14px;font-weight:600;margin-top:3px;word-break:break-all}
.prog{height:6px;background:var(--pill);border-radius:99px;overflow:hidden;margin-top:14px;max-width:520px}
.prog i{display:block;height:100%;background:var(--blue);border-radius:99px;transition:width .3s}
.progtext{font-size:12px;color:var(--sub);margin-top:6px}
#chatwrap{flex:1;display:flex;flex-direction:column;max-width:860px;width:100%;margin:0 auto;
padding:28px 44px 20px;min-height:0}
#msgs{flex:1;overflow-y:auto;padding:10px 0}
.msg{max-width:76%;padding:10px 14px;border-radius:16px;margin:8px 0;line-height:1.55;
font-size:14px;white-space:pre-wrap;word-break:break-word}
.msg.me{background:var(--blue);color:#fff;margin-inline-start:auto;border-end-end-radius:5px}
.msg.ai{background:var(--pill);border-end-start-radius:5px}
#chatform{display:flex;gap:10px;padding-top:12px;border-top:1px solid var(--line)}
#chatform select{border:1px solid var(--line);background:var(--bg);color:var(--text);
border-radius:9px;padding:8px;max-width:190px}
#chatinput{flex:1;border:0;outline:0;background:var(--search);border-radius:9px;
padding:10px 12px;font-size:14px;color:var(--text)}
#modal{position:fixed;inset:0;background:rgba(0,0,0,.32);display:none;align-items:center;
justify-content:center;z-index:20}
#modal.show{display:flex}
.sheet{background:var(--bg);border-radius:16px;padding:26px;width:min(430px,90vw);
box-shadow:0 18px 60px rgba(0,0,0,.25)}
.sheet h3{font-size:18px;margin-bottom:10px}
.sheet p{font-size:14px;color:var(--sub);line-height:1.6}
.sheet .row2{display:flex;gap:10px;justify-content:flex-end;margin-top:22px}
#toast{position:fixed;left:50%;bottom:28px;transform:translate(-50%,16px);
background:rgba(29,29,31,.92);color:#fff;font-size:13px;padding:10px 18px;border-radius:999px;
opacity:0;pointer-events:none;transition:.22s;max-width:82vw;text-align:center;z-index:30}
#toast.show{opacity:1;transform:translate(-50%,0)}
@media(max-width:820px){#side{display:none}.grid{grid-template-columns:1fr}
.page{padding:24px 20px 48px}.info{grid-template-columns:1fr 1fr}#chatwrap{padding:20px}}
</style>
</head>
<body>
<div id="app">
  <aside id="side">
    <div class="brand"><div class="bicon">__ICON_SVG__</div>
      <div><b id="btitle"></b><span id="bsub"></span></div></div>
    <div id="nav"></div>
    <div class="sidehead" id="hwhead"></div>
    <div class="hw" id="hw"></div>
    <button class="sidebtn" id="redetect"></button>
    <button class="sidebtn" id="updcat"></button>
    <button class="sidebtn" id="updsw"></button>
    <div class="spacer"></div>
    <select id="lang" aria-label="language"></select>
    <div class="sidefoot" id="sidefoot"></div>
  </aside>
  <main id="main"></main>
</div>
<div id="modal"><div class="sheet"><h3 id="mtitle"></h3><p id="mbody"></p>
  <div class="row2"><button class="ghost" id="mcancel"></button>
  <button class="get big" id="mok"></button></div></div></div>
<div id="toast"></div>
<script>
const UI = __UI_JSON__;
const LANG_NAMES = {"zh-CN":"简体中文","en":"English","ja":"日本語","ko":"한국어",
"es":"Español","fr":"Français","de":"Deutsch","pt":"Português","ru":"Русский","ar":"العربية"};
const USES = ["all","chinese","code","reasoning","general","vision","video","embedding"];
const COLORS = ["#8b5cf6","#3b82f6","#14b8a6","#f59e0b","#ec4899","#22c55e","#6366f1","#ef4444","#64748b"];
let lang = localStorage.getItem("llm-lang") || "__DEFAULT_LANG__";
if (!UI[lang]) lang = "zh-CN";
let state = null, view = {kind:"discover"}, use = "all", query = "", job = null, chatTag = "";
const $ = s => document.querySelector(s);
const ui = () => UI[lang];
const esc = s => String(s ?? "").replace(/[&<>"']/g, c =>
  ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function fmtBytes(n){ n=+n||0; if(n<1000) return n+" B";
  const u=["KB","MB","GB","TB"]; let i=-1;
  do{ n/=1000; i++; }while(n>=1000&&i<u.length-1);
  return n.toFixed(n>=100?0:n>=10?1:2)+" "+u[i]; }
function fmtEta(sec){ if(sec==null||!isFinite(sec)) return "—";
  sec=Math.max(0,Math.round(sec));
  if(sec<60) return sec+"s";
  if(sec<3600) return Math.floor(sec/60)+"m "+(sec%60)+"s";
  return Math.floor(sec/3600)+"h "+Math.floor(sec%3600/60)+"m"; }
function progressLine(j){ const u=ui(); if(!j) return "";
  const parts=[];
  if(j.total_bytes) parts.push(`${u.downloaded_label} ${fmtBytes(j.downloaded_bytes)} / ${fmtBytes(j.total_bytes)}`);
  else if(j.downloaded_bytes) parts.push(`${u.downloaded_label} ${fmtBytes(j.downloaded_bytes)}`);
  if(j.total_bytes) parts.push(`${u.remaining_label} ${fmtBytes(j.remaining_bytes)}`);
  if(j.speed_bps) parts.push(`${u.speed_label} ${fmtBytes(j.speed_bps)}/s`);
  if(j.eta_seconds!=null&&j.total_bytes) parts.push(`${u.eta_label} ${fmtEta(j.eta_seconds)}`);
  const el=j.started_at?Math.max(0,(Date.now()/1000-j.started_at)):(j.elapsed_seconds||0);
  if(el>=2) parts.push(`${u.elapsed_label} ${fmtEta(el)}`);
  return parts.join(" · "); }
function toast(msg){ const t=$("#toast"); t.textContent=msg; t.classList.add("show");
  clearTimeout(t._h); t._h=setTimeout(()=>t.classList.remove("show"),3200); }
function colorOf(m){ let h=0; for (const c of m.platform) h=(h*31+c.charCodeAt(0))>>>0;
  return COLORS[h%COLORS.length]; }
function initials(m){ return m.name.replace(/[^A-Za-z0-9 ]/g,"").split(" ")
  .filter(Boolean).slice(0,2).map(w=>w[0]).join("").toUpperCase() || "AI"; }
function iconHTML(m,big){ return `<div class="icon ${big?"dicon":""}"
  style="background:${colorOf(m)}">${esc(initials(m))}</div>`; }
async function api(path, body){
  const r = await fetch(path, body ? {method:"POST",
    headers:{"Content-Type":"application/json"}, body:JSON.stringify(body)} : {});
  const data = await r.json().catch(()=>({}));
  if (!r.ok) throw new Error(data.error || r.status);
  return data;
}
let updateInfo = null, autoChecked = false;
async function load(refresh){
  if (!state) $("#main").innerHTML =
    `<div class="page"><div class="note">${esc(ui().detecting)}</div></div>`;
  state = await api("/api/state?lang="+encodeURIComponent(lang) +
                    (refresh ? "&refresh=1" : ""));
  if (!chatTag && state.installed.length) chatTag = state.installed[0];
  renderSide(); render();
  if (!autoChecked){ autoChecked = true; autoUpdate(); }
}
async function autoUpdate(){
  try{ const r = await api("/api/update-catalog", {});
    if (r.ok && r.changed){ toast(ui().catalog_updated); await load(); }
  }catch(e){}
  try{ updateInfo = await api("/api/check-update", {});
    if (updateInfo.update) render();
  }catch(e){}
}
function renderSide(){
  const u = ui();
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
  document.title = u.title; $("#btitle").textContent = u.title; $("#bsub").textContent = u.sub;
  $("#nav").innerHTML = [["discover","◎"],["installed","↓"],["chat","✎"]]
    .map(([k,ic])=>`<button class="nav ${view.kind===k?"on":""}" data-nav="${k}">
      <span>${ic}</span>${esc(u["nav_"+k])}</button>`).join("");
  document.querySelectorAll("[data-nav]").forEach(b=>b.onclick=()=>{
    view={kind:b.dataset.nav}; renderSide(); render(); });
  $("#hwhead").textContent = u.hardware;
  if (state){ const h = state.hardware;
    $("#hw").innerHTML =
      `<b>${esc(h.os)}</b> · ${esc(h.cpu)}<br>${u.ram} <b>${h.ram_gb} GB</b>` +
      (h.vram_gb ? ` · ${u.vram} <b>${h.vram_gb} GB</b>` : "") +
      `<br>${esc(h.gpu)}` +
      (h.disk_free_gb ? `<br>${esc(u.disk_free)} <b>${h.disk_free_gb} GB</b>` : "") +
      (h.detected === false ? `<br>${esc(u.hw_failed)}` : "") +
      `<br><span class="dot ${state.ollama?"ok":""}"></span>` +
      esc(state.ollama ? u.ollama_ready : u.ollama_missing) +
      `<br>${esc(u.version_label)} ${esc(state.version || "")}`;
  }
  const rd = $("#redetect"); rd.textContent = "↻ " + u.redetect;
  rd.onclick = async ()=>{ rd.disabled = true; rd.textContent = u.detecting;
    try{ await load(true); }catch(e){ toast(String(e.message||e)); }
    rd.disabled = false; };
  const uc = $("#updcat"); uc.textContent = "↓ " + u.update_catalog;
  uc.onclick = async ()=>{ uc.disabled = true; uc.textContent = u.updating;
    try{ const r = await api("/api/update-catalog", {});
      toast(r.ok ? u.catalog_updated + " · " + r.count : (r.error || u.failed));
      if (r.ok) await load();
    }catch(e){ toast(String(e.message||e)); }
    uc.disabled = false; renderSide(); };
  const us = $("#updsw"); us.textContent = "↓ " + u.check_update;
  us.onclick = async ()=>{ us.disabled = true; us.textContent = u.updating;
    try{ updateInfo = await api("/api/check-update", {});
      if (updateInfo.update){ render(); toast(u.new_version + " " + updateInfo.latest); }
      else toast(updateInfo.error || u.up_to_date);
    }catch(e){ toast(String(e.message||e)); }
    us.disabled = false; renderSide(); };
  const sel = $("#lang");
  sel.innerHTML = Object.keys(UI).map(l =>
    `<option value="${l}" ${l===lang?"selected":""}>${LANG_NAMES[l]}</option>`).join("");
  sel.onchange = ()=>{ lang=sel.value; localStorage.setItem("llm-lang",lang); load(); };
  $("#sidefoot").textContent = u.privacy;
}
function getBtn(m){
  const u = ui();
  if (m.engine && m.engine !== "ollama")
    return `<button class="get" data-how="${esc(m.tag)}">${esc(u.how_install)}</button>`;
  if (job && job.tag === m.tag && job.status === "running")
    return `<button class="get" disabled>${esc(u.deploying)} ${(+job.progress||0).toFixed(1)}%</button>`;
  if (m.installed) return `<button class="get" disabled>${esc(u.deployed)}</button>`;
  return `<button class="get" data-get="${esc(m.tag)}">${esc(u.get)}</button>`;
}
function row(m){
  const u = ui();
  return `<div class="row" data-open="${esc(m.tag)}" role="button" tabindex="0">
    ${iconHTML(m)}<div class="rmid"><div class="rname">${esc(m.name)}</div>
    <div class="rtag">${esc(m.note)}</div>
    <div class="rmeta">${esc(m.platform)} · ${m.size_gb} GB ·
      <span class="tier-${m.tier}">${esc(u["tier_"+m.tier])}</span></div></div>
    ${getBtn(m)}</div>`;
}
function bindRows(scope){
  scope.querySelectorAll("[data-open]").forEach(el=>el.onclick=e=>{
    if (e.target.closest("[data-get]")) return;
    view={kind:"detail",tag:el.dataset.open}; renderSide(); render(); });
  scope.querySelectorAll("[data-get]").forEach(b=>b.onclick=()=>confirmDeploy(b.dataset.get));
}
function render(){
  const u = ui(), main = $("#main");
  if (!state){ main.innerHTML = `<div class="page"><div class="note">…</div></div>`; return; }
  if (view.kind === "detail") return renderDetail(main);
  if (view.kind === "chat") return renderChat(main);
  const installedOnly = view.kind === "installed";
  let models = state.models.filter(m => !installedOnly || m.installed);
  const rec = models.filter(m => m.recommended && m.tier !== "no");
  if (use !== "all") models = models.filter(m => m.strengths.includes(use))
    .slice().sort((a,b)=>({fast:0,ok:1,no:2}[a.tier]-{fast:0,ok:1,no:2}[b.tier])
      || a.size_gb-b.size_gb);
  if (query) models = models.filter(m =>
    (m.name+" "+m.platform+" "+m.tag+" "+m.note+" "+m.strengths.join(" "))
      .toLowerCase().includes(query));
  const best = state.models.find(m => m.tag === state.best_tag);
  const banner = updateInfo && updateInfo.update
    ? `<div class="banner show"><b>${esc(u.new_version)} ${esc(updateInfo.latest)}</b>
       <button class="get" id="dlupd">${esc(u.download_update)}</button></div>` : "";
  const hero = (!installedOnly && best) ? `<div class="hero">${iconHTML(best)}
    <div class="rmid"><div class="rmeta">${esc(u.best_title)}</div>
    <h2>${esc(best.name)}</h2><div class="rtag">${esc(best.note)}</div>
    <div class="rmeta">${best.size_gb} GB ·
      <span class="tier-${best.tier}">${esc(u["tier_"+best.tier])}</span></div></div>
    ${best.installed ? getBtn(best)
      : `<button class="get big" data-get="${esc(best.tag)}">${esc(u.best_deploy)}</button>`}
    </div>` : "";
  main.innerHTML = `<div class="page">
    <h1>${esc(installedOnly ? u.nav_installed : u.title)}</h1>${banner}${hero}
    <div class="lede">${esc(u.sub)}</div>
    <div class="searchbox"><input id="q" placeholder="${esc(u.search)}" value="${esc(query)}"></div>
    <div class="tabs">${USES.map(k=>`<button class="tab ${use===k?"on":""}" data-use="${k}">
      ${esc(k==="all"?u.all:u["use_"+k])}</button>`).join("")}</div>
    ${!installedOnly && use==="all" && !query && rec.length ? `<section>
      <div class="sec-head"><h2>${esc(u.recommended)}</h2></div>
      <div class="grid">${rec.map(row).join("")}</div></section>` : ""}
    <section><div class="sec-head"><h2>${esc(installedOnly?u.nav_installed:u.all_models)}${installedOnly?"":" · "+esc(u.models_count.replace("{count}",state.models.length))}</h2></div>
    ${models.length ? `<div class="grid">${models.map(row).join("")}</div>`
      : `<div class="note">${esc(installedOnly?u.installed_empty:"—")}</div>`}
    </section></div>`;
  const dl = $("#dlupd");
  if (dl) dl.onclick = async ()=>{ dl.disabled = true; dl.textContent = u.updating;
    try{ const r = await api("/api/download-update", {});
      toast(r.path || u.done);
    }catch(e){ toast(String(e.message||e)); }
    dl.disabled = false; dl.textContent = u.download_update; };
  const q = $("#q");
  q.oninput = ()=>{ query = q.value.trim().toLowerCase();
    const pos = q.selectionStart; render();
    const nq = $("#q"); nq.focus(); nq.setSelectionRange(pos,pos); };
  document.querySelectorAll("[data-use]").forEach(b=>b.onclick=()=>{use=b.dataset.use;render();});
  bindRows(main);
}
function renderDetail(main){
  const u = ui(), m = state.models.find(x=>x.tag===view.tag);
  if (!m){ view={kind:"discover"}; return render(); }
  const running = job && job.tag===m.tag && job.status==="running";
  main.innerHTML = `<div class="page">
    <button class="back" id="back">‹ ${esc(u.back)}</button>
    <div class="dhead">${iconHTML(m,true)}<div><h1>${esc(m.name)}</h1>
      <div class="lede">${esc(m.platform)} · ${m.size_gb} GB ·
      <span class="tier-${m.tier}">${esc(u["tier_"+m.tier])}</span></div>
      <div class="dactions">${m.installed
        ? `<button class="get big" id="gochat">${esc(u.nav_chat)}</button>
           <button class="ghost" id="remove">${esc(u.remove)}</button>`
        : (m.engine && m.engine !== "ollama")
        ? `<button class="get big" disabled>${esc(u.how_install)}</button>`
        : `<button class="get big" data-get="${esc(m.tag)}" ${running?"disabled":""}>
             ${esc(running?u.deploying+" "+(+job.progress||0).toFixed(1)+"%":u.get)}</button>`}
      </div>
      ${running?`<div class="prog"><i style="width:${job.progress||0}%"></i></div>
        <div class="progtext"><b>${(+job.progress||0).toFixed(1)}%</b> ${esc(job.message||"")}<br>
        ${esc(progressLine(job))}
        <button class="ghost" id="canceldeploy">${esc(u.cancel_deploy)}</button></div>`:""}
      ${(m.engine && m.engine !== "ollama")?`<p class="desc">${esc(u.comfyui_steps)}</p>`:""}
    </div></div>
    <section><div class="sec-head"><h2>${esc(u.details)}</h2></div>
    <p class="desc">${esc(m.note)}</p>
    <dl class="info">
      <div><dt>${esc(u.size)}</dt><dd>${m.size_gb} GB</dd></div>
      <div><dt>${esc(u.params)}</dt><dd>${m.params_b}B</dd></div>
      <div><dt>${esc(u.platform)}</dt><dd>${esc(m.platform)}</dd></div>
      <div><dt>${esc(u.tag)}</dt><dd>${esc(m.tag)}</dd></div>
      <div><dt>${esc(u.engine_label)}</dt><dd>${esc(m.engine==="comfyui"?"ComfyUI":"Ollama")}</dd></div>
    </dl></section></div>`;
  const cd = $("#canceldeploy");
  if (cd) cd.onclick = async ()=>{ await api("/api/cancel",{id:job.id});
    job = null; await load(); view={kind:"detail",tag:m.tag}; renderSide(); render(); };
  $("#back").onclick = ()=>{ view={kind:"discover"}; renderSide(); render(); };
  bindRows(main);
  const gc = $("#gochat"); if (gc) gc.onclick=()=>{ chatTag=m.tag;
    view={kind:"chat"}; renderSide(); render(); };
  const rm = $("#remove"); if (rm) rm.onclick=()=>confirmModal(u.remove,
    u.confirm_remove, async ()=>{ await api("/api/remove",{tag:m.tag});
      view={kind:"installed"}; await load(); });
}
function renderChat(main){
  const u = ui();
  const opts = state.installed.map(t =>
    `<option ${t===chatTag?"selected":""}>${esc(t)}</option>`).join("");
  main.innerHTML = `<div id="chatwrap">
    <h1>${esc(u.nav_chat)}</h1>
    <div id="msgs">${state.installed.length?"":`<div class="note">${esc(u.chat_first)}</div>`}</div>
    <form id="chatform"><select id="chatmodel">${opts}</select>
      <input id="chatinput" placeholder="${esc(u.chat_ph)}" autocomplete="off">
      <button class="get big" type="submit">${esc(u.send)}</button></form></div>`;
  const sel = $("#chatmodel"); if (sel) sel.onchange=()=>chatTag=sel.value;
  $("#chatform").onsubmit = async e=>{
    e.preventDefault();
    const input = $("#chatinput"), text = input.value.trim();
    if (!text || !chatTag) return;
    input.value = "";
    addMsg(text,"me"); const wait = addMsg(u.thinking,"ai");
    try{ const r = await api("/api/chat",{tag:chatTag,message:text});
      wait.textContent = r.reply || "—";
    }catch(err){ wait.textContent = String(err.message||err); }
    $("#msgs").scrollTop = 1e9;
  };
}
function addMsg(text, who){ const d=document.createElement("div");
  d.className="msg "+who; d.textContent=text; $("#msgs").appendChild(d);
  $("#msgs").scrollTop=1e9; return d; }
let modalOk = null;
function confirmModal(title, body, onOk){
  $("#mtitle").textContent=title; $("#mbody").textContent=body;
  $("#mcancel").textContent=ui().cancel; $("#mok").textContent=ui().confirm_get;
  modalOk=onOk; $("#modal").classList.add("show");
}
$("#mcancel").onclick=()=>$("#modal").classList.remove("show");
$("#mok").onclick=async()=>{ $("#modal").classList.remove("show");
  if (modalOk) await modalOk(); };
function confirmDeploy(tag){
  const u=ui(), m=state.models.find(x=>x.tag===tag);
  let body = u.confirm_body.replace("{name}",m.name).replace("{size}",m.size_gb);
  const free = state.hardware.disk_free_gb;
  if (free && free < m.size_gb * 1.15)
    body += " " + u.disk_low.replace("{need}", m.size_gb).replace("{free}", free);
  confirmModal(u.confirm_title, body,
    async ()=>{ try{ job = await api("/api/deploy",{tag,lang});
        view={kind:"detail",tag}; renderSide(); render(); pollJob();
      }catch(e){ toast(e.message === "busy" ? u.busy : String(e.message||e)); } });
}
async function pollJob(){
  if (!job) return;
  try{ job = await api("/api/job?id="+encodeURIComponent(job.id)); }catch(e){ return; }
  render();
  if (job.status==="running"){ setTimeout(pollJob, 500); return; }
  toast(job.status==="done" ? ui().done : (job.message || ui().failed));
  const tag = job.tag; job = null; chatTag = tag; await load();
  view={kind:"detail",tag}; renderSide(); render();
}
setInterval(()=>fetch("/__ping").catch(()=>{}), 5000);
load().catch(e=>{ $("#main").innerHTML =
  `<div class="page"><div class="note">${esc(String(e))}</div></div>`; });
</script>
</body>
</html>
"""
