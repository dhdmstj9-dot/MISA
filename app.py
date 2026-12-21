import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="미사고에서 탈출하기", layout="wide")

html_code = """<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>미사고에서 탈출하기</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; }
    body {
      font-family: 'Pretendard', 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif;
      background: #0a0c10; color: #f3f4f6; height: 100vh; overflow: hidden;
      display: flex; justify-content: center; align-items: center;
    }
    #game-container {
      position: relative; width: 100%; max-width: 960px; height: 100vh; max-height: 600px;
      background: #111827; border: 2px solid #273248; border-radius: 12px;
      overflow: hidden; box-shadow: 0 20px 50px rgba(0, 0, 0, 0.8);
    }

    /* 화면 흔들림 (갑툭튀/펑) 효과 */
    .shake {
      animation: screenShake 0.45s cubic-bezier(.36,.07,.19,.97) both;
    }
    @keyframes screenShake {
      10%, 90% { transform: translate3d(-4px, 2px, 0); }
      20%, 80% { transform: translate3d(6px, -4px, 0); }
      30%, 50%, 70% { transform: translate3d(-9px, 5px, 0); }
      40%, 60% { transform: translate3d(9px, -5px, 0); }
    }

    /* 갑툭튀 확대 효과 */
    .jumpscare {
      animation: jumpPop 0.28s ease-out forwards;
      z-index: 28 !important;
    }
    @keyframes jumpPop {
      0% { transform: scale(0.35) translateY(60px); opacity: 0.4; }
      65% { transform: scale(1.65) translateY(15px); opacity: 1; }
      100% { transform: scale(1.45) translateY(10px); opacity: 1; }
    }

    /* 펑! / 딩동댕! / PERFECT! 효과 텍스트 */
    #boom-text {
      position: absolute; top: 38%; left: 50%; transform: translate(-50%, -50%) scale(0);
      font-size: 4.5rem; font-weight: 900; color: #facc15;
      text-shadow: 0 0 24px #dc2626, 4px 4px 0 #991b1b;
      z-index: 32; pointer-events: none; display: none; white-space: nowrap;
    }
    .boom-pop {
      display: block !important;
      animation: boomAnim 0.7s ease-out forwards;
    }
    @keyframes boomAnim {
      0% { transform: translate(-50%, -50%) scale(0.2) rotate(-12deg); opacity: 1; }
      50% { transform: translate(-50%, -50%) scale(1.25) rotate(6deg); opacity: 1; }
      100% { transform: translate(-50%, -50%) scale(1.05) rotate(0deg); opacity: 0; }
    }

    /* 폭죽 캔버스 */
    #fireworks-canvas {
      position: absolute; inset: 0; width: 100%; height: 100%;
      pointer-events: none; z-index: 44; display: none;
    }

    /* 2층 타이머 & 움직이는 투명망토 버튼 */
    #timer-bar {
      position: absolute; top: 56px; left: 50%; transform: translateX(-50%);
      background: rgba(153, 27, 27, 0.92); border: 2px solid #fca5a5;
      color: #fff; font-weight: 900; font-size: 1.2rem;
      padding: 6px 20px; border-radius: 20px; z-index: 34; display: none;
      box-shadow: 0 0 18px rgba(239, 68, 68, 0.7);
    }
    #moving-cloak-btn {
      position: absolute; padding: 14px 24px; font-size: 1.15rem; font-weight: 900;
      color: #0c4a6e; background: linear-gradient(135deg, #bae6fd, #38bdf8);
      border: 3px solid #fff; border-radius: 14px; cursor: pointer;
      box-shadow: 0 0 24px rgba(56, 189, 248, 0.9);
      z-index: 36; display: none; white-space: nowrap;
      transition: left 0.38s linear, top 0.38s linear;
    }
    .spin-btn {
      animation: spinCloak 1.1s linear infinite;
    }
    @keyframes spinCloak {
      from { transform: rotate(0deg) scale(1); }
      50% { transform: rotate(180deg) scale(1.08); }
      to { transform: rotate(360deg) scale(1); }
    }

    /* 보건실 리듬게임 UI */
    #rhythm-modal {
      position: absolute; inset: 0; background: rgba(2, 6, 23, 0.88);
      display: none; flex-direction: column; justify-content: center; align-items: center;
      z-index: 38; gap: 18px;
    }
    .rhythm-title { font-size: 1.6rem; font-weight: 800; color: #38bdf8; }
    .rhythm-sub { font-size: 1rem; color: #cbd5e1; text-align: center; padding: 0 16px; }
    #rhythm-track {
      position: relative; width: 90%; max-width: 520px; height: 64px;
      background: #1e293b; border: 3px solid #475569; border-radius: 32px; overflow: hidden;
    }
    #rhythm-zone {
      position: absolute; top: 0; bottom: 0; width: 100px; left: 210px;
      background: rgba(52, 211, 153, 0.35); border-left: 3px solid #34d399; border-right: 3px solid #34d399;
    }
    #rhythm-marker {
      position: absolute; top: 8px; width: 22px; height: 48px;
      background: #facc15; border-radius: 8px; box-shadow: 0 0 14px #facc15; left: 0px;
    }
    #rhythm-score { font-size: 1.25rem; font-weight: 800; color: #fde047; }
    #rhythm-hit-btn {
      padding: 14px 44px; font-size: 1.2rem; font-weight: 900; color: #0f172a;
      background: #34d399; border: none; border-radius: 12px; cursor: pointer;
      box-shadow: 0 6px 20px rgba(52, 211, 153, 0.5);
    }
    #rhythm-hit-btn:active { transform: scale(0.95); }

    #hud {
      position: absolute; top: 0; left: 0; right: 0; padding: 12px 20px;
      display: flex; justify-content: space-between; align-items: center;
      background: linear-gradient(to bottom, rgba(0,0,0,0.85), transparent); z-index: 30;
    }
    .hud-group { display: flex; gap: 10px; align-items: center; }
    .badge {
      background: rgba(17, 24, 39, 0.9); border: 1px solid #4b5563;
      padding: 5px 12px; border-radius: 20px; font-weight: 700; font-size: 0.9rem;
    }
    #floor-badge { color: #fbbf24; border-color: #d97706; }
    #item-badge { color: #60a5fa; border-color: #2563eb; display: none; }
    #restart-top-btn {
      background: rgba(31, 41, 55, 0.9); color: #e5e7eb; border: 1px solid #4b5563;
      padding: 5px 12px; border-radius: 8px; cursor: pointer; font-size: 0.85rem;
    }
    #restart-top-btn:hover { background: #374151; }

    .scene-bg { position: absolute; inset: 0; transition: background 0.6s ease; }
    .bg-black { background: #000; }
    .bg-corridor { background: linear-gradient(180deg, #0f172a 0%, #1e293b 55%, #090d16 100%); }
    .bg-creative { background: linear-gradient(180deg, #0c2d48 0%, #145da0 60%, #0a192f 100%); }
    .bg-restroom { background: linear-gradient(180deg, #1a2e1a 0%, #2d4a22 55%, #0f1a0f 100%); }
    .bg-class { background: linear-gradient(180deg, #3b1d1d 0%, #5c2828 55%, #1c0f0f 100%); }
    .bg-floor4 { background: linear-gradient(180deg, #1f1b38 0%, #312e81 55%, #0f1024 100%); }
    .bg-window { background: linear-gradient(180deg, #0f2942 0%, #1d4ed8 55%, #091529 100%); }
    .bg-floor3 { background: linear-gradient(180deg, #1e293b 0%, #334155 55%, #0f172a 100%); }
    .bg-library { background: linear-gradient(180deg, #2d1e12 0%, #4a321f 55%, #1c120a 100%); }
    .bg-infolab { background: linear-gradient(180deg, #082f49 0%, #0c4a6e 55%, #020617 100%); }
    .bg-floor1 { background: linear-gradient(180deg, #1e293b 0%, #334155 55%, #0f172a 100%); }
    .bg-nurse { background: linear-gradient(180deg, #ecfeff 0%, #cffafe 55%, #67e8f9 100%); }
    .bg-gate { background: linear-gradient(180deg, #020617 0%, #0f172a 55%, #1e1b4b 100%); }

    #bookshelf-deco {
      position: absolute; inset: 0; display: none; pointer-events: none; z-index: 5;
      background-image:
        repeating-linear-gradient(90deg, rgba(20,10,5,0.45) 0px, rgba(20,10,5,0.45) 14px, transparent 14px, transparent 120px),
        repeating-linear-gradient(180deg, rgba(0,0,0,0.45) 0px, rgba(0,0,0,0.45) 8px, transparent 8px, transparent 76px);
    }
    #pc-deco {
      position: absolute; inset: 0; display: none; pointer-events: none; z-index: 5;
      background-image:
        repeating-linear-gradient(90deg, rgba(56,189,248,0.12) 0px, rgba(56,189,248,0.12) 60px, transparent 60px, transparent 140px),
        linear-gradient(to top, rgba(15,23,42,0.85) 0%, transparent 45%);
    }

    .scene-label {
      position: absolute; top: 58px; left: 50%; transform: translateX(-50%);
      font-size: 0.95rem; font-weight: 700; letter-spacing: 0.12em; color: rgba(255,255,255,0.85);
      background: rgba(0,0,0,0.55); padding: 5px 18px; border-radius: 20px; z-index: 15; display: none;
    }

    /* 타이틀 화면 */
    #title-screen {
      position: absolute; inset: 0; z-index: 50;
      background: linear-gradient(180deg, #0b132b 0%, #1c2541 55%, #0f172a 100%);
      display: flex; flex-direction: column; justify-content: center; align-items: center;
    }
    .school-silhouette {
      position: absolute; bottom: 0; width: 100%; height: 42%; background: #070b14;
      clip-path: polygon(0% 100%, 0% 35%, 12% 35%, 12% 20%, 35% 20%, 35% 10%, 65% 10%, 65% 20%, 88% 20%, 88% 35%, 100% 35%, 100% 100%);
    }
    .school-sign {
      position: relative; z-index: 2; font-size: 1.05rem; letter-spacing: 0.35em;
      color: #93c5fd; background: rgba(15,23,42,0.85); border: 1px solid #3b82f6;
      padding: 6px 18px; border-radius: 6px; margin-bottom: 18px;
    }
    .game-title {
      position: relative; z-index: 2; font-size: 3.1rem; font-weight: 800; color: #fff;
      text-shadow: 0 0 24px rgba(239,68,68,0.6), 0 4px 10px rgba(0,0,0,0.9);
      margin-bottom: 36px; text-align: center; padding: 0 16px;
    }
    #start-btn {
      position: relative; z-index: 2; padding: 14px 48px; font-size: 1.25rem; font-weight: 700;
      color: #fff; background: linear-gradient(135deg, #dc2626, #991b1b);
      border: 2px solid #fca5a5; border-radius: 10px; cursor: pointer;
      box-shadow: 0 8px 25px rgba(220,38,38,0.45); transition: transform 0.15s;
    }
    #start-btn:hover { transform: translateY(-2px) scale(1.03); }

    /* 눈 깜빡임 */
    #eyelid-top, #eyelid-bottom {
      position: absolute; left: 0; width: 100%; height: 52%; background: #000;
      z-index: 40; pointer-events: none; transition: transform 0.8s ease-in-out;
    }
    #eyelid-top { top: 0; transform: translateY(-100%); }
    #eyelid-bottom { bottom: 0; transform: translateY(100%); }
    .eyes-closed #eyelid-top, .eyes-closed #eyelid-bottom { transform: translateY(0%); }

    /* 캐릭터/연출 스테이지 */
    #stage-visual {
      position: absolute; top: 82px; left: 50%; transform: translateX(-50%);
      width: 100%; max-width: 720px; height: 320px;
      display: flex; justify-content: center; align-items: flex-end; gap: 36px;
      z-index: 12; pointer-events: none;
    }
    .char-card { display: none; flex-direction: column; align-items: center; position: relative; }
    .char-tag {
      margin-top: 4px; background: rgba(0,0,0,0.65); padding: 2px 12px;
      border-radius: 12px; font-size: 0.85rem; font-weight: 700; color: #f9fafb;
    }
    .nag-bubble {
      position: absolute; background: #fff; color: #111827; font-weight: 800; font-size: 0.85rem;
      padding: 6px 12px; border-radius: 12px; border: 2px solid #ef4444;
      box-shadow: 0 4px 12px rgba(0,0,0,0.4); animation: pop 0.4s ease; white-space: nowrap;
    }
    @keyframes pop { from { transform: scale(0.5); opacity: 0; } to { transform: scale(1); opacity: 1; } }

    #gas-layer {
      position: absolute; inset: 0; pointer-events: none; z-index: 16; display: none;
      background: radial-gradient(circle at 30% 60%, rgba(74, 222, 128, 0.45), transparent 55%),
                  radial-gradient(circle at 70% 45%, rgba(34, 197, 94, 0.45), transparent 55%),
                  radial-gradient(circle at 50% 80%, rgba(22, 163, 74, 0.55), transparent 60%);
      animation: gasPulse 2.2s infinite alternate ease-in-out;
    }
    @keyframes gasPulse {
      from { opacity: 0.45; transform: scale(1); }
      to { opacity: 0.9; transform: scale(1.06); }
    }

    #name-modal {
      position: absolute; inset: 0; background: rgba(0,0,0,0.68);
      display: none; justify-content: center; align-items: center; z-index: 35;
    }
    .modal-box {
      background: #1f2937; border: 2px solid #60a5fa; border-radius: 14px;
      padding: 28px 32px; width: 90%; max-width: 380px; text-align: center;
    }
    .modal-box h2 { font-size: 1.35rem; margin-bottom: 16px; }
    #name-input {
      width: 100%; padding: 12px; font-size: 1.05rem; border-radius: 8px;
      border: 1px solid #4b5563; background: #111827; color: #fff; margin-bottom: 14px; text-align: center;
    }
    #name-submit-btn {
      width: 100%; padding: 11px; font-size: 1rem; font-weight: 700;
      color: #fff; background: #2563eb; border: none; border-radius: 8px; cursor: pointer;
    }

    #choices-container {
      position: absolute; top: 44%; left: 50%; transform: translate(-50%, -50%);
      display: none; flex-direction: column; gap: 12px; width: 85%; max-width: 460px; z-index: 25;
    }
    .choice-btn {
      padding: 14px 20px; font-size: 1.05rem; font-weight: 700; color: #f9fafb;
      background: rgba(17, 24, 39, 0.92); border: 2px solid #6b7280; border-radius: 10px;
      cursor: pointer; transition: all 0.15s ease;
    }
    .choice-btn:hover { background: #1f2937; border-color: #fbbf24; color: #fbbf24; transform: scale(1.02); }

    #overlay-screen {
      position: absolute; inset: 0; background: rgba(0,0,0,0.82);
      display: none; flex-direction: column; justify-content: center; align-items: center;
      z-index: 45; text-align: center; padding: 24px;
    }
    #overlay-title { font-size: 2.3rem; font-weight: 800; margin-bottom: 12px; }
    #overlay-desc { font-size: 1.12rem; color: #d1d5db; margin-bottom: 26px; max-width: 480px; line-height: 1.6; }
    #overlay-btn {
      padding: 12px 32px; font-size: 1.05rem; font-weight: 700; color: #fff;
      background: #dc2626; border: none; border-radius: 8px; cursor: pointer;
    }

    #dialogue-box {
      position: absolute; bottom: 18px; left: 50%; transform: translateX(-50%);
      width: 92%; min-height: 132px; background: rgba(15, 23, 42, 0.94);
      border: 2px solid #475569; border-radius: 14px; padding: 22px 24px 18px;
      z-index: 20; cursor: pointer; display: none;
    }
    #speaker-name {
      position: absolute; top: -16px; left: 20px; background: #1e293b; border: 2px solid #60a5fa;
      color: #93c5fd; padding: 3px 16px; border-radius: 8px; font-weight: 700; font-size: 0.95rem;
      transition: transform 0.3s, color 0.3s;
    }
    .name-flash { color: #fde047 !important; border-color: #facc15 !important; transform: scale(1.12); }
    #dialogue-text { font-size: 1.1rem; line-height: 1.6; color: #f1f5f9; min-height: 52px; }
    #next-hint { position: absolute; bottom: 10px; right: 18px; font-size: 0.85rem; color: #94a3b8; }
  </style>
</head>
<body>
  <div id="game-container">
    <div id="scene-bg" class="scene-bg bg-black"></div>
    <div id="bookshelf-deco"></div>
    <div id="pc-deco"></div>
    <div id="gas-layer"></div>
    <canvas id="fireworks-canvas"></canvas>
    <div id="boom-text">펑!!</div>
    <div id="scene-label" class="scene-label">5층 복도</div>
    <div id="timer-bar">남은 시간: 7.0초</div>
    <button id="moving-cloak-btn" class="spin-btn">✨ 투명망토 쓰기!</button>

    <!-- 보건실 리듬게임 -->
    <div id="rhythm-modal">
      <div class="rhythm-title">보건실 리듬게임!</div>
      <div class="rhythm-sub">노란 막대가 초록 구역에 들어왔을 때 버튼(또는 스페이스바)을 3번 맞추세요!</div>
      <div id="rhythm-track">
        <div id="rhythm-zone"></div>
        <div id="rhythm-marker"></div>
      </div>
      <div id="rhythm-score">성공: 0 / 3</div>
      <button id="rhythm-hit-btn">지금 누르기! (SPACE)</button>
    </div>

    <!-- 상단 HUD -->
    <div id="hud">
      <div class="hud-group">
        <div id="floor-badge" class="badge">현재: 5층</div>
        <div id="item-badge" class="badge">아이템: 투명망토(일회용)</div>
      </div>
      <button id="restart-top-btn">처음으로</button>
    </div>

    <!-- 캐릭터 SVG 영역 -->
    <div id="stage-visual">
      <!-- 경주쌤 (꽉 찬 중단발, 투명망토) -->
      <div id="char-gyeongju" class="char-card">
        <svg width="210" height="260" viewBox="0 0 210 260">
          <path d="M52,65 C52,20 158,20 158,65 L164,155 C164,168 148,175 130,175 L80,175 C62,175 46,168 46,155 Z" fill="#2b1b17"/>
          <path d="M58,255 L68,162 C78,150 132,150 142,162 L152,255 Z" fill="#3b82f6"/>
          <path d="M90,154 L105,180 L120,154 Z" fill="#e0f2fe"/>
          <rect x="93" y="130" width="24" height="28" rx="8" fill="#fde2c4"/>
          <ellipse cx="105" cy="95" rx="36" ry="40" fill="#fde2c4"/>
          <path d="M64,88 C64,34 146,34 146,88 C134,62 118,58 105,70 C92,58 76,62 64,88 Z" fill="#2b1b17"/>
          <path d="M64,80 L60,158 C68,162 75,160 76,148 L74,95 Z" fill="#2b1b17"/>
          <path d="M146,80 L150,158 C142,162 135,160 134,148 L136,95 Z" fill="#2b1b17"/>
          <circle cx="91" cy="96" r="4" fill="#1f2937"/>
          <circle cx="119" cy="96" r="4" fill="#1f2937"/>
          <path d="M96,115 Q105,123 114,115" stroke="#e11d48" stroke-width="3" fill="none" stroke-linecap="round"/>
          <g transform="translate(115, 165)">
            <path d="M10,12 Q45,-12 75,12 L68,68 Q40,56 12,72 Z" fill="rgba(186,230,253,0.75)" stroke="#bae6fd" stroke-width="3"/>
            <text x="42" y="45" font-size="11" fill="#e0f2fe" text-anchor="middle" font-weight="bold">투명망토</text>
          </g>
        </svg>
        <div class="char-tag">경주쌤</div>
      </div>

      <!-- 하영쌤 (꽉 찬 단발 + 안경) -->
      <div id="char-hayoung" class="char-card">
        <div id="nag-container"></div>
        <svg width="210" height="260" viewBox="0 0 210 260">
          <path d="M55,65 C55,22 155,22 155,65 L156,136 C156,144 140,148 105,148 C70,148 54,144 54,136 Z" fill="#1f1614"/>
          <path d="M60,255 L70,162 C82,150 128,150 140,162 L150,255 Z" fill="#dc2626"/>
          <rect x="93" y="130" width="24" height="28" rx="8" fill="#fde2c4"/>
          <ellipse cx="105" cy="95" rx="35" ry="39" fill="#fde2c4"/>
          <path d="M64,86 C64,34 146,34 146,86 C132,64 118,62 105,68 C92,62 78,64 64,86 Z" fill="#1f1614"/>
          <path d="M64,78 L60,136 C68,140 76,138 76,126 L75,92 Z" fill="#1f1614"/>
          <path d="M146,78 L150,136 C142,140 134,138 134,126 L135,92 Z" fill="#1f1614"/>
          <rect x="78" y="88" width="22" height="15" rx="4" fill="rgba(255,255,255,0.35)" stroke="#111827" stroke-width="3"/>
          <rect x="110" y="88" width="22" height="15" rx="4" fill="rgba(255,255,255,0.35)" stroke="#111827" stroke-width="3"/>
          <line x1="100" y1="95" x2="110" y2="95" stroke="#111827" stroke-width="3"/>
          <circle cx="89" cy="95" r="3" fill="#111827"/>
          <circle cx="121" cy="95" r="3" fill="#111827"/>
          <path d="M78,83 L98,87" stroke="#111827" stroke-width="3"/>
          <path d="M132,83 L112,87" stroke="#111827" stroke-width="3"/>
          <path d="M93,118 Q105,110 117,118" stroke="#991b1b" stroke-width="3.5" fill="none"/>
        </svg>
        <div class="char-tag">하영쌤</div>
      </div>

      <!-- 빛나쌤 (꽉 찬 장발) -->
      <div id="char-bitna" class="char-card">
        <svg width="190" height="250" viewBox="0 0 210 260">
          <path d="M48,65 C48,18 162,18 162,65 L170,225 C170,238 148,242 105,242 C62,242 40,238 40,225 Z" fill="#2d1b12"/>
          <path d="M62,255 L72,162 C82,150 128,150 138,162 L148,255 Z" fill="#7c3aed"/>
          <rect x="93" y="130" width="24" height="28" rx="8" fill="#fde2c4"/>
          <ellipse cx="105" cy="95" rx="34" ry="38" fill="#fde2c4"/>
          <path d="M65,86 C65,34 145,34 145,86 C130,62 116,58 105,68 C94,58 80,62 65,86 Z" fill="#2d1b12"/>
          <circle cx="91" cy="95" r="3.5" fill="#111827"/>
          <circle cx="119" cy="95" r="3.5" fill="#111827"/>
          <path d="M97,114 Q105,119 113,114" stroke="#b91c1c" stroke-width="3" fill="none"/>
        </svg>
        <div class="char-tag">빛나쌤</div>
      </div>

      <!-- 혜진쌤 (꽉 찬 단발) -->
      <div id="char-hyejin" class="char-card">
        <svg width="190" height="250" viewBox="0 0 210 260">
          <path d="M55,65 C55,22 155,22 155,65 L156,136 C156,144 140,148 105,148 C70,148 54,144 54,136 Z" fill="#1c1917"/>
          <path d="M62,255 L72,162 C82,150 128,150 138,162 L148,255 Z" fill="#0d9488"/>
          <rect x="93" y="130" width="24" height="28" rx="8" fill="#fde2c4"/>
          <ellipse cx="105" cy="95" rx="34" ry="38" fill="#fde2c4"/>
          <path d="M64,86 C64,34 146,34 146,86 C132,64 118,62 105,68 C92,62 78,64 64,86 Z" fill="#1c1917"/>
          <circle cx="91" cy="95" r="3.5" fill="#111827"/>
          <circle cx="119" cy="95" r="3.5" fill="#111827"/>
          <path d="M96,115 Q105,121 114,115" stroke="#be123c" stroke-width="3" fill="none"/>
        </svg>
        <div class="char-tag">혜진쌤</div>
      </div>

      <!-- 사서쌤 (꽉 찬 장발 + 앞머리) -->
      <div id="char-librarian" class="char-card">
        <svg width="210" height="260" viewBox="0 0 210 260">
          <path d="M46,65 C46,16 164,16 164,65 L172,235 C172,248 148,252 105,252 C62,252 38,248 38,235 Z" fill="#1c1412"/>
          <path d="M60,255 L70,162 C82,150 128,150 140,162 L150,255 Z" fill="#78350f"/>
          <path d="M92,154 L105,178 L118,154 Z" fill="#fef3c7"/>
          <rect x="93" y="130" width="24" height="28" rx="8" fill="#fde2c4"/>
          <ellipse cx="105" cy="95" rx="35" ry="39" fill="#fde2c4"/>
          <path d="M63,84 C63,30 147,30 147,84 L147,76 C125,74 85,74 63,76 Z" fill="#1c1412"/>
          <path d="M63,76 L58,210 C66,214 75,212 75,200 L74,84 Z" fill="#1c1412"/>
          <path d="M147,76 L152,210 C144,214 135,212 135,200 L136,84 Z" fill="#1c1412"/>
          <path d="M64,74 C64,52 146,52 146,74 L146,84 C122,82 88,82 64,84 Z" fill="#1c1412"/>
          <circle cx="91" cy="97" r="3.8" fill="#111827"/>
          <circle cx="119" cy="97" r="3.8" fill="#111827"/>
          <path d="M95,116 Q105,112 115,116" stroke="#991b1b" stroke-width="3" fill="none" stroke-linecap="round"/>
        </svg>
        <div class="char-tag">사서쌤</div>
      </div>

      <!-- 정보실 쌤 -->
      <div id="char-infoteacher" class="char-card">
        <svg width="210" height="260" viewBox="0 0 210 260">
          <path d="M58,68 C58,26 152,26 152,68 L152,115 C152,125 140,130 105,130 C70,130 58,125 58,115 Z" fill="#111827"/>
          <path d="M58,255 L68,162 C80,150 130,150 142,162 L152,255 Z" fill="#0f766e"/>
          <path d="M94,154 L105,180 L116,154 Z" fill="#f8fafc"/>
          <rect x="93" y="130" width="24" height="28" rx="8" fill="#fde2c4"/>
          <ellipse cx="105" cy="96" rx="35" ry="38" fill="#fde2c4"/>
          <path d="M65,80 C65,36 145,36 145,80 C130,60 116,58 105,66 C94,58 80,60 65,80 Z" fill="#111827"/>
          <path d="M77,85 L97,91" stroke="#111827" stroke-width="4"/>
          <path d="M133,85 L113,91" stroke="#111827" stroke-width="4"/>
          <circle cx="90" cy="97" r="3.5" fill="#111827"/>
          <circle cx="120" cy="97" r="3.5" fill="#111827"/>
          <path d="M92,119 Q105,109 118,119" stroke="#dc2626" stroke-width="4" fill="none"/>
        </svg>
        <div class="char-tag">정보실 쌤</div>
      </div>

      <!-- 교장쌤 (꽉 찬 흑발 + 안경) -->
      <div id="char-principal" class="char-card">
        <svg width="210" height="260" viewBox="0 0 210 260">
          <path d="M58,68 C58,24 152,24 152,68 L152,112 C152,122 140,126 105,126 C70,126 58,122 58,112 Z" fill="#09090b"/>
          <path d="M56,255 L66,162 C78,148 132,148 144,162 L154,255 Z" fill="#1e293b"/>
          <path d="M92,152 L105,186 L118,152 Z" fill="#f8fafc"/>
          <path d="M101,152 L105,196 L109,152 Z" fill="#991b1b"/>
          <rect x="93" y="130" width="24" height="28" rx="8" fill="#fde2c4"/>
          <ellipse cx="105" cy="95" rx="35" ry="39" fill="#fde2c4"/>
          <path d="M64,84 C64,32 146,32 146,84 C132,58 118,56 105,64 C92,56 78,58 64,84 Z" fill="#09090b"/>
          <rect x="76" y="88" width="24" height="16" rx="4" fill="rgba(255,255,255,0.35)" stroke="#09090b" stroke-width="3.5"/>
          <rect x="110" y="88" width="24" height="16" rx="4" fill="rgba(255,255,255,0.35)" stroke="#09090b" stroke-width="3.5"/>
          <line x1="100" y1="96" x2="110" y2="96" stroke="#09090b" stroke-width="3.5"/>
          <circle cx="88" cy="96" r="3" fill="#09090b"/>
          <circle cx="122" cy="96" r="3" fill="#09090b"/>
          <path d="M95,118 Q105,124 115,118" stroke="#7c2d12" stroke-width="3" fill="none"/>
        </svg>
        <div class="char-tag">교장쌤</div>
      </div>

      <!-- 보건쌤 (꽉 찬 장발 + 마스크) -->
      <div id="char-nurse" class="char-card">
        <svg width="210" height="260" viewBox="0 0 210 260">
          <path d="M46,65 C46,16 164,16 164,65 L172,235 C172,248 148,252 105,252 C62,252 38,248 38,235 Z" fill="#231917"/>
          <path d="M58,255 L68,162 C80,150 130,150 142,162 L152,255 Z" fill="#f8fafc" stroke="#cbd5e1" stroke-width="2"/>
          <path d="M90,154 L105,180 L120,154 Z" fill="#38bdf8"/>
          <rect x="93" y="130" width="24" height="28" rx="8" fill="#fde2c4"/>
          <ellipse cx="105" cy="95" rx="35" ry="39" fill="#fde2c4"/>
          <path d="M63,84 C63,30 147,30 147,84 C132,58 118,56 105,66 C92,56 78,58 63,84 Z" fill="#231917"/>
          <path d="M63,76 L58,210 C66,214 75,212 75,200 L74,84 Z" fill="#231917"/>
          <path d="M147,76 L152,210 C144,214 135,212 135,200 L136,84 Z" fill="#231917"/>
          <circle cx="91" cy="92" r="3.8" fill="#111827"/>
          <circle cx="119" cy="92" r="3.8" fill="#111827"/>
          <rect x="78" y="102" width="54" height="25" rx="6" fill="#e0f2fe" stroke="#94a3b8" stroke-width="2"/>
          <line x1="78" y1="108" x2="66" y2="100" stroke="#94a3b8" stroke-width="2"/>
          <line x1="132" y1="108" x2="144" y2="100" stroke="#94a3b8" stroke-width="2"/>
          <line x1="86" y1="112" x2="124" y2="112" stroke="#bae6fd" stroke-width="2"/>
          <line x1="86" y1="119" x2="124" y2="119" stroke="#bae6fd" stroke-width="2"/>
        </svg>
        <div class="char-tag">보건쌤</div>
      </div>
    </div>

    <!-- 타이틀 화면 -->
    <div id="title-screen">
      <div class="school-sign">미사고등학교</div>
      <h1 class="game-title">미사고에서 탈출하기</h1>
      <button id="start-btn">START</button>
      <div class="school-silhouette"></div>
    </div>

    <div id="eyelid-top"></div>
    <div id="eyelid-bottom"></div>

    <!-- 이름 입력 창 -->
    <div id="name-modal">
      <div class="modal-box">
        <h2>이름을 적으시오</h2>
        <input id="name-input" type="text" maxlength="10" placeholder="여기에 이름 입력" />
        <button id="name-submit-btn">확인</button>
      </div>
    </div>

    <!-- 선택지 버튼 -->
    <div id="choices-container"></div>

    <!-- 오버레이 -->
    <div id="overlay-screen">
      <h2 id="overlay-title">GAME OVER</h2>
      <p id="overlay-desc"></p>
      <button id="overlay-btn">다시 선택하기</button>
    </div>

    <!-- 대화창 -->
    <div id="dialogue-box">
      <div id="speaker-name">???</div>
      <div id="dialogue-text"></div>
      <div id="next-hint">클릭해서 계속 ▶</div>
    </div>
  </div>

  <script>
    const gameContainer = document.getElementById('game-container');
    const titleScreen = document.getElementById('title-screen');
    const startBtn = document.getElementById('start-btn');
    const restartTopBtn = document.getElementById('restart-top-btn');
    const sceneBg = document.getElementById('scene-bg');
    const bookshelfDeco = document.getElementById('bookshelf-deco');
    const pcDeco = document.getElementById('pc-deco');
    const sceneLabel = document.getElementById('scene-label');
    const gasLayer = document.getElementById('gas-layer');
    const boomText = document.getElementById('boom-text');
    const timerBar = document.getElementById('timer-bar');
    const movingCloakBtn = document.getElementById('moving-cloak-btn');
    const floorBadge = document.getElementById('floor-badge');
    const itemBadge = document.getElementById('item-badge');

    const charGyeongju = document.getElementById('char-gyeongju');
    const charHayoung = document.getElementById('char-hayoung');
    const charBitna = document.getElementById('char-bitna');
    const charHyejin = document.getElementById('char-hyejin');
    const charLibrarian = document.getElementById('char-librarian');
    const charInfoTeacher = document.getElementById('char-infoteacher');
    const charPrincipal = document.getElementById('char-principal');
    const charNurse = document.getElementById('char-nurse');
    const nagContainer = document.getElementById('nag-container');

    const dialogueBox = document.getElementById('dialogue-box');
    const speakerName = document.getElementById('speaker-name');
    const dialogueText = document.getElementById('dialogue-text');
    const nextHint = document.getElementById('next-hint');

    const nameModal = document.getElementById('name-modal');
    const nameInput = document.getElementById('name-input');
    const nameSubmitBtn = document.getElementById('name-submit-btn');

    const choicesContainer = document.getElementById('choices-container');
    const overlayScreen = document.getElementById('overlay-screen');
    const overlayTitle = document.getElementById('overlay-title');
    const overlayDesc = document.getElementById('overlay-desc');
    const overlayBtn = document.getElementById('overlay-btn');

    const rhythmModal = document.getElementById('rhythm-modal');
    const rhythmMarker = document.getElementById('rhythm-marker');
    const rhythmScore = document.getElementById('rhythm-score');
    const rhythmHitBtn = document.getElementById('rhythm-hit-btn');

    const fwCanvas = document.getElementById('fireworks-canvas');
    const fwCtx = fwCanvas.getContext('2d');

    let playerName = '???';
    let isTyping = false;
    let typingTimer = null;
    let currentFullText = '';
    let scriptQueue = [];
    let scriptIndex = 0;
    let onQueueEnd = null;
    let waitingForChoice = false;
    let waitingForModal = false;

    let cloakMoveInterval = null;
    let cloakCountdownInterval = null;

    let rhythmActive = false;
    let rhythmRAF = null;
    let markerX = 0;
    let markerDir = 1;
    let rhythmHits = 0;

    let fwActive = false;
    let fwParticles = [];
    let fwRAF = null;
    let fwTimer = null;

    function clearCloakGame() {
      clearInterval(cloakMoveInterval);
      clearInterval(cloakCountdownInterval);
      cloakMoveInterval = null;
      cloakCountdownInterval = null;
      timerBar.style.display = 'none';
      movingCloakBtn.style.display = 'none';
    }

    function stopRhythmGame() {
      rhythmActive = false;
      cancelAnimationFrame(rhythmRAF);
      rhythmModal.style.display = 'none';
    }

    function stopFireworks() {
      fwActive = false;
      clearInterval(fwTimer);
      cancelAnimationFrame(fwRAF);
      fwParticles = [];
      fwCanvas.style.display = 'none';
      fwCtx.clearRect(0, 0, fwCanvas.width, fwCanvas.height);
    }

    function startFireworks() {
      fwCanvas.width = gameContainer.clientWidth;
      fwCanvas.height = gameContainer.clientHeight;
      fwCanvas.style.display = 'block';
      fwActive = true;
      fwParticles = [];

      function spawnBurst() {
        const cx = Math.random() * fwCanvas.width * 0.8 + fwCanvas.width * 0.1;
        const cy = Math.random() * fwCanvas.height * 0.45 + 60;
        const hue = Math.floor(Math.random() * 360);
        for (let i = 0; i < 42; i++) {
          const angle = (Math.PI * 2 * i) / 42;
          const speed = Math.random() * 4.5 + 1.8;
          fwParticles.push({
            x: cx, y: cy,
            vx: Math.cos(angle) * speed,
            vy: Math.sin(angle) * speed,
            alpha: 1,
            color: `hsl(${hue}, 95%, 65%)`
          });
        }
      }

      spawnBurst();
      fwTimer = setInterval(spawnBurst, 650);

      function loop() {
        if (!fwActive) return;
        fwCtx.clearRect(0, 0, fwCanvas.width, fwCanvas.height);
        for (let i = fwParticles.length - 1; i >= 0; i--) {
          const p = fwParticles[i];
          p.x += p.vx;
          p.y += p.vy;
          p.vy += 0.05;
          p.alpha -= 0.016;
          if (p.alpha <= 0) {
            fwParticles.splice(i, 1);
          } else {
            fwCtx.globalAlpha = p.alpha;
            fwCtx.fillStyle = p.color;
            fwCtx.beginPath();
            fwCtx.arc(p.x, p.y, 3.2, 0, Math.PI * 2);
            fwCtx.fill();
          }
        }
        fwCtx.globalAlpha = 1;
        fwRAF = requestAnimationFrame(loop);
      }
      loop();
    }

    function triggerShake() {
      gameContainer.classList.remove('shake');
      void gameContainer.offsetWidth;
      gameContainer.classList.add('shake');
    }

    function triggerBoom(text) {
      boomText.textContent = text || '펑!!';
      boomText.classList.remove('boom-pop');
      void boomText.offsetWidth;
      boomText.classList.add('boom-pop');
      setTimeout(() => boomText.classList.remove('boom-pop'), 750);
    }

    function hideAllVisuals() {
      clearCloakGame();
      stopRhythmGame();
      stopFireworks();
      charGyeongju.style.display = 'none';
      charHayoung.style.display = 'none';
      charBitna.style.display = 'none';
      charHyejin.style.display = 'none';
      charLibrarian.style.display = 'none';
      charInfoTeacher.style.display = 'none';
      charPrincipal.style.display = 'none';
      charNurse.style.display = 'none';
      charLibrarian.classList.remove('jumpscare');
      charLibrarian.style.opacity = '1';
      gasLayer.style.display = 'none';
      bookshelfDeco.style.display = 'none';
      pcDeco.style.display = 'none';
      nagContainer.innerHTML = '';
    }

    function setBg(cls, labelText) {
      sceneBg.className = 'scene-bg ' + cls;
      if (labelText) {
        sceneLabel.textContent = labelText;
        sceneLabel.style.display = 'block';
      } else {
        sceneLabel.style.display = 'none';
      }
    }

    function typeText(speaker, text) {
      clearInterval(typingTimer);
      speakerName.textContent = speaker;
      dialogueText.textContent = '';
      currentFullText = text;
      isTyping = true;
      nextHint.style.visibility = 'hidden';

      let i = 0;
      typingTimer = setInterval(() => {
        dialogueText.textContent += text[i];
        i++;
        if (i >= text.length) {
          clearInterval(typingTimer);
          isTyping = false;
          if (!waitingForChoice && !waitingForModal && !rhythmActive) nextHint.style.visibility = 'visible';
        }
      }, 36);
    }

    function playScript(lines, callback) {
      scriptQueue = lines;
      scriptIndex = 0;
      onQueueEnd = callback || null;
      showNextLine();
    }

    function showNextLine() {
      if (scriptIndex >= scriptQueue.length) {
        if (onQueueEnd) {
          const fn = onQueueEnd;
          onQueueEnd = null;
          fn();
        }
        return;
      }
      const line = scriptQueue[scriptIndex++];
      if (line.bg) setBg(line.bg, line.label);
      if (line.onStart) line.onStart();
      typeText(line.speaker, line.text);
    }

    function showChoices(options, promptText) {
      waitingForChoice = true;
      nextHint.style.visibility = 'hidden';
      choicesContainer.innerHTML = '';
      options.forEach(opt => {
        const btn = document.createElement('button');
        btn.className = 'choice-btn';
        btn.textContent = opt.label;
        btn.onclick = () => {
          waitingForChoice = false;
          choicesContainer.style.display = 'none';
          opt.action();
        };
        choicesContainer.appendChild(btn);
      });
      choicesContainer.style.display = 'flex';
      typeText(playerName, promptText);
    }

    function showOverlay(title, color, desc, btnText, btnColor, btnAction) {
      overlayTitle.textContent = title;
      overlayTitle.style.color = color;
      overlayDesc.textContent = desc;
      overlayBtn.textContent = btnText;
      overlayBtn.style.background = btnColor;
      overlayBtn.onclick = () => {
        overlayScreen.style.display = 'none';
        btnAction();
      };
      overlayScreen.style.display = 'flex';
    }

    function blinkEyes(callback) {
      gameContainer.classList.add('eyes-closed');
      setTimeout(() => {
        gameContainer.classList.remove('eyes-closed');
        setTimeout(() => {
          gameContainer.classList.add('eyes-closed');
          setTimeout(() => {
            gameContainer.classList.remove('eyes-closed');
            if (callback) callback();
          }, 420);
        }, 480);
      }, 650);
    }

    function startIntro() {
      titleScreen.style.display = 'none';
      overlayScreen.style.display = 'none';
      choicesContainer.style.display = 'none';
      nameModal.style.display = 'none';
      dialogueBox.style.display = 'none';
      itemBadge.style.display = 'none';
      hideAllVisuals();
      playerName = '???';
      floorBadge.textContent = '현재: 5층';
      setBg('bg-black', null);

      blinkEyes(() => {
        setBg('bg-corridor', '5층 복도');
        dialogueBox.style.display = 'block';
        playScript(
          [
            { speaker: '???', text: '여기가 어디지...?' },
            { speaker: '???', text: '나는 누구지...?' }
          ],
          () => {
            waitingForModal = true;
            nextHint.style.visibility = 'hidden';
            nameModal.style.display = 'flex';
            nameInput.value = '';
            nameInput.focus();
          }
        );
      });
    }

    function submitName() {
      playerName = nameInput.value.trim() || '이름없음';
      nameModal.style.display = 'none';
      waitingForModal = false;

      speakerName.textContent = playerName;
      speakerName.classList.add('name-flash');
      setTimeout(() => speakerName.classList.remove('name-flash'), 800);

      playScript(
        [
          { speaker: playerName, text: `아, 나는 ${playerName}이지.` },
          { speaker: playerName, text: '복도 끝에서... 무언가 발소리가 들리는 것 같다.' }
        ],
        showFloor5Choices
      );
    }

    /* 5층 복도 */
    function showFloor5Choices() {
      hideAllVisuals();
      floorBadge.textContent = '현재: 5층';
      setBg('bg-corridor', '5층 복도');
      showChoices([
        { label: '창의융합실', action: goCreative },
        { label: '화장실', action: goRestroom },
        { label: '1-8반', action: goClass18 }
      ], '어디에 숨을까?');
    }

    function goCreative() {
      hideAllVisuals();
      playScript(
        [
          {
            speaker: '내레이션', text: '서둘러 창의융합실 문을 열고 안으로 들어갔다.',
            bg: 'bg-creative', label: '5층 창의융합실',
            onStart: () => { charGyeongju.style.display = 'flex'; }
          },
          { speaker: '경주쌤', text: '어, 여기 있었구나! 이 발소리... 조심해야 해.' },
          {
            speaker: '경주쌤', text: '이걸 받아. 투명망토(일회용)야. 위급할 때 쓰고 얼른 4층으로 내려가!',
            onStart: () => { itemBadge.style.display = 'inline-block'; }
          },
          { speaker: playerName, text: '감사합니다, 경주쌤! 투명망토(일회용)를 얻었다!' }
        ],
        () => showOverlay(
          '5층 생존 성공!', '#60a5fa',
          '경주쌤에게 투명망토(일회용)를 받아 살아남았습니다. 이제 4층으로 내려갑니다!',
          '4층으로 내려가기', '#2563eb', startFloor4
        )
      );
    }

    function goRestroom() {
      hideAllVisuals();
      playScript(
        [
          {
            speaker: '내레이션', text: '급하게 화장실로 뛰어들어가 문을 잠갔다.',
            bg: 'bg-restroom', label: '5층 화장실',
            onStart: () => { gasLayer.style.display = 'block'; triggerShake(); }
          },
          { speaker: playerName, text: '콜록! 이게 무슨 냄새지? 초록색 가스가 퍼지고 있어...!' },
          { speaker: '내레이션', text: '화장실에 가득 찬 독가스를 마시고 쓰러지고 말았다.' }
        ],
        () => showOverlay(
          '독가스에 당했습니다...', '#f87171',
          '화장실은 안전한 곳이 아니었습니다. 다시 선택지로 돌아갑니다.',
          '다시 선택하기', '#dc2626', showFloor5Choices
        )
      );
    }

    function goClass18() {
      hideAllVisuals();
      playScript(
        [
          {
            speaker: '내레이션', text: '조용히 1-8반 문을 열고 숨어들었다.',
            bg: 'bg-class', label: '5층 1-8반',
            onStart: () => { charHayoung.style.display = 'flex'; triggerShake(); }
          },
          {
            speaker: '하영쌤',
            text: `${playerName}! 지금 복도에서 뛰어다닌 게 너지? 책상은 왜 이래? 교복은 또 왜 그래?`,
            onStart: () => {
              const msgs = ['복도에서 뛰지 마!', '책상 줄 맞춰!', '교복 단정히!'];
              msgs.forEach((m, idx) => {
                const b = document.createElement('div');
                b.className = 'nag-bubble';
                b.textContent = m;
                b.style.top = (15 + idx * 38) + 'px';
                b.style.left = (idx % 2 === 0 ? -95 : 155) + 'px';
                nagContainer.appendChild(b);
              });
            }
          },
          { speaker: '내레이션', text: '끝없이 이어지는 하영쌤의 잔소리에 정신이 아득해졌다...' }
        ],
        () => showOverlay(
          '하영쌤의 잔소리에 쓰러졌습니다...', '#f87171',
          '잔소리를 버티지 못했습니다. 다시 선택지로 돌아갑니다.',
          '다시 선택하기', '#dc2626', showFloor5Choices
        )
      );
    }

    /* 4층 계단 앞 */
    function startFloor4() {
      hideAllVisuals();
      floorBadge.textContent = '현재: 4층';
      setBg('bg-floor4', '4층 계단 앞');
      playScript(
        [
          { speaker: '내레이션', text: '5층을 탈출해 계단을 따라 4층으로 내려왔다.' },
          { speaker: playerName, text: '어...?! 4층 바닥이 아예 없고 바로 3층이 보이잖아!' }
        ],
        showFloor4Choices
      );
    }

    function showFloor4Choices() {
      hideAllVisuals();
      setBg('bg-floor4', '4층 계단 앞');
      showChoices([
        { label: '3층으로 뛰어내리기', action: jumpToFloor3 },
        { label: '창문으로 내려가기', action: goWindow }
      ], '어떻게 내려갈까?');
    }

    function jumpToFloor3() {
      hideAllVisuals();
      playScript(
        [
          {
            speaker: '내레이션', text: '눈을 질끈 감고 3층을 향해 그대로 뛰어내렸다!',
            bg: 'bg-floor3', label: '3층 복도',
            onStart: triggerShake
          },
          { speaker: playerName, text: '어... 멀쩡한데? 나 원래 낙법 고수였지!' },
          { speaker: '내레이션', text: '멋진 낙법으로 완벽하게 착지해 3층으로 무사히 내려왔다.' }
        ],
        startFloor3
      );
    }

    function goWindow() {
      hideAllVisuals();
      playScript(
        [
          {
            speaker: '내레이션', text: '조심스럽게 창문 밖으로 내려가려던 순간...',
            bg: 'bg-window', label: '4층 창문',
            onStart: () => {
              charBitna.style.display = 'flex';
              charHyejin.style.display = 'flex';
              triggerShake();
            }
          },
          { speaker: '빛나쌤', text: `${playerName}! 거기 창문에서 지금 뭐 하는 거야!` },
          { speaker: '혜진쌤', text: '당장 안으로 들어와! 아주 위험하게!' }
        ],
        () => showOverlay(
          '빛나쌤·혜진쌤께 걸렸습니다!', '#f87171',
          '창문으로 내려가려다 딱 걸리고 말았습니다. 다시 선택지로 돌아갑니다.',
          '다시 선택하기', '#dc2626', showFloor4Choices
        )
      );
    }

    /* 3층 도서관 */
    function startFloor3() {
      hideAllVisuals();
      floorBadge.textContent = '현재: 3층';
      setBg('bg-library', '3층 도서관');
      bookshelfDeco.style.display = 'block';
      playScript(
        [
          { speaker: '내레이션', text: '3층 도서관 안으로 조용히 들어갔다.' },
          {
            speaker: playerName,
            text: '저기 책장 뒤에... 사서쌤이 계시는 것 같다! 들키면 안 돼.',
            onStart: () => {
              charLibrarian.style.display = 'flex';
              charLibrarian.style.opacity = '0.55';
            }
          }
        ],
        showFloor3Choices
      );
    }

    function showFloor3Choices() {
      hideAllVisuals();
      setBg('bg-library', '3층 도서관');
      bookshelfDeco.style.display = 'block';
      charLibrarian.style.display = 'flex';
      charLibrarian.style.opacity = '0.55';
      showChoices([
        { label: '자리에 앉아 공부하는 척을 한다', action: libStudy },
        { label: '짐백에 앉아 있는다', action: libBeanbag },
        { label: '책에 그림을 그린다', action: libDraw }
      ], '어떻게 행동할까?');
    }

    function libStudy() {
      hideAllVisuals();
      bookshelfDeco.style.display = 'block';
      playScript(
        [
          { speaker: '내레이션', text: '조용히 자리에 앉아 열심히 공부하는 척을 했다.' },
          { speaker: '내레이션', text: '사서쌤은 만족하신 듯 그냥 지나가셨다. 휴... 살았다!' },
          { speaker: playerName, text: '지금이야! 몰래 2층으로 내려가자!' }
        ],
        startFloor2
      );
    }

    function libBeanbag() {
      hideAllVisuals();
      bookshelfDeco.style.display = 'block';
      playScript(
        [
          {
            speaker: '내레이션', text: '푹신해 보이는 짐백에 조심스럽게 앉는 순간...!',
            onStart: () => { triggerBoom('펑!!'); triggerShake(); }
          },
          {
            speaker: '사서쌤',
            text: '거기 누구야!! 도서관에서 무슨 짓이야!!',
            onStart: () => {
              charLibrarian.style.display = 'flex';
              charLibrarian.classList.add('jumpscare');
              triggerShake();
            }
          }
        ],
        () => showOverlay(
          '사서쌤께 걸렸습니다!', '#f87171',
          '짐백이 펑! 터지는 소리에 사서쌤이 바로 나타나셨습니다. 다시 선택지로 돌아갑니다.',
          '다시 선택하기', '#dc2626', showFloor3Choices
        )
      );
    }

    function libDraw() {
      hideAllVisuals();
      bookshelfDeco.style.display = 'block';
      playScript(
        [
          { speaker: '내레이션', text: '심심해서 펼쳐진 책에 슬쩍 그림을 그리기 시작했다...' },
          {
            speaker: '사서쌤',
            text: '내 소중한 책에 낙서를 해?!',
            onStart: () => {
              charLibrarian.style.display = 'flex';
              charLibrarian.classList.add('jumpscare');
              triggerShake();
            }
          },
          { speaker: '내레이션', text: '책 속에서 사서쌤이 갑툭튀로 튀어나오셨다!!' }
        ],
        () => showOverlay(
          '책에서 사서쌤이 튀어나왔습니다!', '#f87171',
          '책에 그림을 그리다가 딱 걸리고 말았습니다. 다시 선택지로 돌아갑니다.',
          '다시 선택하기', '#dc2626', showFloor3Choices
        )
      );
    }

    /* 2층 정보실 */
    function startFloor2() {
      hideAllVisuals();
      floorBadge.textContent = '현재: 2층';
      setBg('bg-infolab', '2층 정보실');
      pcDeco.style.display = 'block';
      playScript(
        [
          {
            speaker: '내레이션', text: '2층 정보실 문을 열고 들어가자마자... 딩동댕~ 종이 울렸다!',
            onStart: () => { triggerBoom('딩동댕!'); triggerShake(); }
          },
          {
            speaker: '정보실 쌤',
            text: '거기 누구야! 수업 종 쳤는데 왜 아직도 안 앉아 있어!!',
            onStart: () => { charInfoTeacher.style.display = 'flex'; triggerShake(); }
          },
          {
            speaker: playerName,
            text: '큰일 났다! 빨리 투명망토(일회용)를 써서 몰래 자리에 앉아야 해! (7초 안에 버튼을 누르자!)'
          }
        ],
        startCloakMiniGame
      );
    }

    function moveCloakButtonRandom() {
      const maxX = gameContainer.clientWidth - 200;
      const maxY = gameContainer.clientHeight - 230;
      const rx = Math.max(20, Math.floor(Math.random() * maxX));
      const ry = Math.max(105, Math.floor(Math.random() * maxY));
      movingCloakBtn.style.left = rx + 'px';
      movingCloakBtn.style.top = ry + 'px';
    }

    function startCloakMiniGame() {
      waitingForChoice = true;
      nextHint.style.visibility = 'hidden';
      typeText(playerName, '화면 전체를 돌아다니는 투명망토 버튼을 7초 안에 클릭하세요!');

      let timeLeft = 7.0;
      timerBar.textContent = `남은 시간: ${timeLeft.toFixed(1)}초`;
      timerBar.style.display = 'block';
      movingCloakBtn.style.display = 'block';
      moveCloakButtonRandom();

      cloakMoveInterval = setInterval(moveCloakButtonRandom, 430);
      cloakCountdownInterval = setInterval(() => {
        timeLeft -= 0.1;
        if (timeLeft <= 0) {
          clearCloakGame();
          waitingForChoice = false;
          triggerShake();
          showOverlay(
            '시간 초과! 실패!', '#f87171',
            '7초 안에 투명망토를 쓰지 못해 정보실 쌤께 걸렸습니다. 다시 도전하세요!',
            '다시 도전하기', '#dc2626', startCloakMiniGame
          );
        } else {
          timerBar.textContent = `남은 시간: ${timeLeft.toFixed(1)}초`;
        }
      }, 100);
    }

    movingCloakBtn.addEventListener('click', () => {
      clearCloakGame();
      waitingForChoice = false;
      itemBadge.style.display = 'none';
      hideAllVisuals();
      pcDeco.style.display = 'block';
      playScript(
        [
          { speaker: '내레이션', text: '무사히 자리에 앉아 수업을 시작했다!' },
          { speaker: '내레이션', text: '컴퓨터를 켰는데 바탕화면에 [탈출성공비법] 파일이 있다!' },
          { speaker: playerName, text: '"1층에는 교장쌤이 있는데, 교장쌤한테 도움을 요청하라"고 적혀 있네...' },
          { speaker: '내레이션', text: '그런데 책상 위 쪽지에는 "1층에는 보건쌤이 있는데, 보건쌤한테 도움을 요청하라"고 적혀 있다!' }
        ],
        showFloor1Choices
      );
    });

    /* 1층 최종 선택지 */
    function showFloor1Choices() {
      hideAllVisuals();
      floorBadge.textContent = '현재: 1층';
      setBg('bg-floor1', '1층 중앙현관');
      showChoices([
        { label: '교장쌤한테 도움을 요청한다', action: goPrincipal },
        { label: '보건쌤한테 도움을 요청한다', action: goNurse }
      ], '누구에게 도움을 요청할까?');
    }

    function goPrincipal() {
      hideAllVisuals();
      playScript(
        [
          {
            speaker: '내레이션', text: '1층에 계신 교장쌤께 달려가 도움을 요청했다.',
            bg: 'bg-floor1', label: '1층 중앙현관',
            onStart: () => { charPrincipal.style.display = 'flex'; }
          },
          { speaker: '교장쌤', text: '허허, 그래? 그럼 나랑 같이 엘리베이터를 타고 올라가 보자꾸나!' },
          { speaker: '내레이션', text: '엘리베이터 문이 닫히고... 다시 5층까지 올라와 버렸다!!' }
        ],
        () => showOverlay(
          '다시 5층으로 복귀했습니다...', '#fbbf24',
          '교장쌤과 함께 엘리베이터를 타고 5층까지 다시 올라와 버렸습니다! 5층부터 다시 시작합니다.',
          '5층으로 돌아가기', '#d97706', showFloor5Choices
        )
      );
    }

    function goNurse() {
      hideAllVisuals();
      playScript(
        [
          {
            speaker: '내레이션', text: '보건실로 달려가 보건쌤께 도움을 요청했다.',
            bg: 'bg-nurse', label: '1층 보건실',
            onStart: () => { charNurse.style.display = 'flex'; }
          },
          { speaker: '보건쌤', text: '괜찮아? 일단 침대에 누워서 조용히 아픈 척을 하고 있어봐.' },
          { speaker: playerName, text: '좋아! 리듬에 맞춰 자연스럽게 아픈 척을 해내면 교문 밖으로 나갈 수 있어!' }
        ],
        startRhythmGame
      );
    }

    /* 보건실 리듬게임 */
    function startRhythmGame() {
      rhythmActive = true;
      rhythmHits = 0;
      markerX = 0;
      markerDir = 1;
      rhythmScore.textContent = '성공: 0 / 3';
      rhythmModal.style.display = 'flex';

      function step() {
        if (!rhythmActive) return;
        markerX += markerDir * 6.2;
        if (markerX >= 492) { markerX = 492; markerDir = -1; }
        if (markerX <= 0) { markerX = 0; markerDir = 1; }
        rhythmMarker.style.left = markerX + 'px';
        rhythmRAF = requestAnimationFrame(step);
      }
      step();
    }

    function checkRhythmHit() {
      if (!rhythmActive) return;
      if (markerX >= 200 && markerX <= 315) {
        rhythmHits++;
        rhythmScore.textContent = `성공: ${rhythmHits} / 3`;
        triggerBoom('PERFECT!');
        if (rhythmHits >= 3) {
          stopRhythmGame();
          escapeEnding();
        }
      } else {
        triggerShake();
        rhythmScore.textContent = `앗, 빗나갔어요! (${rhythmHits} / 3)`;
      }
    }

    rhythmHitBtn.addEventListener('click', checkRhythmHit);
    window.addEventListener('keydown', e => {
      if (e.code === 'Space' && rhythmActive) {
        e.preventDefault();
        checkRhythmHit();
      }
    });

    /* 폭죽 탈출 엔딩 */
    function escapeEnding() {
      hideAllVisuals();
      setBg('bg-gate', '미사고등학교 교문 밖');
      startFireworks();
      playScript(
        [
          { speaker: '보건쌤', text: '조퇴 처리 완료! 어서 교문 밖으로 나가렴!' },
          { speaker: playerName, text: '드디어... 미사고등학교를 탈출했다!! 야호!!' }
        ],
        () => showOverlay(
          '탈출 성공!! 🎉', '#fde047',
          `축하합니다, ${playerName}님! 5층부터 1층까지 모든 위기를 넘기고 교문 밖으로 무사히 탈출했습니다!`,
          '처음부터 다시 플레이', '#16a34a', startIntro
        )
      );
    }

    startBtn.addEventListener('click', startIntro);
    restartTopBtn.addEventListener('click', () => {
      clearInterval(typingTimer);
      hideAllVisuals();
      titleScreen.style.display = 'flex';
      overlayScreen.style.display = 'none';
      choicesContainer.style.display = 'none';
      nameModal.style.display = 'none';
      dialogueBox.style.display = 'none';
      sceneLabel.style.display = 'none';
    });
    nameSubmitBtn.addEventListener('click', submitName);
    nameInput.addEventListener('keydown', e => { if (e.key === 'Enter') submitName(); });
    dialogueBox.addEventListener('click', () => {
      if (waitingForChoice || waitingForModal || rhythmActive) return;
      if (isTyping) {
        clearInterval(typingTimer);
        dialogueText.textContent = currentFullText;
        isTyping = false;
        nextHint.style.visibility = 'visible';
      } else {
        showNextLine();
      }
    });
  </script>
</body>
</html>
"""

components.html(html_code, height=640, scrolling=False)
