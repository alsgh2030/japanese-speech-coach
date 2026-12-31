# 일본어 회화 코치

일상 일본어를 말한 뒤, 문법과 표현을 다듬고 도쿄 표준어의 피치 악센트와 문장 억양을 연습하는 개인 프로젝트입니다. 여행, 약속, 취미처럼 일상에서 자주 쓰는 대화를 대상으로 합니다.

## 현재 구현 범위

| 상태 | 범위 |
| --- | --- |
| 구현 완료 | WAV 로드·파형·F0 분석 및 상대 음높이 정규화, Whisper Small 일본어 전사 실습, 로컬 LLM 문법·표현 교정 후보 비교 실습, Conda 환경 명세, FastAPI 상태 확인 경로, 정적 웹 화면 |
| 구현 예정 | 실서비스용 전사 확인·수정 화면, 문법·표현 모델 품질 개선 및 검증, 동일 문장 억양 비교, 웹 서비스 통합 |

웹 화면은 개발 상태를 보여주며, 백엔드의 `GET /health`는 서버 응답을 확인할 수 있습니다.

## 시작하기

이 프로젝트는 Python 3.10을 사용합니다. 아래에서 프로젝트용 환경을 만들거나, 명세에 있는 패키지가 이미 설치된 Conda 환경을 사용하세요.

```powershell
git clone https://github.com/alsgh2030/japanese-speech-coach.git
cd japanese-speech-coach
conda env create -f environment.yml
conda activate japanese-speech-coach
```

STT 실습에 필요한 PyTorch와 Transformers를 설치합니다. NVIDIA GPU 및 CUDA 12.1 환경에서 확인한 버전입니다.

```powershell
python -m pip install torch==2.5.1 --index-url https://download.pytorch.org/whl/cu121
python -m pip install transformers==4.57.6
```

GPU를 사용하지 않는 경우 첫 번째 명령의 인덱스 URL을 https://download.pytorch.org/whl/cpu 로 변경할 수 있습니다. 노트북은 CUDA 사용 가능 여부에 따라 장치를 선택합니다.

실습용 일본어 WAV 파일을 `recordings/sample.wav` 위치에 준비합니다. 개인 녹음 파일 및 모델 가중치는 Git에 포함하지 않습니다. Whisper 가중치는 최초 실행 시 Hugging Face에서 다운로드됩니다.

저장소 루트에서 JupyterLab을 시작하고 다음 실습 노트북을 엽니다.

- [01. 음성 기초 분석](notebooks/01_speech_analysis.ipynb): WAV, 파형, F0, 상대 음높이
- [02. 일본어 음성 인식](notebooks/02_speech_to_text.ipynb): 16 kHz 재샘플링, Whisper 입력 변환, 일본어 전사
- [03. 문법·표현 피드백](notebooks/03_grammar_feedback.ipynb): 확인된 전사, 로컬 LLM 구조화 응답, 교정 후보와 선택 표현, 두 방식의 실제 모델 비교

```powershell
python -m jupyterlab
```

백엔드와 프런트엔드를 확인할 때는 환경이 활성화된 별도 터미널에서 각각 한 줄씩 실행합니다.

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
python -m http.server 5173 --bind 127.0.0.1 --directory frontend
```

[웹 화면](http://127.0.0.1:5173/)과 [백엔드 상태](http://127.0.0.1:8000/health)를 브라우저에서 확인합니다. 백엔드는 `{"status":"ok"}`를 반환합니다.

## 개발 순서

1. **음성 기초 분석** — 직접 녹음한 WAV를 읽고 파형과 F0를 확인합니다. 샘플레이트, 녹음 길이, 채널 수, 무음, 클리핑, F0 추정값이 갑자기 두 배나 절반으로 바뀌는 구간을 살펴봅니다.
2. **전사 확인** — Whisper small을 일본어로 설정해 자유 발화를 전사합니다. 학습자가 전사를 확인하고 수정할 수 있게 합니다.
3. **문법과 표현 피드백** — 확인된 전사를 LLM에 전달합니다. 문법상 고칠 부분과 맥락에 따라 선택할 수 있는 자연스러운 표현을 구분합니다.
4. **피치 악센트와 억양 연습** — 같은 문장을 읽은 도쿄 표준어 기준 음성과 비교합니다. 모라와 구절의 경계를 맞추고, 화자별 음높이 차이를 고려해 상대적인 높낮이 변화를 보여줍니다.

현재 Whisper Small 다국어 모델의 일본어 전사를 합성 테스트 음성에서 확인했습니다. 입력 문장 `今日は駅で友達と会いました。`와 저장된 전사 결과가 일치했습니다. 이 단일 샘플은 동작 검증이며 자유 발화 전반의 정확도나 악센트 정확도를 보장하지 않습니다. 문법·표현 실습은 Python 표준 라이브러리로 [Ollama](https://ollama.com/download) 로컬 서버를 호출합니다. 모델 가중치는 별도 다운로드해야 합니다.

```powershell
ollama pull qwen2.5:7b-instruct
ollama list
```

7B(약 4.7 GB)는 실험 후보입니다. 모델이 문법상 올바른 문장을 바꾸거나 수정이 필요한 문장을 놓치는 사례를 확인했습니다. 문법 교정 후보와 자연스러운 표현은 별도 표시하며, 결과를 자동으로 원문에 적용하지 않습니다. 실제 응답과 실패 사례는 03번 노트북에 기록했습니다. 모델의 정답률이나 발음 평가 정확도는 아직 검증되지 않았습니다.

## 데이터와 검증 범위

- 연습에는 직접 녹음한 음성을 로컬 파일로 사용합니다. 타인의 녹음이나 공개 데이터셋을 사용할 때는 이용 조건과 재배포 허용 여부를 확인하고 출처, 버전, 라이선스를 기록합니다.
- 개인 녹음, 개인 전사본, 모델 가중치, 인증 키는 로컬에 보관합니다. 공개 노트북의 음성 및 전사 예시는 합성 테스트 샘플만 사용하며, 별도의 음성 데이터셋은 배포하지 않습니다.
- F0는 유성 구간의 기본 주파수 추정치입니다. 무성 구간이나 잡음이 있는 구간은 추정이 비거나 튈 수 있습니다. 같은 문장을 여러 기준 녹음과 비교해 정렬과 F0 표시를 검증할 때까지 점수와 발음 오류 판정은 보류합니다.
