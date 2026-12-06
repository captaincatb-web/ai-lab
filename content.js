const guides=[{id:'free-llm-api',category:'무료 AI',title:'무료 LLM API로 첫 AI 자동화 시작하기',description:'Groq와 Gemini의 무료 제공 범위를 확인하고, 공개 정보로 첫 API 호출을 시험하는 방법.',date:'2026.12.06',minutes:5,tags:['API','Groq','Gemini','자동화','GPT-OSS','무료 모델']}];
guides.push(...[{"id": "static-dashboard", "category": "업무 자동화", "title": "로컬 HTML 대시보드, 작게 시작하기", "description": "공개 예시 데이터로 표와 KPI부터 만드는 최소 구현 순서.", "date": "2026.12.06", "minutes": 3, "tags": ["HTML", "Excel", "CSV", "대시보드", "업무 자동화"]}, {"id": "agent-workflow", "category": "업무 자동화", "title": "AI 에이전트 업무 인계 체크리스트", "description": "업무 ID와 완료 조건을 기준으로 AI 협업을 설계하는 방법.", "date": "2026.12.06", "minutes": 3, "tags": ["AI 사단", "Notion", "에이전트", "검수", "MCP"]}]);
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
details['agent-workflow']=`<h2>01. 업무마다 고유 ID</h2><p>목표, 담당자, 입력 자료, 완료 조건, 산출물 형식을 한 행에 기록합니다. 대기 → 진행 중 → 검수 대기 → 완료 상태를 구분합니다.</p><h2>02. 수신과 실행을 별도로 검증</h2><p>AI가 직접 작업을 찾았는지, 실제 실행했는지, 결과를 저장했는지 각각 확인합니다. 단순 알림 수신이나 AI 자체 보고만으로 자동 실행이 입증되지는 않습니다.</p><h2>03. 중복과 보안</h2><p>업무 ID와 실행 회차로 중복을 검사하고 실제 결과를 재조회합니다. 여러 작업자가 경쟁할 경우 상태 조회만으로 원자적 잠금을 보장하지 못하므로 별도 동시 실행 제어가 필요합니다. 외부 게시, 결제, 권한 변경은 승인 범위 내에서만 실행합니다.</p><div class="callout"><strong>실험 상태</strong><p>AI LAB의 협업 시스템은 시범 구축 중입니다. 이 글은 설계 원칙이며 모든 AI의 자동 실행이 검증되었다는 의미가 아닙니다.</p></div>`;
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
const hubs=[["news", "AI 뉴스", "NEWS", "최신 소식과 공식 발표", "정기 뉴스 수집은 아직 연결하지 않았습니다. 공식 발표를 확인할 수 있는 출처를 먼저 제공합니다.", [["공식 업데이트", "OpenAI 뉴스", "제품·연구 발표 원문", "https://openai.com/news/"], ["공식 업데이트", "Google AI Blog", "AI 연구 및 제품 소식", "https://blog.google/technology/ai/"], ["공식 업데이트", "Anthropic 뉴스", "제품과 연구 소식", "https://www.anthropic.com/news"]]], ["tools", "AI 도구", "TOOLS", "무료 API 및 유용한 도구", "무료 제공 여부와 계정별 한도는 각 공식 문서에서 확인하세요.", [["무료 API 가이드", "무료 LLM API로 첫 AI 자동화 시작하기", "Groq 및 Gemini 연결의 시작점", "#guide/free-llm-api"], ["공식 자료", "Groq API", "모델·요금·사용 한도", "https://console.groq.com/docs/rate-limits"], ["공식 자료", "Gemini API", "모델별 요금과 무료 등급", "https://ai.google.dev/gemini-api/docs/pricing"]]], ["automation", "업무 자동화", "AUTO", "대시보드·에이전트·MCP", "작은 업무부터 실험하고 실제 결과로 검증합니다.", [["실전 가이드", "로컬 HTML 대시보드, 작게 시작하기", "KPI와 필터부터 구현", "#guide/static-dashboard"], ["실전 가이드", "AI 에이전트 업무 인계 체크리스트", "업무 상태와 검수 기준", "#guide/agent-workflow"], ["외부 참고 프로젝트", "Excel Search MCP", "msaltnet의 로컬 Excel 검색 MCP 프로젝트", "https://github.com/msaltnet/excel-search-mcp"]]], ["projects", "프로젝트", "BUILD", "직접 만드는 서비스와 공개 프로젝트", "현재 운영 중인 사이트와 시범 개발 프로젝트를 구분합니다.", [["시범 개발", "AI LAB", "지금 보고 있는 기술 지식 플랫폼. 정적 HTML v0.5", "#home"], ["구축 중", "AI 사단 협업 시스템", "다중 AI 업무 배분과 검수 원칙", "#guide/agent-workflow"]]], ["devlog", "개발일지", "LOG", "개발 과정과 실제 구현 기록", "완료된 구현과 아직 검증하지 않은 기능을 구분합니다.", [["2026.12.06 · v0.5", "공개 콘텐츠 분리", "공개용 자료 중심으로 구성 및 업데이트 구조 개선", "#about"], ["2026.12.06 · v0.1", "첫 정적 웹사이트 구현", "검색·필터·상세 가이드 및 모바일 화면 구축", "#guides"]]], ["resources", "자료실", "LIBRARY", "코드·프롬프트·공식 문서", "직접 작성한 자료와 외부 참고 자료를 구분해 제공합니다.", [["자체 예제", "Python 무료 LLM API 코드", "가이드 본문에 복사 가능한 예제 수록", "#guide/free-llm-api"], ["외부 참고", "무료 LLM API 목록", "커뮤니티 관리 무료 모델 목록", "https://github.com/mnfst/awesome-free-llm-apis"]]]];

