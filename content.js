const guides=[{id:'free-llm-api',category:'무료 AI',title:'무료 LLM API로 첫 AI 자동화 시작하기',description:'Groq와 Gemini의 무료 제공 범위를 확인하고, 공개 정보로 첫 API 호출을 시험하는 방법.',date:'2026.12.06',minutes:5,tags:['API','Groq','Gemini','자동화','GPT-OSS','무료 모델']}];
guides.push(...[{"id": "static-dashboard", "category": "업무 자동화", "title": "로컬 HTML 대시보드, 작게 시작하기", "description": "공개 예시 데이터로 표와 KPI부터 만드는 최소 구현 순서.", "date": "2026.12.06", "minutes": 3, "tags": ["HTML", "Excel", "CSV", "대시보드", "업무 자동화"]}, {"id": "agent-workflow", "category": "업무 자동화", "title": "AI 사단 만들기 — Notion으로 시작하는 멀티 AI 협업 시스템", "description": "ChatGPT 사단장, AI별 업무분장, 공용 업무 DB, 자동 수신 검증, 일일 운영과 주간 개선까지 단계별로 구축합니다.", "date": "2026.12.06", "minutes": 8, "tags": ["AI 사단", "Notion", "에이전트", "검수", "MCP"]}]);
guides.push({"id": "public-web-checklist", "category": "업무 자동화", "title": "공개 웹사이트에 자료를 올리기 전 확인할 것", "description": "공개할 자료만 별도 저장소로 관리하는 작은 체크리스트.", "date": "2026.12.06", "minutes": 3, "tags": ["공개 웹사이트", "GitHub Pages", "보안", "체크리스트"]});
const categories=['전체','무료 AI','업무 자동화'];
const details={'free-llm-api':`<div class="callout"><strong>이 가이드의 목표</strong><p>무료 이용 범위를 먼저 확인한 후, 공개 자료만 사용하는 작은 테스트로 API 연결을 검증합니다. 무료 제공은 계정과 모델에 따라 달라지며, 이 사이트에서 실제 API 호출은 하지 않습니다.</p></div>
<h2>01. LLM API가 필요한 이유</h2><p>챗봇에 매번 문장을 입력하는 대신, 프로그램이 모델에 텍스트를 보내고 응답을 받아 반복 작업을 자동화할 수 있습니다. 뉴스 요약, 가이드 초안, 제목 후보 작성부터 시작하는 것이 좋습니다.</p>
<h2>02. 공급자 하나부터 선택하기</h2><ul><li><strong>Groq:</strong> <a href="https://console.groq.com/keys" target="_blank" rel="noopener noreferrer">API 키 발급</a> · <a href="https://console.groq.com/docs/rate-limits" target="_blank" rel="noopener noreferrer">사용 한도 확인</a></li><li><strong>Gemini:</strong> <a href="https://aistudio.google.com/app/apikey" target="_blank" rel="noopener noreferrer">API 키 발급</a> · <a href="https://ai.google.dev/gemini-api/docs/pricing" target="_blank" rel="noopener noreferrer">모델별 요금 확인</a></li></ul><p>처음에는 한 곳만 선택하세요. 무료 플랜에 해당하는지, 사용할 모델에 무료 요청 한도가 남아 있는지를 확인하고 유료 전환 없이 시험합니다.</p>
<h2>03. Groq API 응답 시험</h2><p>아래 예시는 Python 표준 라이브러리만 사용합니다. 실행 환경의 비밀 저장소 또는 환경 변수에 <code>GROQ_API_KEY</code>를 설정한 뒤, 새 파일 <code>test_llm.py</code>에 복사하여 <code>python test_llm.py</code>를 실행합니다. 키 값을 코드에 직접 적지 마세요.</p><div class="code-box"><div class="code-top"><span>PYTHON · test_llm.py</span><button class="copy" type="button" data-copy="api-code">복사</button></div><pre><code id="api-code"></code></pre></div><p>성공 기준은 HTTP 요청이 정상 처리되고, 모델 응답에 비어 있지 않은 텍스트가 있는 것입니다. 이 예제 코드는 실제 API 키로 실행 검증하지 않았습니다.</p>
<h2>04. 오류에 대응하기</h2><ul><li>401: 키 또는 권한이 유효한지 확인하세요.</li><li>429: 사용 한도를 확인하고 안내된 대기 시간 이후 재시도하세요.</li><li>모델 오류: 공급자의 최신 지원 모델 목록을 확인하세요.</li></ul><div class="callout warning"><strong>보안과 비용</strong><p>공개 웹페이지 HTML·JavaScript, GitHub 소스, 공유 문서에 API 키를 넣지 마세요. 회사 자료와 개인정보를 무료 외부 API에 전송하지 않습니다. 모델 제공사가 입력을 서비스 개선에 사용할 수 있으므로 이용 조건을 확인하세요. 무료 한도가 소진되면 작업을 중단하며, 자동으로 유료 모델로 전환하지 않습니다.</p></div>
<h2>05. 다음 단계</h2><p>첫 연결이 성공하면 뉴스 요약 등 한 가지 작업을 자동화하고, 결과 품질과 호출량을 기록합니다. 이후 두 번째 공급자를 대체 모델로 연결할 수 있습니다.</p>
<h2>공식 참고 자료</h2><ul class="source-list"><li><a href="https://console.groq.com/docs/quickstart" target="_blank" rel="noopener noreferrer">Groq 공식 Quickstart</a></li><li><a href="https://console.groq.com/docs/model/openai/gpt-oss-120b" target="_blank" rel="noopener noreferrer">Groq GPT-OSS 120B 모델 문서</a></li><li><a href="https://console.groq.com/docs/rate-limits" target="_blank" rel="noopener noreferrer">Groq 요청 한도</a></li><li><a href="https://ai.google.dev/gemini-api/docs/pricing" target="_blank" rel="noopener noreferrer">Gemini API 요금 및 무료 등급</a></li><li><a href="https://github.com/mnfst/awesome-free-llm-apis" target="_blank" rel="noopener noreferrer">무료 LLM API 목록 (커뮤니티 참고)</a></li></ul><p style="font-size:13px;color:var(--sub)">공식 문서 확인일: 2026년 12월 6일. 요금·모델 및 이용 가능 여부는 변경될 수 있습니다. 이 글은 독립적으로 작성한 가이드이며, 실제 계정 연결·호출 결과는 추후 검증합니다.</p>`};
details['static-dashboard']=`<h2>01. 먼저 표시할 항목 정하기</h2><p>월, 업무명, 목표, 실적, 상태 같은 컬럼으로 작은 예시 데이터를 만듭니다. 처음에는 실제 업무 자료가 아니라 가상의 데이터를 사용합니다.</p><h2>02. KPI와 필터</h2><p>전체 건수, 완료 건수, 지연 건수를 표시하고 달성률은 실적 합계 ÷ 목표 합계로 산출합니다. 목표 합계가 0이면 N/A로 표시합니다. 월과 담당자 필터가 모든 KPI와 상세 표에 동일하게 적용되도록 합니다.</p><h2>03. 구현 및 검증</h2><p>HTML은 화면 구조, CSS는 디자인, JavaScript는 집계와 필터를 담당합니다. 단일 HTML 파일로 구현하고 외부 라이브러리 없이도 열리는지 확인합니다. CSV 파싱은 따옴표와 줄바꿈을 포함한 입력을 별도 테스트해야 합니다.</p><div class="callout"><strong>완료 기준</strong><p>가상의 데이터 5건으로 합계, 필터, 빈 결과를 검증한 다음 실제 데이터 연결은 보안 규정에 따라 결정합니다.</p></div>`;
details['agent-workflow']=`<div class="callout"><strong>AI 사단이란?</strong><p>여러 AI에게 각각 같은 질문을 던지는 것이 아니라, 한 사람이 목표를 정하면 역할별 AI가 작업하고 다른 AI가 검수하는 협업 체계입니다. Notion은 공용 업무 공간, GitHub는 코드와 검증 기록을 관리하는 공간으로 사용합니다. 이 사례는 AI LAB의 시범 구축을 바탕으로 하며 모든 AI의 무인 실행이 검증된 것은 아닙니다.</p></div>
<h2>01. 조직부터 만들기</h2><p>사용자는 방향과 중요 의사결정에 집중합니다. ChatGPT가 사단장 겸 편집장, Dots가 진행 상황과 인계를 관리하는 참모장 역할을 맡습니다. 실무 AI는 역할과 권한을 나눕니다.</p>
<div class="dd-figure"><strong>AI 사단 운영 구조</strong><div class="dd-flow"><div class="dd-step"><b>사용자</b>목표·승인</div><span>→</span><div class="dd-step"><b>ChatGPT</b>배분·통합 검수</div><span>→</span><div class="dd-step"><b>실무 AI</b>조사·제작·검토</div><span>→</span><div class="dd-step"><b>Dots</b>진척·오류 추적</div></div><p>개념도: 업무 결과는 공용 DB로 돌아오며 사단장이 검수합니다. Notion 자체가 외부 AI를 실행하는 것은 아닙니다.</p></div>
<h2>02. AI별 업무분장</h2><ul><li><strong>ChatGPT:</strong> 기획, 업무 배정, 통합 개발, 최종 검수 및 발행 관리.</li><li><strong>Dots:</strong> 수신·진척·오류·누락 확인, 무료 API 원장, 주간 백로그 관리.</li><li><strong>Pickle AI:</strong> 공개 뉴스 조사, 출처 확인, 경쟁 콘텐츠 벤치마킹.</li><li><strong>Muse:</strong> 영상 스토리보드, 모션, 시각화, 동일 소재 A/B 시안.</li><li><strong>Keyring AI:</strong> 모바일 가독성, 사용자 관점 피드백, SNS 확장 조사.</li><li><strong>Claude:</strong> 독립 기술·코드 검수와 재현 시험.</li><li><strong>Gemini:</strong> 공개 자료 조사 및 독립 기사 사실 검수.</li><li><strong>Groq/Gemini API:</strong> 검증된 무료 한도 내 모델 실행 계층. Groq 뉴스 활용은 출처 고정 후 편집 문구 처리에 한정.</li><li><strong>Codex:</strong> 복잡한 코드 개발 및 테스트. 일상 업무와 중복 배정하지 않습니다.</li></ul><p>담당 지정은 실제 자동 수신·실행과 다릅니다. 도구 지원과 권한을 확인하지 못한 역할은 후보로 유지합니다.</p>
<h2>03. Notion 공용 업무 DB 구축</h2><p>본부 아래에 시작 안내, 공통 기억, 조직도, 업무 매뉴얼, 공용 업무 DB, 보고서, 오류·변경 기록을 둡니다. 업무 DB에는 업무 ID, 업무명, 담당 AI, 상태, 마감 목표일, 완료 조건, 수신 시각, 결과물 링크, 결과 및 다음 행동, 사용자 확인을 기록합니다.</p><div class="dd-figure"><strong>업무 상태 흐름</strong><div class="dd-flow"><div class="dd-step"><b>대기</b>배정</div><span>→</span><div class="dd-step"><b>진행 중</b>실제 수신</div><span>→</span><div class="dd-step"><b>검수 대기</b>결과 제출</div><span>→</span><div class="dd-step"><b>완료</b>검수 통과</div></div><p>오류·권한 제약은 확인 필요로 기록합니다. 단순히 지시를 적었다고 수신 또는 실행 성공으로 표시하지 않습니다.</p></div>
<h2>04. 첫 번째 업무를 직접 시험하기</h2><ol><li>공개 자료 조사처럼 위험이 낮은 작업 하나를 등록합니다.</li><li>담당 AI가 주소를 따로 전달받지 않고 업무를 찾는지 검증합니다.</li><li>수신 시각, 고유 확인 코드, 실행 로그와 실제 결과를 남깁니다.</li><li>별도 검수자가 결과를 재조회하고 완료 조건과 비교합니다.</li><li>자동 수신이나 예약이 지원되지 않으면 그 제약을 기록하고 검증된 경로로 대체합니다.</li></ol>
<h2>05. 실전 사례 — 매일 AI 뉴스와 Shorts 제작</h2><p>공식 발표 수집, 원문 사실 고정, 해설 기사와 영상 대본 작성, 비판적 검수, 웹 배포, 영상 렌더링 및 검수, 플랫폼별 게시를 분리합니다. 같은 소재는 하나의 콘텐츠 ID로 묶고 날짜와 URL을 중복 검사합니다.</p><div class="dd-figure"><strong>제작 파이프라인</strong><div class="dd-flow"><div class="dd-step"><b>조사</b>공식 원문</div><span>→</span><div class="dd-step"><b>제작</b>기사·영상 후보</div><span>→</span><div class="dd-step"><b>검수</b>정확성·가독성</div><span>→</span><div class="dd-step"><b>발행</b>승인·실제 URL</div></div><p>기사와 영상은 내용은 공유하되 표현은 다르게 합니다. 기사에는 배경·원리·사례를, 영상에는 핵심 시각 자료와 한 줄 대사 자막을 사용합니다.</p></div>
<h2>06. 매일 운영하고 매주 개선하기</h2><ul><li><strong>매일:</strong> 발행 목표, 실제 공개 결과, 오류·누락, AI별 진행 상태를 점검합니다.</li><li><strong>매주:</strong> 실제 결과를 기준으로 품질, 제작 시간, 사용량, 벤치마킹을 검토하고 우선 개선 과제 3개 이내를 배정합니다.</li><li><strong>매월:</strong> 채널별 확인 가능한 지표, 운영 비용, 반복 작업 자동화 효과를 비교해 확장 여부를 결정합니다.</li></ul><p>일일 정규 발행과 개선 실험은 분리합니다. 실험은 별도 브랜치에서 같은 소재를 비교하고 검증된 개선만 반영합니다. 지표가 없으면 확인 불가로 표시합니다.</p>
<h2>07. 단계별 확장 로드맵</h2><ol><li><strong>P0 안정화:</strong> 웹사이트 기사와 YouTube Shorts 각각 하루 1편 목표, 실제 게시 및 중복 방지 검증, 오류 시 보류.</li><li><strong>P1 품질:</strong> 영상 모션·음성·자막, 해설 기사 깊이, 모바일 UX, 사이트 탐색 및 검색 개선. 무료 API 원장과 독립 교차 검수는 검증 후 연결.</li><li><strong>P2 확장:</strong> Instagram의 별도 안전 영역과 게시 권한 검증, 이후 네이버 블로그 및 AI 도구·가이드·논문 지식 허브 확대.</li></ol>
<h2>08. 비용·보안·실패 처리</h2><p>무료 API는 모델별 실제 한도와 공급자 범위를 확인한 뒤 사용합니다. 예를 들어 확인된 한도의 80%를 내부 상한으로 설정하고 확정 사용량과 미결 요청을 공유 원장에 기록합니다. 동시에 여러 실행기가 접근하는 경우 원자적 예약이 필요합니다. 계정 비밀값과 비공개 업무 자료를 공개 저장소에 넣지 않습니다. 게시·결제·계정 권한 변경은 사용자 승인 범위를 확인하고 응답 불명 시 중복 실행하지 않습니다.</p>
<div class="callout"><strong>실제 구현과 계획 구분 · 2026.12.06</strong><p>AI LAB은 기사 3편의 해설형 레이아웃을 저장소에 반영했고 실제 기사/영상 후보 제작, 대사 자막 및 음성 기술 검증을 진행했습니다. 기사 정기 제작·공개 예약은 설정되었으나 첫 정기 실행은 아직 확인 전입니다. 신규 영상 범용 업로드, YouTube 정기 공개, 독립 API 교차 검수, 모든 AI의 자동 수신 및 공개 사이트 배포 상태는 별도 검증 대상입니다. 위 주간·월간 운영은 목표 체계이며 모든 기능이 이미 자동화되었다는 뜻이 아닙니다.</p></div>
<h2>참고 자료</h2><ul class="source-list"><li><a href="https://github.com/captaincatb-web/ai-lab" target="_blank" rel="noopener noreferrer">AI LAB 공개 저장소</a></li><li><a href="https://github.com/captaincatb-web/ai-lab/blob/main/docs/WORK_LOG_2026-12-06.md" target="_blank" rel="noopener noreferrer">실제 개발 기록</a></li><li><a href="#guide/free-llm-api">무료 LLM API 연결 가이드</a></li></ul>`;
details['public-web-checklist']=`<h2>01. 공개 자료만 모으기</h2><p>직접 작성한 설명이나 공개 이용이 허용된 자료만 선정합니다. 회사 내부 자료, 개인 정보, 계정 정보 및 원본 업무 데이터는 제외합니다.</p><h2>02. 공개용 저장소 분리</h2><p>공개 페이지에서 링크를 숨기는 것만으로는 접근 권한이 제한되지 않습니다. 공개용 저장소에는 공개할 파일만 넣고, 비공개 자료와 자동화 비밀값은 별도로 관리합니다.</p><h2>03. 배포 전 확인</h2><p>HTML과 JavaScript, 데이터 파일, 이미지, 메타데이터, 링크에 공개할 수 없는 내용이 없는지 확인합니다. 게시 후에는 로그아웃한 브라우저에서도 의도한 콘텐츠만 보이는지 확인합니다.</p><div class="callout"><strong>체크리스트</strong><p>공개 권한 확인 · 민감 정보 제거 · 출처 기록 · 별도 저장소 · 실제 게시 확인</p></div>`;
const example=`import os
import json
from urllib.request import Request, urlopen

key = os.environ.get("GROQ_API_KEY")
if not key:
    raise SystemExit("GROQ_API_KEY 환경 변수를 설정하세요.")

payload = {
    "model": "openai/gpt-oss-120b",
    "messages": [
        {"role": "user", "content": "AI 자동화를 한 문장으로 설명해 줘."}
    ],
    "max_completion_tokens": 300,
}
req = Request(
    "https://api.groq.com/openai/v1/chat/completions",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Authorization": "Bearer " + key,
             "Content-Type": "application/json"},
    method="POST",
)
with urlopen(req, timeout=30) as response:
    result = json.load(response)
print(result["choices"][0]["message"]["content"])`;
const cover=`<svg viewBox="0 0 280 150" fill="none" aria-hidden="true"><rect x="25" y="18" width="230" height="114" rx="13" fill="#173a2d"/><path d="M25 43H255" stroke="#779888" opacity=".5"/><circle cx="39" cy="31" r="3" fill="#d9f3a8"/><circle cx="49" cy="31" r="3" fill="#789887"/><circle cx="59" cy="31" r="3" fill="#789887"/><text x="39" y="69" font-family="monospace" font-size="12" fill="#d9f3a8">&gt; LLM API</text><path d="M40 83H139M40 94H112M40 105H128" stroke="#91b1a1" stroke-width="4" stroke-linecap="round"/><rect x="169" y="62" width="65" height="48" rx="8" fill="#d9f3a8"/><text x="201.5" y="81" text-anchor="middle" fill="#18372b" font-family="monospace" font-size="10" font-weight="bold">MODEL</text><text x="201.5" y="96" text-anchor="middle" fill="#18372b" font-family="monospace" font-size="11">{ API }</text></svg>`;
const hubs=[["news", "AI 뉴스", "NEWS", "최신 소식과 공식 발표", "정기 뉴스 수집은 아직 연결하지 않았습니다. 공식 발표를 확인할 수 있는 출처를 먼저 제공합니다.", [["공식 업데이트", "OpenAI 뉴스", "제품·연구 발표 원문", "https://openai.com/news/"], ["공식 업데이트", "Google AI Blog", "AI 연구 및 제품 소식", "https://blog.google/technology/ai/"], ["공식 업데이트", "Anthropic 뉴스", "제품과 연구 소식", "https://www.anthropic.com/news"]]], ["tools", "AI 도구", "TOOLS", "무료 API 및 유용한 도구", "무료 제공 여부와 계정별 한도는 각 공식 문서에서 확인하세요.", [["무료 API 가이드", "무료 LLM API로 첫 AI 자동화 시작하기", "Groq 및 Gemini 연결의 시작점", "#guide/free-llm-api"], ["공식 자료", "Groq API", "모델·요금·사용 한도", "https://console.groq.com/docs/rate-limits"], ["공식 자료", "Gemini API", "모델별 요금과 무료 등급", "https://ai.google.dev/gemini-api/docs/pricing"]]], ["automation", "업무 자동화", "AUTO", "대시보드·에이전트·MCP", "작은 업무부터 실험하고 실제 결과로 검증합니다.", [["실전 가이드", "로컬 HTML 대시보드, 작게 시작하기", "KPI와 필터부터 구현", "#guide/static-dashboard"], ["실전 가이드","AI 사단 만들기 — Notion으로 시작하는 멀티 AI 협업 시스템","업무분장·공용 DB·정기 운영","#guide/agent-workflow"], ["외부 참고 프로젝트", "Excel Search MCP", "msaltnet의 로컬 Excel 검색 MCP 프로젝트", "https://github.com/msaltnet/excel-search-mcp"]]], ["projects", "프로젝트", "BUILD", "직접 만드는 서비스와 공개 프로젝트", "현재 운영 중인 사이트와 시범 개발 프로젝트를 구분합니다.", [["시범 개발", "AI LAB", "지금 보고 있는 기술 지식 플랫폼. 정적 HTML v0.5", "#home"], ["구축 중","AI 사단 만들기","실전 업무분장과 일일·주간 개선 체계","#guide/agent-workflow"]]], ["devlog", "개발일지", "LOG", "개발 과정과 실제 구현 기록", "완료된 구현과 아직 검증하지 않은 기능을 구분합니다.", [["2026.12.06 · v0.5", "공개 콘텐츠 분리", "공개용 자료 중심으로 구성 및 업데이트 구조 개선", "#about"], ["2026.12.06 · v0.1", "첫 정적 웹사이트 구현", "검색·필터·상세 가이드 및 모바일 화면 구축", "#guides"]]], ["resources", "자료실", "LIBRARY", "코드·프롬프트·공식 문서", "직접 작성한 자료와 외부 참고 자료를 구분해 제공합니다.", [["자체 예제", "Python 무료 LLM API 코드", "가이드 본문에 복사 가능한 예제 수록", "#guide/free-llm-api"], ["외부 참고", "무료 LLM API 목록", "커뮤니티 관리 무료 모델 목록", "https://github.com/mnfst/awesome-free-llm-apis"]]]];