const newsArticles=[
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
    "summary": "두 기업은 일부 인터넷 암호의 수학적 취약점을 발견했다고 밝혔다. NIST 양자내성암호 표준은 이번 발견의 영향을 받지 않으며, 일반 대중에 대한 즉각적인 위협은 아니라고 설명했다.",
    "published": "2026.12.06",
    "announced": "2026.12.05",
    "source": "https://openai.com/index/joint-statement-recent-advances-cryptography/",
    "sourceName": "OpenAI·Anthropic 공동 성명",
    "facts": [
      "미공개 AI 모델 시험 과정에서 두 연구진은 각각 일부 기존 암호 기술의 취약점을 발견했다고 밝혔다. 구체적인 발견 방법은 공개하지 않았다.",
      "이번 발견은 NIST의 양자내성암호(PQC) 표준에 영향을 미치지 않으며, 대중에 대한 즉각적인 위협도 아니라고 설명했다.",
      "두 기업은 자체 시스템의 양자내성암호 전환 목표를 2027년 상반기로 앞당기고, 핵심 시스템은 더 일찍 전환할 계획이라고 밝혔다."
    ],
    "practical": "AI LAB의 활용 제안: 기업은 사용하는 암호 기술과 공급업체의 전환 계획을 파악하고, 공식 표준과 보안 지침을 바탕으로 단계적인 전환을 검토할 수 있다.",
    "caution": "이번 성명은 모든 기존 암호가 깨졌거나 모든 양자내성암호가 절대 안전하다는 의미가 아니다. 구체적 취약점과 발견 방법은 비공개이며, 실제 시스템의 전환 여부와 일정은 별도 검증이 필요하다."
  },
  {
    "id": "dots-plus-20261202",
    "title": "ChatGPT Plus로 확대된 Dots, 먼저 움직이는 AI 비서",
    "summary": "OpenAI가 12월 2일 Dots 제공 범위를 확대했다. 사용자의 선호와 상황에 맞춰 지속적인 일을 맡는 AI 비서가 더 많은 Plus 이용자에게 제공된다.",
    "published": "2026.12.06",
    "announced": "2026.12.02",
    "source": "https://openai.com/index/bringing-dots-to-more-people-in-chatgpt/",
    "sourceName": "OpenAI 공식 발표",
    "facts": [
      "OpenAI는 ChatGPT Plus 이용자를 대상으로 Dots 제공 지역과 범위를 확대한다고 발표했다.",
      "Dots는 지속적인 업무를 맡고 사용자의 선호를 파악해 먼저 도움을 줄 기회를 찾는 개인 AI 비서다.",
      "공식 활용 예시는 구매 가격 인하 확인과 승인 후 환급 요청 준비, 일정 충돌 확인, 조건에 맞는 주거 매물 탐색 등이다."
    ],
    "practical": "AI LAB의 활용 제안: 반복 업무 하나부터 맡겨 보자. 예를 들어 관심 있는 기술의 신규 발표를 찾아 정리해 달라고 요청하고, 결과의 출처와 정확성을 확인한 뒤 업무 범위를 넓히는 방식이다.",
    "caution": "이용 가능 여부는 계정·지역별로 다를 수 있다. 일부 외부 작업은 사용자 승인이 필요하며, 모든 작업이 자동 실행되는 것은 아니다. 민감한 자료의 제공과 외부 작업 승인에 주의하자."
  }
];
const newsHub=hubs.find(h=>h[0]==='news');
newsHub[4]='공식 발표를 바탕으로 핵심 사실, 등장 배경, 기술 원리, 활용 사례와 한계를 설명합니다.';
newsHub[5].unshift(...newsArticles.map(n=>['AI 뉴스 · '+n.announced,n.title,n.summary,'#news/'+n.id]));