const newsArticles=[
{
  "id": "news-b29cd02dde08de01",
  "title": "업무용 챗GPT, 대형 추론 모델 요청 3.5배",
  "summary": "오픈AI가 업무용 챗GPT에서 대형 추론 모델 요청이 전체 모델 요청보다 빠르게 늘었다고 밝혔습니다.",
  "published": "2026.12.08",
  "announced": "2026.12.02",
  "source": "https://openai.com/index/the-demand-for-frontier-intelligence/",
  "sourceName": "OpenAI 경제연구팀",
  "facts": [
    "오픈AI는 2026년 4월 20일부터 11월 22일까지 챗GPT 비즈니스와 엔터프라이즈 사용자의 요청을 분석했습니다.",
    "이 기간 활성 사용자 한 명당 주간 대형 추론 모델 요청은 3.5배, 전체 모델 요청은 1.4배로 늘었습니다.",
    "엔지니어링과 정보기술 분야 사용자는 행정이나 영업 등 다른 분야 사용자보다 대형 추론 모델을 더 자주 사용했습니다."
  ],
  "practical": "복잡한 업무에 추론 모델을 시험해 보고 시간과 결과 품질은 따로 기록해 보세요.",
  "caution": "업무용 챗지피티 표본의 요청 집계이며 생산성 개선이나 전체 시장을 뜻하지 않습니다.",
  "deepDive": [
    {
      "kind": "background",
      "heading": "업무에서 추론 모델을 얼마나 쓸까",
      "body": "오픈AI는 챗GPT 비즈니스와 엔터프라이즈 사용자를 대상으로 모델이 바뀌는 동안 대형 추론 모델 사용이 어떻게 달라졌는지 조사했습니다.",
      "refs": [
        1
      ]
    },
    {
      "kind": "concept",
      "heading": "대형 추론 모델의 범위",
      "body": "보고서에서 대형 추론 모델은 더 어려운 문제를 오래 검토하도록 설계된 일부 모델을 뜻합니다. 즉시 응답형이나 소형 모델을 모두 합한 지표가 아닙니다.",
      "refs": [
        1
      ]
    },
    {
      "kind": "comparison",
      "heading": "활성 사용자당 요청 증가 비교",
      "body": "4월 20일부터 11월 22일까지 같은 표본에서 활성 사용자 한 명이 주간에 보낸 대형 추론 모델 요청은 3.5배, 전체 모델 요청은 1.4배로 늘었습니다.",
      "refs": [
        1
      ]
    },
    {
      "kind": "meaning",
      "heading": "어떤 업무에 먼저 시험해 볼까",
      "body": "기술 분야에서 사용 빈도가 더 높았다는 결과는 여러 조건을 검토하는 업무부터 시험해 볼 단서입니다. 실제 적용 시에는 소요 시간과 답변 품질을 별도로 비교해 보세요.",
      "refs": [
        1
      ]
    },
    {
      "kind": "limitations",
      "heading": "요청량과 생산성은 다르다",
      "body": "보고서는 사용 패턴을 관찰한 자료입니다. 요청 횟수가 늘었다고 업무 성과까지 좋아졌거나 더 나은 모델이 사용량 증가를 일으켰다고 결론 내릴 수는 없습니다.",
      "refs": [
        1
      ]
    }
  ],
  "references": [
    {
      "name": "OpenAI 경제연구팀 공식 원문",
      "url": "https://openai.com/index/the-demand-for-frontier-intelligence/"
    }
  ],
  "metrics": [
    {
      "label": "대형 추론 모델 요청",
      "value": "3.5배",
      "note": "활성 업무용 사용자당 주간 요청"
    },
    {
      "label": "전체 모델 요청",
      "value": "1.4배",
      "note": "같은 기간 같은 표본의 비교"
    }
  ]
},
  {
    "id": "news-8914fd3ef0b5b92c",
    "title": "제미나이 4 라이브, 첫 음성까지 0.39초",
    "summary": "구글은 음성 대화와 실시간 통역의 첫 대기 시간을 줄인 두 모델을 발표했습니다. 0.39초가 무엇을 뜻하는지, 실제로 어디서 써볼 수 있는지 정리했습니다.",
    "published": "2026.12.07",
    "announced": "2026.12.02",
    "source": "https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-live-gemini-4-live-translate/",
    "sourceName": "Google 공식 발표",
    "facts": [
      "구글 측 비교에서 제미나이 4 라이브는 첫 음성이 나오기까지 0.39초가 걸렸습니다.",
      "제미나이 4 라이브 번역은 70개 이상 언어를 지원하며, 구글 발표 기준 첫 번역 시작은 직전 모델의 3초 초과에서 2초 미만으로 줄었습니다.",
      "라이브 번역은 Android·iOS용 구글 번역 앱에 순차 적용됩니다. 구글 미트는 지원 대상 Google AI 또는 Workspace 고객이 이용할 수 있습니다."
    ],
    "practical": "외국어 회의라면 먼저 구글 미트에서 내 계정이 음성 번역을 지원하는지 확인하고, 짧은 테스트로 고유명사와 숫자가 정확히 전달되는지 확인해 보세요.",
    "caution": "0.39초와 2초 미만은 구글이 발표한 시작 지표입니다. 답변·번역 전체가 이 시간 안에 끝난다거나 모든 언어와 환경에서 동일하다는 뜻은 아닙니다.",
    "deepDive": [
      {
        "kind": "background",
        "heading": "01. 두 모델은 무엇이 다를까?",
        "body": "구글은 12월 2일 새 음성 모델 두 가지를 발표했습니다. 제미나이 4 라이브는 사람과 AI가 음성으로 대화하는 데, 제미나이 4 라이브 번역은 서로 다른 언어로 말하는 사람들의 대화를 통역하는 데 초점을 맞춥니다.",
        "refs": [
          1
        ]
      },
      {
        "kind": "concept",
        "heading": "02. 0.39초는 대답이 끝난 시간이 아니다",
        "body": "질문 뒤 첫 음성이 나오기까지의 시간입니다. 구글은 이전 제미나이 3.8 라이브의 1초 초과와 비교해 새 모델의 시작 시간을 0.39초로 발표했습니다. 답변 길이나 전체 수신 시간과는 다른 지표입니다.",
        "refs": [
          1
        ]
      },
      {
        "kind": "comparison",
        "heading": "03. 통역의 2초 미만은 다른 지표",
        "body": "통역 모델은 첫 번역 음성이 나오는 시간을 봅니다. 구글에 따르면 직전 제미나이 3.5 라이브 번역에서는 3초 넘게 걸리던 첫 대기 시간이 2초 미만으로 줄었습니다. 음성 대화의 0.39초와 통역의 2초 미만을 같은 조건의 성능 순위처럼 비교하면 안 됩니다.",
        "refs": [
          1
        ]
      },
      {
        "kind": "application",
        "heading": "04. 어디서 먼저 확인할까?",
        "body": "라이브 번역 개선은 Android와 iOS용 구글 번역 앱에 순차 적용됩니다. 구글 미트에서는 지원 대상 Google AI 또는 Workspace 고객이 쓸 수 있습니다. 회의에서 사용한다면 미리 계정의 기능 표시와 실제 사용 언어를 확인하는 편이 안전합니다.",
        "refs": [
          1
        ]
      },
      {
        "kind": "limitations",
        "heading": "05. 빠른 시작과 정확한 번역은 별개",
        "body": "구글의 세부 번역 비교 시험은 12개 언어 쌍에서 1,500개 음성 구간을 사용했습니다. 제품 지원 언어 수가 더 많다고 해서 같은 시험이 모든 언어에서 이뤄졌다는 뜻은 아닙니다. 가격, 이름, 일정처럼 중요한 내용은 원문과 다시 대조하세요.",
        "refs": [
          1
        ]
      }
    ],
    "references": [
      {
        "name": "Google, Gemini 4 Live와 Gemini 4 Live Translate 발표(2026.12.02)",
        "url": "https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-live-gemini-4-live-translate/"
      }
    ]
  },
  {
    "id": "news-7dd96501f27b5a89",
    "title": "캘리포니아 공공기관의 챗GPT 사용료는 왜 반값이 됐을까?",
    "summary": "작은 지방정부가 AI를 써보고 싶어도 직원마다 매달 비용을 내야 한다면 시작부터 부담이 될 수 있습니다. 오픈AI와 미국 캘리포니아주의 새로운 협약은 이 비용 구조를 바꾸는 사례입니다.",
    "published": "2026.12.06",
    "announced": "2026.12.04",
    "source": "https://openai.com/index/expanding-ai-access-california-government",
    "sourceName": "OpenAI 공식 발표",
    "facts": [
      "지원 대상 공공기관은 챗GPT 기업용 서비스의 사용자별 월 기본료를 면제받습니다.",
      "사용량 요금은 50% 할인되며, 최소 가입 인원이나 의무 지출액이 없습니다.",
      "비용 장벽이 낮아지는 이유와 실제 도입 효과를 어떻게 판단해야 하는지 살펴봅니다."
    ],
    "metrics": [
      {
        "label": "사용자별 월 기본료",
        "value": "$0",
        "note": "플랫폼 요금 면제"
      },
      {
        "label": "사용량 요금",
        "value": "50%↓",
        "note": "지원 대상 기관"
      },
      {
        "label": "최소 가입 조건",
        "value": "없음",
        "note": "인원·지출 약정"
      }
    ],
    "deepDive": [
      {
        "kind": "background",
        "heading": "01. 무엇이 달라졌을까?",
        "body": "오픈AI는 12월 4일 캘리포니아주와 협약을 발표했습니다. 주정부와 지방정부 직원들이 챗GPT 엔터프라이즈를 이용하도록 지원하는 내용입니다. 일반 챗GPT 이용자 전체를 대상으로 한 가격 인하는 아닙니다.",
        "refs": [
          1
        ]
      },
      {
        "kind": "concept",
        "heading": "02. 기본료가 무료라면 AI도 무료일까?",
        "body": "그렇지는 않습니다. 기본료는 이용 권한에 대해 정기적으로 내는 비용이고, 사용량 요금은 실제 서비스를 이용하면서 발생하는 비용입니다. 협약은 전자를 면제하고 후자를 할인하는 방식입니다.\n따라서 기관의 실제 비용은 사용량과 적용 조건에 따라 달라집니다. 무조건 모든 비용이 절반이 된다고 해석하면 안 됩니다.",
        "figure": {
          "type": "bars",
          "title": "사용량 요금이 절반이 되는 구조",
          "rows": [
            {
              "label": "할인 전",
              "value": 100
            },
            {
              "label": "할인 후",
              "value": 50
            }
          ],
          "caption": "개념도 · 할인 전 사용량 비용을 100으로 가정한 상대 비교입니다. 실제 청구 금액이나 기관별 실적이 아닙니다. 100 × (1−0.5) = 50."
        },
        "refs": [
          1
        ]
      },
      {
        "kind": "example",
        "heading": "03. 왜 작은 기관에도 의미가 있을까?",
        "body": "최소 인원이나 지출 조건이 없으면, 예산을 크게 배정하기 전에 일부 업무를 대상으로 도입 효과를 확인할 수 있습니다. 이는 이번 계약 조건을 바탕으로 한 해석입니다. 실제로 어떤 기관이 얼마나 도입했는지는 별도 확인이 필요합니다.",
        "figure": {
          "type": "flow",
          "title": "작게 시작하고 효과를 검증하는 방식",
          "steps": [
            {
              "label": "업무 선정",
              "detail": "공개 문서 검토"
            },
            {
              "label": "AI 활용",
              "detail": "보고 초안 작성"
            },
            {
              "label": "직원 검토",
              "detail": "원문·수치 대조"
            },
            {
              "label": "효과 측정",
              "detail": "시간·품질 비교"
            }
          ],
          "caption": "AI LAB 자체 개념도 · OpenAI Academy가 안내한 공개 보고서 활용 및 업무 품질 평가를 참고해 재구성했습니다."
        },
        "refs": [
          1,
          2
        ]
      },
      {
        "kind": "meaning",
        "heading": "04. 앞으로 확인해야 할 것은?",
        "body": "도입 비용 감소가 곧 행정 서비스 개선을 보장하지는 않습니다. 예를 들어 AI가 보고서 작성 시간을 줄였더라도 사람이 오류를 확인하는 시간이 늘었다면 전체 업무 효율은 다르게 평가될 수 있습니다. 기관별 정보보호 기준, 직원 교육, 검증 절차와 실제 사용 비용도 함께 살펴봐야 합니다.\n오픈AI 아카데미는 12월 10일(행사 안내 기준) 관련 안내 행사를 열고, 도입 절차와 시간 절감·업무 품질 측정 방법을 다룰 예정이라고 밝혔습니다.",
        "refs": [
          2
        ]
      }
    ],
    "practical": "이번 발표의 핵심은 단순 할인보다 도입 부담을 낮추고 작은 규모의 시험을 가능하게 하는 계약 구조입니다. 앞으로는 계약 발표보다 실제 도입 효과와 검증 비용을 함께 확인할 필요가 있습니다.",
    "caution": "지원 조건을 충족하는 캘리포니아 주정부·지방정부 기관에 한정된 혜택입니다. 비용 비교와 업무 흐름은 이해를 위한 개념도이며 실제 도입 성과가 아닙니다.",
    "references": [
      {
        "name": "OpenAI, Expanding AI access for California’s public servants (2026.12.04)",
        "url": "https://openai.com/index/expanding-ai-access-california-government/"
      },
      {
        "name": "OpenAI Academy, ChatGPT for California Government (2026.12.10 개최 예정)",
        "url": "https://academy.openai.com/public/clubs/government/events/chatgpt-for-california-government-g4rqs7i6ex"
      }
    ]
  },
  {
    "id": "news-4f74d0be62886077",
    "title": "OpenAI·Anthropic, 양자내성암호 전환 가속 촉구",
    "summary": "인터넷에서 결제하거나 회사 시스템에 로그인할 때 암호 기술은 정보와 신원을 보호합니다. 오픈AI와 앤트로픽은 일부 기존 암호의 취약점을 발견했다고 발표했습니다. 이번 소식이 왜 새로운 암호로의 전환을 재촉하는지 살펴봅니다.",
    "published": "2026.12.06",
    "announced": "2026.12.05",
    "source": "https://openai.com/index/joint-statement-recent-advances-cryptography/",
    "sourceName": "OpenAI·Anthropic 공동 성명",
    "facts": [
      "두 기업은 미공개 AI 모델 시험 중 기존 암호 일부의 수학적 취약점을 각각 발견했다고 밝혔습니다.",
      "미국 국립표준기술연구소(NIST)의 양자내성암호 표준은 이번 발견의 영향을 받지 않으며, 즉각적인 대중 위협도 아니라고 설명했습니다.",
      "두 기업은 자체 시스템 전환 목표를 2027년 상반기로 앞당기고 핵심 시스템은 더 일찍 전환할 계획입니다."
    ],
    "practical": "보안 담당자는 암호 사용 현황과 공급업체의 지원 계획부터 정리하고, 공식 표준을 기준으로 위험에 따른 전환 계획을 세울 수 있습니다.",
    "caution": "공동 성명에 따르면 이번 발견은 즉각적인 대중 위협이 아니며 NIST 양자내성 표준에 영향을 주지 않습니다. 공개되지 않은 취약점의 세부 내용이나 실제 공격 가능성은 확인할 수 없습니다.",
    "metrics": [
      {
        "label": "NIST 주요 표준",
        "value": "3종",
        "note": "2024년 8월 승인"
      },
      {
        "label": "두 기업 전환 목표",
        "value": "2027 상반기",
        "note": "자체 시스템 계획"
      },
      {
        "label": "이번 발견",
        "value": "PQC 영향 없음",
        "note": "공동 성명 설명"
      }
    ],
    "deepDive": [
      {
        "kind": "background",
        "heading": "01. 인터넷을 지키는 암호에 무슨 일이 생겼을까?",
        "body": "웹사이트와 통신할 때 암호 기술은 안전한 연결을 만드는 데 사용됩니다. 12월 5일 공동 성명에서 두 기업은 공개되지 않은 모델을 시험하는 과정에서 기존 암호의 일부 약점을 각각 찾아냈다고 밝혔습니다. 발견된 약점은 원래 존재하던 수학적 성질과 관련되어 있습니다. 두 기업은 미국 정부에 이를 보고했습니다.\n구체적인 취약점이나 영향을 받는 알고리즘의 전체 목록은 이 성명만으로 확인할 수 없습니다. 모든 암호가 깨졌다는 의미도 아닙니다.",
        "refs": [
          1,
          2
        ]
      },
      {
        "kind": "concept",
        "heading": "02. 양자내성암호(PQC)란 무엇일까?",
        "body": "양자내성암호는 미래의 양자컴퓨터 공격에도 견디도록 설계하는 암호 기술입니다. 기존 공개키 암호와 다른 수학적 문제를 이용합니다. 양자컴퓨터를 직접 사용해 암호화한다는 뜻은 아니며, 일반 컴퓨터와 네트워크에서도 구현할 수 있습니다.\nNIST는 2024년 8월 주요 표준 세 가지를 승인했습니다. ML-KEM은 통신에 사용할 비밀키를 안전하게 공유하는 데 쓰이고, ML-DSA와 SLH-DSA는 데이터가 변조되지 않았는지와 서명 주체를 검증하는 데 쓰입니다.",
        "figure": {
          "type": "flow",
          "title": "양자내성암호를 활용한 보안의 기본 구조",
          "steps": [
            {
              "label": "안전한 키 설정",
              "detail": "ML-KEM · FIPS 203"
            },
            {
              "label": "데이터 보호",
              "detail": "설정한 키로 암호화"
            },
            {
              "label": "서명 검증",
              "detail": "ML-DSA 또는 SLH-DSA"
            }
          ],
          "caption": "AI LAB 개념도 · 키 설정과 전자서명은 서로 다른 기능이며 실제 프로토콜의 고정된 실행 순서를 나타내는 것은 아닙니다."
        },
        "refs": [
          3,
          4
        ]
      },
      {
        "kind": "comparison",
        "heading": "03. 기존 암호와 무엇이 다를까?",
        "body": "RSA나 타원곡선 암호처럼 널리 쓰이는 공개키 방식은 특정 수학 문제의 계산 난도에 의존합니다. 양자내성 표준은 다른 수학적 구조를 기반으로 개발됐습니다. 이번 공동 성명은 새 표준에 발견된 약점이 적용되지 않는다고 설명합니다.\n다만 이것이 새 암호가 모든 종류의 공격에서 영원히 안전하다는 보장은 아닙니다. 구현 품질, 키 관리, 시스템 구성도 함께 중요합니다.",
        "refs": [
          1,
          3,
          4
        ]
      },
      {
        "kind": "example",
        "heading": "04. 기업은 무엇부터 준비하면 좋을까?",
        "body": "예를 들어 장기간 보관하는 연구자료를 보호하는 기업이라면 어떤 암호 라이브러리와 인증서를 쓰고 있는지 먼저 파악할 수 있습니다. 이후 중요도와 데이터 보존 기간을 기준으로 전환 우선순위를 정하고, 공급업체 지원 여부와 기존 시스템 호환성을 시험합니다. 다음 흐름은 실제 특정 기업의 전환 실적이 아니라 준비 절차의 예시입니다.",
        "figure": {
          "type": "flow",
          "title": "기업의 암호 전환 준비 예시",
          "steps": [
            {
              "label": "현황 조사",
              "detail": "암호·인증서 목록"
            },
            {
              "label": "위험 분류",
              "detail": "데이터 중요도"
            },
            {
              "label": "호환성 시험",
              "detail": "신규 표준·공급사"
            },
            {
              "label": "단계별 전환",
              "detail": "검증 후 확대"
            }
          ],
          "caption": "AI LAB 자체 개념도 · NIST 전환 지침을 참고한 일반적인 준비 예시."
        },
        "refs": [
          5
        ]
      },
      {
        "kind": "meaning",
        "heading": "05. AI 발전과 보안 산업의 관계",
        "body": "이번 사건은 AI가 새로운 보안 연구에 도움을 줄 수 있는 동시에 기존 보호 기술을 다시 점검해야 할 이유도 늘어날 수 있음을 보여줍니다. 두 기업의 전환 일정은 자체 계획이며 다른 기업에 그대로 적용되는 의무 기한이 아닙니다. 실제 전환 완료 여부도 아직 확인되지 않았습니다.",
        "refs": [
          1,
          5
        ]
      }
    ],
    "references": [
      {
        "name": "OpenAI, Joint statement on recent advances in cryptography (2026.12.05)",
        "url": "https://openai.com/index/joint-statement-recent-advances-cryptography/"
      },
      {
        "name": "Anthropic, 공동 성명 (2026.12.05)",
        "url": "https://www.anthropic.com/news/joint-statement-cryptography"
      },
      {
        "name": "NIST, 양자내성암호 주요 표준 승인 (2024.08)",
        "url": "https://csrc.nist.gov/news/2024/postquantum-cryptography-fips-approved"
      },
      {
        "name": "NIST NCCoE, 양자내성암호 FAQ",
        "url": "https://pages.nist.gov/nccoe-migration-post-quantum-cryptography/"
      },
      {
        "name": "NIST, 양자내성암호 전환 지침 (2026.10)",
        "url": "https://www.nist.gov/news-events/news/2026/10/nist-report-provides-guidelines-transition-post-quantum-cryptography"
      }
    ]
  },
  {
    "id": "dots-plus-20261202",
    "title": "ChatGPT Plus로 확대된 Dots, 먼저 움직이는 AI 비서",
    "summary": "일반 챗봇에게는 매번 할 일을 입력해야 합니다. 반면 Dots는 지속적인 업무를 맡아 진행하고 도움이 필요한 상황을 먼저 찾도록 설계된 개인 AI 비서입니다. 12월 2일 OpenAI가 Plus 이용 범위를 전 세계로 확대한다고 발표하면서 이 방식에 더 많은 사람이 접근할 수 있게 됐습니다.",
    "published": "2026.12.06",
    "announced": "2026.12.02",
    "source": "https://openai.com/index/bringing-dots-to-more-people-in-chatgpt/",
    "sourceName": "OpenAI 공식 발표",
    "facts": [
      "OpenAI는 12월 2일 ChatGPT Plus의 Dots 제공 범위를 전 세계로 확대한다고 발표했습니다.",
      "Dots는 사용자의 선호와 상황을 활용해 지속적인 업무를 맡는 개인 AI 비서입니다.",
      "공식 발표는 가격 인하 확인, 승인 후 환급 요청 준비, 조건에 맞는 주거 매물 탐색을 활용 예로 소개합니다."
    ],
    "practical": "AI LAB의 활용 제안: 공개 기술 뉴스 모니터링처럼 위험이 낮고 확인 기준이 명확한 일부터 맡겨보세요. 결과에는 원문 링크, 확인 날짜, 미확인 사항을 함께 기록하게 하면 검수하기 쉽습니다.",
    "caution": "외부 서비스의 접근·실행 능력은 연결 상태와 권한에 따라 달라집니다. 결제·환급·외부 변경이 자동으로 완료된다고 가정하지 말고 실제 승인과 실행 결과를 확인하세요. 제공 한도는 변경될 수 있습니다.",
    "metrics": [
      {
        "label": "Plus 제공 범위",
        "value": "전 세계",
        "note": "공식 발표 기준"
      },
      {
        "label": "업무 방식",
        "value": "지속 관리",
        "note": "일회성 답변과 차이"
      },
      {
        "label": "외부 작업",
        "value": "승인 확인",
        "note": "작업별 권한 필요"
      }
    ],
    "deepDive": [
      {
        "kind": "background",
        "heading": "01. AI에게 매번 지시하지 않아도 될까?",
        "body": "예를 들어 관심 있는 아파트 매물이 등록됐는지 확인하고 싶다고 해보겠습니다. 일반 채팅에서는 사용자가 필요할 때 질문합니다. 지속적인 일을 맡는 AI 비서라면 조건에 맞는 매물을 계속 살펴보도록 업무를 설정하는 방식이 가능합니다.\nOpenAI는 12월 2일 Dots를 Plus 전 세계에 확대하고 유럽경제지역, 영국, 스위스에서 여러 요금제의 이용 범위도 넓힌다고 발표했습니다.",
        "refs": [
          1
        ]
      },
      {
        "kind": "concept",
        "heading": "02. Dots와 일반 챗봇의 차이",
        "body": "Dots의 특징은 개인화된 지속 업무입니다. 공식 안내에 따르면 사용자의 선호를 파악하고 지속적인 업무를 맡으며 요청하기 전에도 도움을 줄 기회를 찾습니다. 일반 채팅에서도 자동화 도구를 이용할 수 있기 때문에 단순히 챗봇은 자동화가 불가능하다는 뜻은 아닙니다. 차이는 지속적인 업무 관리와 개인화에 초점을 둔 제품 설계입니다.",
        "figure": {
          "type": "flow",
          "title": "일반 질문과 지속 업무의 차이",
          "steps": [
            {
              "label": "일회성 채팅",
              "detail": "질문 → 답변"
            },
            {
              "label": "지속 업무 설정",
              "detail": "목표·조건 지정"
            },
            {
              "label": "상황 확인",
              "detail": "지원 가능한 정보 확인"
            },
            {
              "label": "결과 공유",
              "detail": "필요 시 승인 요청"
            }
          ],
          "caption": "AI LAB 개념도 · Dots의 비공개 내부 구현이나 항상 실행되는 절차를 나타내는 것은 아닙니다."
        },
        "refs": [
          1,
          2
        ]
      },
      {
        "kind": "example",
        "heading": "03. 실제로 어떤 일을 맡길 수 있을까?",
        "body": "OpenAI의 예시 중 하나는 이미 구매한 제품의 가격이 내려갔는지 확인하는 것입니다. 가격 인하가 발견되면 판매처 정책을 살펴보고, 사용자 승인을 거쳐 환급 요청을 시작할 수 있습니다. 다른 예시로는 예산과 선호에 맞는 주거 매물 탐색이 있습니다.\n업무에 적용한다면 관심 있는 기업의 공개 발표를 살펴보고 새 자료를 찾아 정리하는 일을 맡기는 것도 생각해 볼 수 있습니다. 이는 AI LAB의 활용 제안이며 실제 성공 사례나 성능 측정 결과는 아닙니다.",
        "refs": [
          1
        ]
      },
      {
        "kind": "meaning",
        "heading": "04. AI 비서 시대에 중요한 것은 무엇일까?",
        "body": "지속적인 업무를 맡기면 사용자가 직접 반복 검색하는 부담을 줄일 가능성이 있습니다. 하지만 어떤 자료를 확인했는지, 결과가 정확한지, 외부 서비스에서 어떤 권한을 사용하는지 점검해야 합니다. 반복 업무는 목표와 확인 기준이 분명할수록 결과를 검토하기 쉽습니다.\nOpenAI는 데스크톱 브라우저에서 Dots 페이지에 접근하거나 ChatGPT 앱에서 자신의 dot을 찾는 방법을 안내하고 있습니다. 실제 기능과 제공 한도는 계정에 표시되는 안내를 확인해야 합니다.",
        "refs": [
          1,
          2
        ]
      }
    ],
    "references": [
      {
        "name": "OpenAI, Bringing dots to more people in ChatGPT (2026.12.02)",
        "url": "https://openai.com/index/bringing-dots-to-more-people-in-chatgpt/"
      },
      {
        "name": "OpenAI Help Center, ChatGPT release notes (12월 2일 안내)",
        "url": "https://help.openai.com/en/articles/6825453-chatgpt-release-notes"
      }
    ]
  }
];
const newsHub=hubs.find(h=>h[0]==='news');
newsHub[4]='공식 발표를 바탕으로 핵심 사실, 등장 배경, 기술 원리, 활용 사례와 한계를 설명합니다.';
newsHub[5].unshift(...newsArticles.map(n=>['AI 뉴스 · '+n.announced,n.title,n.summary,'#news/'+n.id]));
