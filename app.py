from __future__ import annotations

import csv
import io
import json
import random
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="스피드 토익 / 토스·회화 플래시카드 v2.3", layout="wide")

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
VOCAB_PATH = DATA_DIR / "vocab.json"
PROGRESS_PATH = DATA_DIR / "progress.json"

BATCH_SIZE = 30
CATEGORIES = ("known", "vague", "unknown")

DEFAULT_VOCAB: dict[str, list[dict[str, str]]] = {
    "toeic_words": [
        {
            "word": "accommodate",
            "pos": "토익·동사",
            "definition": "수용하다, 편의를 제공하다",
            "example": "The conference room can accommodate up to 120 attendees.",
            "example_ko": "그 회의실은 최대 120명의 참석자를 수용할 수 있습니다.",
            "example2": "We will accommodate your dietary needs at the banquet.",
            "example2_ko": "연회에서 귀하의 식단 요구 사항을 맞춰 드리겠습니다.",
        },
        {
            "word": "acknowledge",
            "pos": "토익·동사",
            "definition": "인정하다, (수령 등을) 알리다",
            "example": "Please acknowledge receipt of this invoice by Friday.",
            "example_ko": "금요일까지 이 송장을 수령했음을 알려 주세요.",
            "example2": "The company acknowledged the delay in a public notice.",
            "example2_ko": "회사는 공지를 통해 지연을 인정했습니다.",
        },
        {
            "word": "acquire",
            "pos": "토익·동사",
            "definition": "인수하다, 습득하다",
            "example": "Our firm plans to acquire a smaller logistics company.",
            "example_ko": "우리 회사는 소규모 물류 업체를 인수할 계획입니다.",
            "example2": "Employees acquire practical skills through on-the-job training.",
            "example2_ko": "직원들은 현장 교육을 통해 실무 기술을 습득합니다.",
        },
        {
            "word": "allocate",
            "pos": "토익·동사",
            "definition": "할당하다, 배분하다",
            "example": "We need to allocate more budget to digital marketing.",
            "example_ko": "디지털 마케팅에 예산을 더 할당해야 합니다.",
            "example2": "Each department was allocated two parking passes.",
            "example2_ko": "각 부서에 주차권 2장씩 배분되었습니다.",
        },
        {
            "word": "ambiguous",
            "pos": "토익·형용사",
            "definition": "모호한, 애매한",
            "example": "The contract clause was too ambiguous to sign.",
            "example_ko": "그 계약 조항은 서명하기에 너무 모호했습니다.",
            "example2": "Avoid ambiguous wording in customer emails.",
            "example2_ko": "고객 이메일에서는 애매한 표현을 피하세요.",
        },
        {
            "word": "amend",
            "pos": "토익·동사",
            "definition": "수정하다, 개정하다",
            "example": "The board voted to amend the travel policy.",
            "example_ko": "이사회는 출장 규정을 개정하기로 투표했습니다.",
            "example2": "You can amend your shipping address before dispatch.",
            "example2_ko": "발송 전까지는 배송지를 수정할 수 있습니다.",
        },
        {
            "word": "anticipate",
            "pos": "토익·동사",
            "definition": "예상하다, 기대하다",
            "example": "We anticipate a 15% increase in Q4 sales.",
            "example_ko": "4분기 매출이 15% 증가할 것으로 예상합니다.",
            "example2": "No major disruptions are anticipated during maintenance.",
            "example2_ko": "점검 기간 중 큰 차질은 예상되지 않습니다.",
        },
        {
            "word": "appendix",
            "pos": "토익·명사",
            "definition": "부록, 별첨",
            "example": "Detailed pricing tables are included in the appendix.",
            "example_ko": "상세 가격표는 부록에 포함되어 있습니다.",
            "example2": "Refer to Appendix B for safety checklists.",
            "example2_ko": "안전 체크리스트는 부록 B를 참고하세요.",
        },
        {
            "word": "applicable",
            "pos": "토익·형용사",
            "definition": "해당하는, 적용할 수 있는",
            "example": "Please attach all applicable tax documents.",
            "example_ko": "해당하는 세무 서류를 모두 첨부해 주세요.",
            "example2": "Check whether this discount is applicable to bulk orders.",
            "example2_ko": "이 할인이 대량 주문에도 적용되는지 확인하세요.",
        },
        {
            "word": "approve",
            "pos": "토익·동사",
            "definition": "승인하다",
            "example": "The manager approved my overtime request.",
            "example_ko": "관리자가 내 초과 근무 신청을 승인했습니다.",
            "example2": "Funding has not been approved for next year.",
            "example2_ko": "내년도 예산은 아직 승인되지 않았습니다.",
        },
        {
            "word": "assess",
            "pos": "토익·동사",
            "definition": "평가하다, 사정하다",
            "example": "Consultants were hired to assess the supply chain risk.",
            "example_ko": "공급망 리스크를 평가하기 위해 컨설턴트를 고용했습니다.",
            "example2": "We assess candidate performance every six months.",
            "example2_ko": "우리는 6개월마다 지원자/직원 성과를 평가합니다.",
        },
        {
            "word": "authorize",
            "pos": "토익·동사",
            "definition": "인가하다, 권한을 부여하다",
            "example": "Only the CFO can authorize wire transfers.",
            "example_ko": "CFO만 전신 송금을 승인할 수 있습니다.",
            "example2": "Authorized personnel may enter the server room.",
            "example2_ko": "인가된 인원만 서버실에 출입할 수 있습니다.",
        },
        {
            "word": "bottleneck",
            "pos": "토익·명사",
            "definition": "병목 현상, 지연 요인",
            "example": "Customs clearance became a major bottleneck.",
            "example_ko": "통관 절차가 주요 병목 현상이 되었습니다.",
            "example2": "Automated testing removed a bottleneck in QA.",
            "example2_ko": "자동화 테스트가 품질관리의 병목을 해소했습니다.",
        },
        {
            "word": "compensate",
            "pos": "토익·동사",
            "definition": "보상하다, 배상하다",
            "example": "The vendor agreed to compensate us for the delay.",
            "example_ko": "공급업체는 지연에 대해 우리에게 보상하기로 합의했습니다.",
            "example2": "The firm compensates interns with a monthly stipend.",
            "example2_ko": "그 회사는 인턴에게 월 수당을 지급해 보상합니다.",
        },
        {
            "word": "comply",
            "pos": "토익·동사",
            "definition": "준수하다, 따르다",
            "example": "All suppliers must comply with safety regulations.",
            "example_ko": "모든 공급업체는 안전 규정을 준수해야 합니다.",
            "example2": "The facility complies with international standards.",
            "example2_ko": "해당 시설은 국제 기준을 충족합니다.",
        },
        {
            "word": "comprehensive",
            "pos": "토익·형용사",
            "definition": "종합적인, 포괄적인",
            "example": "We offer a comprehensive health insurance plan.",
            "example_ko": "우리는 종합 건강 보험 플랜을 제공합니다.",
            "example2": "She wrote a comprehensive report on market trends.",
            "example2_ko": "그녀는 시장 동향에 대한 포괄적 보고서를 작성했습니다.",
        },
        {
            "word": "confidential",
            "pos": "토익·형용사",
            "definition": "기밀의, 대외비인",
            "example": "Keep this merger memo strictly confidential.",
            "example_ko": "이 합병 메모는 엄격히 기밀로 유지하세요.",
            "example2": "Salary records remain confidential.",
            "example2_ko": "급여 기록은 대외비로 유지됩니다.",
        },
        {
            "word": "consolidate",
            "pos": "토익·동사",
            "definition": "통합하다, 합병하다",
            "example": "We plan to consolidate two regional offices.",
            "example_ko": "두 개의 지역 사무소를 통합할 계획입니다.",
            "example2": "Consolidating shipments lowered our freight cost.",
            "example2_ko": "화물을 통합하면서 운송비가 줄었습니다.",
        },
        {
            "word": "contingent",
            "pos": "토익·형용사",
            "definition": "~에 달려 있는, 조건부의",
            "example": "The offer is contingent on background checks.",
            "example_ko": "그 제안은 신원 조회 결과에 달려 있습니다.",
            "example2": "Bonus payouts are contingent on quarterly targets.",
            "example2_ko": "보너스 지급은 분기 목표 달성 여부에 달려 있습니다.",
        },
        {
            "word": "discrepancy",
            "pos": "토익·명사",
            "definition": "불일치, 차이",
            "example": "Auditors flagged a discrepancy in petty cash.",
            "example_ko": "감사관들이 소액 현금의 불일치를 지적했습니다.",
            "example2": "Please report any discrepancy on your bill immediately.",
            "example2_ko": "청구서의 불일치 사항은 즉시 신고해 주세요.",
        },
        {
            "word": "eligible",
            "pos": "토익·형용사",
            "definition": "자격이 있는",
            "example": "Full-time staff are eligible for tuition reimbursement.",
            "example_ko": "정규직 직원은 학비 지원 대상입니다.",
            "example2": "New hires become eligible for benefits after 90 days.",
            "example2_ko": "신규 입사자는 90일 후 복리후생 대상이 됩니다.",
        },
        {
            "word": "enforce",
            "pos": "토익·동사",
            "definition": "집행하다, 시행하다",
            "example": "Security enforces badge access after 7 p.m.",
            "example_ko": "보안팀은 오후 7시 이후 출입증 확인을 시행합니다.",
            "example2": "The city strictly enforces parking limits downtown.",
            "example2_ko": "시는 도심 주차 제한을 엄격히 단속합니다.",
        },
        {
            "word": "escalate",
            "pos": "토익·동사",
            "definition": "확대되다, 상부에 보고하다",
            "example": "Escalate unresolved tickets to Tier 2 support.",
            "example_ko": "해결되지 않은 문의는 2차 지원팀으로 넘기세요.",
            "example2": "Minor disputes can escalate if left unanswered.",
            "example2_ko": "답변 없이 방치하면 작은 분쟁도 커질 수 있습니다.",
        },
        {
            "word": "expedite",
            "pos": "토익·동사",
            "definition": "신속히 처리하다, 촉진하다",
            "example": "We paid extra to expedite customs processing.",
            "example_ko": "통관 처리를 앞당기기 위해 추가 비용을 냈습니다.",
            "example2": "Online forms expedite passport renewals.",
            "example2_ko": "온라인 양식은 여권 갱신을 빠르게 처리해 줍니다.",
        },
        {
            "word": "facilitate",
            "pos": "토익·동사",
            "definition": "용이하게 하다, 촉진하다",
            "example": "Shared dashboards facilitate cross-team handoffs.",
            "example_ko": "공유 대시보드는 팀 간 인수인계를 원활하게 합니다.",
            "example2": "A moderator will facilitate the Q&A session.",
            "example2_ko": "진행자가 질의응답 세션을 이끌 것입니다.",
        },
        {
            "word": "feasible",
            "pos": "토익·형용사",
            "definition": "실행 가능한",
            "example": "Launching next month is not financially feasible.",
            "example_ko": "다음 달 출시는 재정적으로 실현 가능하지 않습니다.",
            "example2": "Is it feasible to finish the draft by Thursday?",
            "example2_ko": "목요일까지 초안을 끝내는 것이 가능할까요?",
        },
        {
            "word": "fluctuate",
            "pos": "토익·동사",
            "definition": "변동하다, 오르내리다",
            "example": "Freight rates fluctuate throughout the year.",
            "example_ko": "운임은 연중 내내 변동합니다.",
            "example2": "Attendance fluctuates during holiday weeks.",
            "example2_ko": "연휴 주간에는 참석자 수가 오르내립니다.",
        },
        {
            "word": "incur",
            "pos": "토익·동사",
            "definition": "(비용·손실을) 초래하다, 입다",
            "example": "Late cancellations may incur a restocking fee.",
            "example_ko": "늦은 취소 시 재입고 수수료가 발생할 수 있습니다.",
            "example2": "The project incurred unexpected legal costs.",
            "example2_ko": "그 프로젝트는 예상치 못한 법률 비용을 초래했습니다.",
        },
        {
            "word": "indispensable",
            "pos": "토익·형용사",
            "definition": "필수적인, 없어서는 안 될",
            "example": "Accurate CRM data is indispensable for sales.",
            "example_ko": "정확한 CRM 데이터는 영업에 필수적입니다.",
            "example2": "Backup drives are indispensable for field teams.",
            "example2_ko": "백업 드라이브는 현장 팀에 없어서는 안 될 존재입니다.",
        },
        {
            "word": "interim",
            "pos": "토익·형용사/명사",
            "definition": "임시의, 중간 기간",
            "example": "She was named interim department head.",
            "example_ko": "그녀는 임시 부서장으로 임명되었습니다.",
            "example2": "Use this interim link until the portal is restored.",
            "example2_ko": "포털이 복구될 때까지 이 임시 링크를 사용하세요.",
        },
    ],
    "speaking_phrases": [
        {
            "word": "keep someone posted",
            "pos": "비즈니스 회화",
            "definition": "진행 상황을 계속 알려주다",
            "example": "Keep me posted once the shipment clears customs.",
            "example_ko": "화물이 통관되면 계속 진행 상황을 알려줘.",
            "example2": "Please keep the client posted on delivery times.",
            "example2_ko": "배송 시간에 대해 고객에게 계속 알려 주세요.",
        },
        {
            "word": "touch base",
            "pos": "비즈니스 회화",
            "definition": "연락하다, 짧게 안부/상황을 나누다",
            "example": "Let's touch base tomorrow morning about the deck.",
            "example_ko": "발표 자료 건으로 내일 아침에 짧게 연락하자.",
            "example2": "I'll touch base with HR next week.",
            "example2_ko": "다음 주에 인사팀과 상황을 확인해 볼게.",
        },
        {
            "word": "in charge of",
            "pos": "비즈니스 회화",
            "definition": "~을 담당하는",
            "example": "Who is in charge of vendor onboarding?",
            "example_ko": "협력업체 온보딩은 누가 담당하나요?",
            "example2": "She is in charge of regional marketing.",
            "example2_ko": "그녀는 지역 마케팅을 담당하고 있습니다.",
        },
        {
            "word": "account for",
            "pos": "비즈니스 회화",
            "definition": "차지하다, 설명하다",
            "example": "Exports account for 60% of total revenue.",
            "example_ko": "수출이 전체 매출의 60%를 차지합니다.",
            "example2": "How do you account for the sudden drop?",
            "example2_ko": "갑작스러운 하락을 어떻게 설명하시겠습니까?",
        },
        {
            "word": "abide by",
            "pos": "비즈니스 회화",
            "definition": "(규정·약속을) 준수하다",
            "example": "All contractors must abide by the NDA.",
            "example_ko": "모든 계약업체는 비밀유지계약을 준수해야 합니다.",
            "example2": "Members agree to abide by the code of conduct.",
            "example2_ko": "회원들은 행동 강령을 따르기로 동의합니다.",
        },
        {
            "word": "ahead of schedule",
            "pos": "비즈니스 회화",
            "definition": "예정보다 앞서, 조기에",
            "example": "The pilot finished two weeks ahead of schedule.",
            "example_ko": "시범 운영이 예정보다 2주 앞서 끝났습니다.",
            "example2": "We are ahead of schedule on the prototype.",
            "example2_ko": "시제품 작업이 일정보다 앞서 진행 중입니다.",
        },
        {
            "word": "on behalf of",
            "pos": "비즈니스 회화",
            "definition": "~을 대신하여, 대표하여",
            "example": "I'm writing on behalf of the procurement team.",
            "example_ko": "구매팀을 대신하여 연락드립니다.",
            "example2": "Thank you for joining on behalf of our studio.",
            "example2_ko": "우리 스튜디오를 대표해 참여해 주셔서 감사합니다.",
        },
        {
            "word": "prior to",
            "pos": "비즈니스 회화",
            "definition": "~하기 전에",
            "example": "Submit expense receipts prior to the audit.",
            "example_ko": "감사 전에 경비 영수증을 제출하세요.",
            "example2": "Register prior to the opening remarks.",
            "example2_ko": "개회사 전에 등록해 주세요.",
        },
        {
            "word": "subject to",
            "pos": "비즈니스 회화",
            "definition": "~을 조건으로 하는, 영향을 받는",
            "example": "Prices are subject to change without notice.",
            "example_ko": "가격은 사전 예고 없이 변경될 수 있습니다.",
            "example2": "The schedule is subject to weather conditions.",
            "example2_ko": "일정은 기상 상황에 따라 달라질 수 있습니다.",
        },
        {
            "word": "phase out",
            "pos": "비즈니스 회화",
            "definition": "단계적으로 폐지하다",
            "example": "The legacy system will be phased out this year.",
            "example_ko": "구형 시스템은 올해 단계적으로 폐지됩니다.",
            "example2": "Paper forms are being phased out gradually.",
            "example2_ko": "종이 양식은 점차 폐지되고 있습니다.",
        },
        {
            "word": "roll out",
            "pos": "비즈니스 회화",
            "definition": "(제품·서비스를) 출시하다, 전개하다",
            "example": "We will roll out the new portal in Q3.",
            "example_ko": "3분기에 새 포털을 출시할 예정입니다.",
            "example2": "The feature rolls out to all users tomorrow.",
            "example2_ko": "그 기능이 내일 전체 사용자에게 배포됩니다.",
        },
        {
            "word": "follow up on",
            "pos": "비즈니스 회화",
            "definition": "~에 대해 후속 조치를 취하다",
            "example": "Please follow up on the unpaid invoice.",
            "example_ko": "미지급 송장에 대해 후속 조치를 해 주세요.",
            "example2": "I'll follow up on your ticket by email.",
            "example2_ko": "문의 건은 이메일로 후속 안내드릴게요.",
        },
        {
            "word": "rule out",
            "pos": "비즈니스 회화",
            "definition": "배제하다, 불가능하다고 보다",
            "example": "Engineers have not ruled out a hardware fault.",
            "example_ko": "엔지니어들은 하드웨어 결함 가능성을 배제하지 않았습니다.",
            "example2": "We can't rule out a second round of interviews.",
            "example2_ko": "2차 면접 가능성을 배제할 수 없습니다.",
        },
        {
            "word": "In the foreground",
            "pos": "토스·사진묘사",
            "definition": "앞쪽(전경)에는",
            "example": "In the foreground, a woman is typing on her laptop.",
            "example_ko": "앞쪽에는 한 여성이 노트북으로 타이핑하고 있습니다.",
            "example2": "In the foreground, several brochures sit on a desk.",
            "example2_ko": "전경에는 책상 위에 브로슈어 여러 장이 놓여 있습니다.",
        },
        {
            "word": "In the background",
            "pos": "토스·사진묘사",
            "definition": "뒤쪽(배경)에는",
            "example": "In the background, there are tall office buildings.",
            "example_ko": "뒤쪽에는 높은 오피스 빌딩들이 보입니다.",
            "example2": "In the background, commuters are walking to the station.",
            "example2_ko": "배경에는 통근자들이 역 쪽으로 걸어가고 있습니다.",
        },
        {
            "word": "be facing each other",
            "pos": "토스·사진묘사",
            "definition": "서로 마주 보고 있다",
            "example": "Two colleagues are sitting and facing each other.",
            "example_ko": "두 동료가 앉아서 서로 마주 보고 있습니다.",
            "example2": "They are facing each other across the conference table.",
            "example2_ko": "그들은 회의 테이블을 사이에 두고 마주 보고 있습니다.",
        },
        {
            "word": "be leaning over",
            "pos": "토스·사진묘사",
            "definition": "~위로 몸을 숙이고 있다",
            "example": "He is leaning over the table to look at a chart.",
            "example_ko": "그는 도표를 보기 위해 테이블 위로 몸을 숙이고 있습니다.",
            "example2": "A manager is leaning over to check the screen.",
            "example2_ko": "관리자가 화면을 확인하려고 몸을 기울이고 있습니다.",
        },
        {
            "word": "be supposed to",
            "pos": "토스·일정/안내",
            "definition": "~하기로 되어 있다",
            "example": "The keynote speech is supposed to start at 10 a.m.",
            "example_ko": "기조연설은 오전 10시에 시작하기로 되어 있습니다.",
            "example2": "The shuttle is supposed to arrive in five minutes.",
            "example2_ko": "셔틀버스는 5분 안에 도착하기로 되어 있습니다.",
        },
        {
            "word": "feel free to",
            "pos": "토스·일정/안내",
            "definition": "부담 없이 ~하세요",
            "example": "Please feel free to reach out if you have questions.",
            "example_ko": "궁금한 점이 있으면 부담 없이 연락 주세요.",
            "example2": "Feel free to take a seat anywhere.",
            "example2_ko": "어디든 편한 자리에 앉으세요.",
        },
        {
            "word": "From my perspective",
            "pos": "토스·의견말하기",
            "definition": "제 관점에서는",
            "example": "From my perspective, remote work boosts productivity.",
            "example_ko": "제 관점에서는 재택근무가 생산성을 높입니다.",
            "example2": "From my perspective, training pays off quickly.",
            "example2_ko": "제 관점에서는 교육 투자가 빠르게 결실을 맺습니다.",
        },
        {
            "word": "First and foremost",
            "pos": "토스·의견말하기",
            "definition": "무엇보다도 먼저",
            "example": "First and foremost, it saves both time and money.",
            "example_ko": "무엇보다도 먼저 시간과 비용을 모두 아껴 줍니다.",
            "example2": "First and foremost, safety must come first.",
            "example2_ko": "무엇보다도 안전이 최우선이어야 합니다.",
        },
        {
            "word": "broaden my perspective",
            "pos": "토스·의견말하기",
            "definition": "시야를 넓히다",
            "example": "Working with global teams broadens my perspective.",
            "example_ko": "글로벌 팀과 일하면 시야가 넓어집니다.",
            "example2": "Traveling abroad helped broaden my perspective.",
            "example2_ko": "해외 여행은 제 시야를 넓히는 데 도움이 되었습니다.",
        },
        {
            "word": "stay up to date",
            "pos": "토스·의견말하기",
            "definition": "최신 정보를 계속 알다",
            "example": "Reading industry news helps me stay up to date.",
            "example_ko": "업계 뉴스를 읽으면 최신 정보를 유지하는 데 도움이 됩니다.",
            "example2": "We hold weekly briefings to stay up to date.",
            "example2_ko": "최신 상황을 놓치지 않으려고 주간 브리핑을 합니다.",
        },
        {
            "word": "in a timely manner",
            "pos": "토스·비즈니스",
            "definition": "적시에, 제때에",
            "example": "We respond to customer inquiries in a timely manner.",
            "example_ko": "우리는 고객 문의에 제때 응답합니다.",
            "example2": "Please submit revisions in a timely manner.",
            "example2_ko": "수정본을 적시에 제출해 주세요.",
        },
        {
            "word": "hands-on experience",
            "pos": "토스·경험/역량",
            "definition": "실무 경험",
            "example": "Internships provide valuable hands-on experience.",
            "example_ko": "인턴십은 귀중한 실무 경험을 제공합니다.",
            "example2": "The workshop focuses on hands-on experience.",
            "example2_ko": "그 워크숍은 실습 위주의 경험에 초점을 맞춥니다.",
        },
        {
            "word": "in the long run",
            "pos": "토스·의견말하기",
            "definition": "장기적으로 보면",
            "example": "In the long run, investing in training pays off.",
            "example_ko": "장기적으로 보면 교육 투자가 남는 장사입니다.",
            "example2": "Automation saves money in the long run.",
            "example2_ko": "자동화는 장기적으로 비용을 절감합니다.",
        },
        {
            "word": "Not only that",
            "pos": "토스·연결어",
            "definition": "그뿐만 아니라",
            "example": "Not only that, the fee includes free parking.",
            "example_ko": "그뿐만 아니라 요금에 무료 주차가 포함됩니다.",
            "example2": "Not only that, the venue is near the station.",
            "example2_ko": "게다가 행사장이 역 근처에 있습니다.",
        },
        {
            "word": "To be specific",
            "pos": "토스·연결어",
            "definition": "구체적으로 말하자면",
            "example": "To be specific, the event runs from 2 to 5 p.m.",
            "example_ko": "구체적으로 말하자면 행사는 오후 2시부터 5시까지입니다.",
            "example2": "To be specific, we need three more engineers.",
            "example2_ko": "구체적으로 말하면 엔지니어 세 명이 더 필요합니다.",
        },
    ],
}

DEFAULT_BY_WORD: dict[str, dict[str, str]] = {
    row["word"]: row
    for rows in DEFAULT_VOCAB.values()
    for row in rows
}


@dataclass(frozen=True)
class DeckSpec:
    key: str
    title: str
    vocab_key: str


DECK_SPECS = (
    DeckSpec(key="toeic", title="토익 (단어)", vocab_key="toeic_words"),
    DeckSpec(key="speak", title="토스·비즈니스 회화", vocab_key="speaking_phrases"),
)


def empty_batch_history() -> dict[str, list[dict[str, str]]]:
    return {"known": [], "vague": [], "unknown": []}


def normalize_items(rows: list[dict[str, Any]], default_pos: str) -> list[dict[str, str]]:
    cleaned: list[dict[str, str]] = []
    for row in rows:
        word = str(row.get("word", "")).strip()
        definition = str(row.get("definition", "")).strip()
        if not word or not definition:
            continue

        ref = DEFAULT_BY_WORD.get(word, {})
        example = str(row.get("example", "")).strip()
        if not example or example == "No example available.":
            example = ref.get("example") or "No example available."

        example_ko = str(row.get("example_ko", "")).strip()
        if not example_ko or example_ko == "예문 뜻 미등록":
            example_ko = ref.get("example_ko") or "예문 뜻 미등록"

        example2 = str(row.get("example2", "")).strip()
        if not example2 or example2 == "Additional example unavailable.":
            example2 = ref.get("example2") or f"Let's review {word} in context."

        example2_ko = str(row.get("example2_ko", "")).strip()
        if not example2_ko or example2_ko == "추가 예문 뜻 미등록":
            example2_ko = ref.get("example2_ko") or "추가 예문 뜻 미등록"

        cleaned.append({
            "word": word,
            "pos": str(row.get("pos", default_pos)).strip() or default_pos,
            "definition": definition,
            "example": example,
            "example_ko": example_ko,
            "example2": example2,
            "example2_ko": example2_ko,
        })
    return cleaned


def ensure_vocab_file() -> dict[str, list[dict[str, str]]]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not VOCAB_PATH.exists():
        VOCAB_PATH.write_text(json.dumps(DEFAULT_VOCAB, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        raw = json.loads(VOCAB_PATH.read_text(encoding="utf-8"))
        toeic = normalize_items(raw.get("toeic_words", []), "토익")
        speak = normalize_items(raw.get("speaking_phrases", []), "토스·회화")
        if toeic and speak:
            normalized = {"toeic_words": toeic, "speaking_phrases": speak}
            VOCAB_PATH.write_text(json.dumps(normalized, ensure_ascii=False, indent=2), encoding="utf-8")
            return normalized
    except Exception:
        pass
    VOCAB_PATH.write_text(json.dumps(DEFAULT_VOCAB, ensure_ascii=False, indent=2), encoding="utf-8")
    return DEFAULT_VOCAB


def parse_uploaded_vocab(uploaded_file: Any) -> dict[str, list[dict[str, str]]] | None:
    name = uploaded_file.name.lower()
    content = uploaded_file.getvalue().decode("utf-8-sig")

    if name.endswith(".json"):
        raw = json.loads(content)
        toeic = normalize_items(raw.get("toeic_words", []), "토익")
        speak = normalize_items(raw.get("speaking_phrases", []), "토스·회화")
        if toeic or speak:
            return {
                "toeic_words": toeic or DEFAULT_VOCAB["toeic_words"],
                "speaking_phrases": speak or DEFAULT_VOCAB["speaking_phrases"],
            }
        return None

    if name.endswith(".csv"):
        reader = csv.DictReader(io.StringIO(content))
        toeic, speak = [], []
        for row in reader:
            bucket = str(row.get("bucket", "toeic")).strip().lower()
            item = {
                "word": str(row.get("word", "")).strip(),
                "pos": str(row.get("pos", "토익" if bucket != "speak" else "토스·회화")).strip(),
                "definition": str(row.get("definition", "")).strip(),
                "example": str(row.get("example", "")).strip(),
                "example_ko": str(row.get("example_ko", "")).strip(),
                "example2": str(row.get("example2", "")).strip(),
                "example2_ko": str(row.get("example2_ko", "")).strip(),
            }
            if not item["word"] or not item["definition"]:
                continue
            if bucket in ("speak", "toss", "phrase", "회화", "토스"):
                speak.append(item)
            else:
                toeic.append(item)
        return {
            "toeic_words": normalize_items(toeic, "토익") or DEFAULT_VOCAB["toeic_words"],
            "speaking_phrases": normalize_items(speak, "토스·회화") or DEFAULT_VOCAB["speaking_phrases"],
        }
    return None


def load_progress() -> dict[str, Any]:
    today_str = date.today().isoformat()
    default_state = {
        "daily_count": {today_str: 0},
        "decks": {},
    }
    if not PROGRESS_PATH.exists():
        return default_state
    try:
        data = json.loads(PROGRESS_PATH.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return default_state
        data.setdefault("daily_count", {})
        data["daily_count"].setdefault(today_str, 0)
        data.setdefault("decks", {})
        return data
    except Exception:
        return default_state


def save_progress() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "daily_count": st.session_state.daily_count,
        "decks": st.session_state.decks_data,
    }
    PROGRESS_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def init_decks_state(vocab: dict[str, list[dict[str, str]]]) -> None:
    if "vocab_data" not in st.session_state:
        st.session_state.vocab_data = vocab

    saved = load_progress()
    if "daily_count" not in st.session_state:
        st.session_state.daily_count = saved["daily_count"]
    st.session_state.daily_count.setdefault(date.today().isoformat(), 0)

    if "decks_data" not in st.session_state:
        decks_data: dict[str, Any] = {}
        for spec in DECK_SPECS:
            default_pos = "토익" if spec.key == "toeic" else "토스·회화"
            items = list(st.session_state.vocab_data[spec.vocab_key])
            random.shuffle(items)
            prev = saved["decks"].get(spec.key, {})
            prev_deck = normalize_items(prev.get("deck") or [], default_pos) or items
            prev_hist: dict[str, Any] = {}
            for b_key, b_val in (prev.get("history") or {"0": empty_batch_history()}).items():
                norm_b = empty_batch_history()
                for cat in CATEGORIES:
                    norm_b[cat] = normalize_items(b_val.get(cat, []), default_pos)
                prev_hist[str(b_key)] = norm_b
            prev_weak = normalize_items(prev.get("weak_queue") or [], default_pos)

            decks_data[spec.key] = {
                "deck": prev_deck,
                "batch": max(0, int(prev.get("batch", 0))),
                "card": max(0, int(prev.get("card", 0))),
                "flip": False,
                "history": prev_hist or {"0": empty_batch_history()},
                "weak_queue": prev_weak,
                "weak_idx": int(prev.get("weak_idx", 0)),
                "weak_flip": False,
            }
        st.session_state.decks_data = decks_data
        save_progress()


def get_batch_history(deck_state: dict[str, Any], batch_idx: int) -> dict[str, list[dict[str, str]]]:
    key = str(batch_idx)
    if key not in deck_state["history"]:
        deck_state["history"][key] = empty_batch_history()
    return deck_state["history"][key]


def get_batch_items(deck: list[dict[str, str]], batch_idx: int) -> list[dict[str, str]]:
    if not deck:
        return []
    start = batch_idx * BATCH_SIZE
    if start < len(deck):
        return deck[start : start + BATCH_SIZE]
    offset = start % len(deck)
    rotated = deck[offset:] + deck[:offset]
    return rotated[:BATCH_SIZE]


def record_daily_review() -> None:
    today_str = date.today().isoformat()
    st.session_state.daily_count[today_str] = st.session_state.daily_count.get(today_str, 0) + 1


def classify_item(deck_key: str, batch_idx: int, word_item: dict[str, str], category: str) -> None:
    deck_state = st.session_state.decks_data[deck_key]
    hist = get_batch_history(deck_state, batch_idx)
    for cat in CATEGORIES:
        hist[cat] = [w for w in hist[cat] if w["word"] != word_item["word"]]
    hist[category].append(word_item)
    record_daily_review()
    save_progress()


def build_weak_queue(deck_key: str, scope: str = "current_batch") -> int:
    deck_state = st.session_state.decks_data[deck_key]
    seen: set[str] = set()
    queue: list[dict[str, str]] = []

    if scope == "all_batches":
        histories = list(deck_state["history"].values())
    else:
        histories = [get_batch_history(deck_state, deck_state["batch"])]

    for hist in histories:
        for cat in ("unknown", "vague"):
            for item in hist.get(cat, []):
                if item["word"] not in seen:
                    seen.add(item["word"])
                    queue.append(item)

    random.shuffle(queue)
    deck_state["weak_queue"] = queue
    deck_state["weak_idx"] = 0
    deck_state["weak_flip"] = False
    save_progress()
    return len(queue)


def reshuffle_deck(deck_key: str, vocab_key: str) -> None:
    items = list(st.session_state.vocab_data[vocab_key])
    random.shuffle(items)
    st.session_state.decks_data[deck_key] = {
        "deck": items,
        "batch": 0,
        "card": 0,
        "flip": False,
        "history": {"0": empty_batch_history()},
        "weak_queue": [],
        "weak_idx": 0,
        "weak_flip": False,
    }
    save_progress()


def speak_button(text: str, label: str, key: str) -> None:
    safe_text = json.dumps(text)
    components.html(
        f"""
        <button id="tts_{key}" style="
            width:100%;padding:7px 10px;border-radius:8px;border:1px solid #d1d5db;
            background:#f9fafb;color:#111827;font-size:13px;font-weight:600;cursor:pointer;">
            {label}
        </button>
        <script>
        (function() {{
            const btn = document.getElementById("tts_{key}");
            btn.onclick = function() {{
                const synth = window.parent.speechSynthesis || window.speechSynthesis;
                if (!synth) return;
                synth.cancel();
                const utter = new SpeechSynthesisUtterance({safe_text});
                utter.lang = "en-US";
                utter.rate = 0.95;
                synth.speak(utter);
            }};
        }})();
        </script>
        """,
        height=44,
    )


def inject_keyboard_shortcuts() -> None:
    components.html(
        """
        <script>
        (function() {
            const doc = window.parent.document;
            if (doc.__flashcardShortcutsInstalled) return;
            doc.__flashcardShortcutsInstalled = true;
            doc.addEventListener("keydown", function(e) {
                const active = doc.activeElement;
                if (!active) return;
                const tag = active.tagName;
                if (tag === "INPUT" || tag === "TEXTAREA" || active.isContentEditable) return;

                const clickMatch = (label) => {
                    const panel = doc.querySelector('[data-testid="stTabs"] ~ div') || doc;
                    const btns = Array.from(panel.querySelectorAll("button"));
                    const target = btns.find((b) => !b.disabled && b.innerText.includes(label));
                    if (target) target.click();
                };

                if (e.key === "ArrowRight") { e.preventDefault(); clickMatch("아는 것"); }
                else if (e.key === "ArrowLeft") { e.preventDefault(); clickMatch("모르는 것"); }
                else if (e.key === "ArrowUp") { e.preventDefault(); clickMatch("애매한 것"); }
                else if (e.key === "ArrowDown" || e.key === " ") { e.preventDefault(); clickMatch("뜻 보기/숨기기"); }
            }, { passive: false });
        })();
        </script>
        """,
        height=0,
    )


def render_card_box(item: dict[str, str], flipped: bool) -> None:
    font_size = 34 if len(item["word"]) > 16 else 54
    if flipped:
        back_html = (
            '<hr style="margin:22px auto;width:65%;border:0;border-top:1px solid #e5e7eb;">'
            f'<div style="font-size:22px;color:#2563eb;font-weight:700;margin-bottom:16px;">{item["definition"]}</div>'
            '<div style="text-align:left;max-width:620px;margin:0 auto 12px auto;">'
            f'<div style="font-size:16px;color:#111827;font-style:italic;">1. "{item["example"]}"</div>'
            f'<div style="font-size:14px;color:#4b5563;margin-top:2px;">↳ {item["example_ko"]}</div>'
            "</div>"
            '<div style="text-align:left;max-width:620px;margin:0 auto;">'
            f'<div style="font-size:16px;color:#111827;font-style:italic;">2. "{item["example2"]}"</div>'
            f'<div style="font-size:14px;color:#4b5563;margin-top:2px;">↳ {item["example2_ko"]}</div>'
            "</div>"
        )
    else:
        back_html = '<div style="margin-top:28px;font-size:15px;color:#9ca3af;">↓ / Space 또는 버튼으로 뜻·예문 확인</div>'

    html = (
        '<div style="background:#fff;border:2px solid #e5e7eb;border-radius:20px;padding:44px 28px;'
        'text-align:center;box-shadow:0 8px 24px rgba(0,0,0,0.06);margin:14px auto;max-width:740px;'
        'min-height:280px;display:flex;flex-direction:column;justify-content:center;">'
        f'<div style="font-size:15px;color:#6b7280;margin-bottom:8px;">[{item["pos"]}]</div>'
        f'<div style="font-size:{font_size}px;font-weight:800;color:#111827;">{item["word"]}</div>'
        f"{back_html}</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def render_study_tab(spec: DeckSpec) -> None:
    state = st.session_state.decks_data[spec.key]
    deck: list[dict[str, str]] = state["deck"]
    total_batches = max(1, (len(deck) + BATCH_SIZE - 1) // BATCH_SIZE)
    b_idx = max(0, int(state["batch"]))
    state["batch"] = b_idx

    batch_items = get_batch_items(deck, b_idx)
    hist = get_batch_history(state, b_idx)

    c1, c2, c3, c4, c5 = st.columns([2.2, 1, 1, 1.1, 1])
    with c1:
        st.markdown(f"#### {spec.title} · 묶음 #{b_idx + 1} (기준 {total_batches}묶음 / {len(deck)}개)")
    with c2:
        if st.button("⬅ 이전 묶음", key=f"{spec.key}_pb", use_container_width=True, disabled=(b_idx == 0)):
            state["batch"] -= 1
            state["card"] = 0
            state["flip"] = False
            save_progress()
            st.rerun()
    with c3:
        if st.button("다음 묶음 ➡", key=f"{spec.key}_nb", use_container_width=True):
            state["batch"] += 1
            state["card"] = 0
            state["flip"] = False
            get_batch_history(state, state["batch"])
            save_progress()
            st.rerun()
    with c4:
        if st.button("🎯 약점 큐 생성", key=f"{spec.key}_wq_btn", use_container_width=True):
            cnt = build_weak_queue(spec.key, scope="current_batch")
            st.toast(f"약점 큐 {cnt}개 준비됨 (약점 큐 탭에서 학습)")
    with c5:
        if st.button("🔀 다시 섞기", key=f"{spec.key}_shuf", use_container_width=True):
            reshuffle_deck(spec.key, spec.vocab_key)
            st.rerun()

    st.progress(
        min(state["card"] / max(len(batch_items), 1), 1.0),
        text=f"{min(state['card'], len(batch_items))} / {len(batch_items)} 완료",
    )

    sub_card, sub_skim, sub_weak = st.tabs([
        "🃏 카드 학습",
        "👀 스키밍(30개 한눈에)",
        f"🎯 약점 큐 ({len(state['weak_queue'])})",
    ])

    with sub_card:
        c_idx = state["card"]
        if c_idx < len(batch_items):
            item = batch_items[c_idx]
            render_card_box(item, state["flip"])

            tts1, tts2, tts3 = st.columns(3)
            with tts1:
                speak_button(item["word"], "🔊 단어 듣기", f"{spec.key}_{b_idx}_{c_idx}_w")
            with tts2:
                speak_button(item["example"], "🔊 예문 1 듣기", f"{spec.key}_{b_idx}_{c_idx}_e1")
            with tts3:
                speak_button(item["example2"], "🔊 예문 2 듣기", f"{spec.key}_{b_idx}_{c_idx}_e2")

            _, col_u, _ = st.columns([1.5, 1, 1.5])
            with col_u:
                if st.button("↑ 애매한 것", key=f"{spec.key}_v", use_container_width=True):
                    classify_item(spec.key, b_idx, item, "vague")
                    state["card"] += 1
                    state["flip"] = False
                    save_progress()
                    st.rerun()

            _, col_l, col_m, col_r, _ = st.columns([0.5, 1, 1, 1, 0.5])
            with col_l:
                if st.button("← 모르는 것", key=f"{spec.key}_uk", use_container_width=True, type="primary"):
                    classify_item(spec.key, b_idx, item, "unknown")
                    state["card"] += 1
                    state["flip"] = False
                    save_progress()
                    st.rerun()
            with col_m:
                if st.button("↩ 이전 카드", key=f"{spec.key}_pc", use_container_width=True, disabled=(c_idx == 0)):
                    state["card"] -= 1
                    state["flip"] = False
                    st.rerun()
            with col_r:
                if st.button("아는 것 →", key=f"{spec.key}_kn", use_container_width=True, type="primary"):
                    classify_item(spec.key, b_idx, item, "known")
                    state["card"] += 1
                    state["flip"] = False
                    save_progress()
                    st.rerun()

            _, col_d, _ = st.columns([1.5, 1, 1.5])
            with col_d:
                if st.button("↓ 뜻 보기/숨기기", key=f"{spec.key}_fl", use_container_width=True):
                    state["flip"] = not state["flip"]
                    st.rerun()
        else:
            st.success(f"🎉 묶음 #{b_idx + 1} 분류 완료!")
            m1, m2, m3 = st.columns(3)
            m1.metric("✅ 아는 것", len(hist["known"]))
            m2.metric("🤔 애매한 것", len(hist["vague"]))
            m3.metric("❌ 모르는 것", len(hist["unknown"]))

            b_col1, b_col2, b_col3 = st.columns(3)
            with b_col1:
                if st.button("🎯 이 묶음 약점 재도전", key=f"{spec.key}_wq_retry", use_container_width=True, type="primary"):
                    build_weak_queue(spec.key, scope="current_batch")
                    st.rerun()
            with b_col2:
                if st.button("🔄 이 묶음 다시", key=f"{spec.key}_rep", use_container_width=True):
                    state["card"] = 0
                    state["flip"] = False
                    st.rerun()
            with b_col3:
                if st.button("다음 묶음 ➡", key=f"{spec.key}_end_next", use_container_width=True):
                    state["batch"] += 1
                    state["card"] = 0
                    state["flip"] = False
                    get_batch_history(state, state["batch"])
                    save_progress()
                    st.rerun()

    with sub_skim:
        show_defs = st.toggle("뜻·예문 함께 보기", value=False, key=f"{spec.key}_skim_defs")
        for idx, item in enumerate(batch_items):
            status = "미분류"
            for cat, label in (("known", "✅ 앎"), ("vague", "🤔 애매"), ("unknown", "❌ 모름")):
                if any(w["word"] == item["word"] for w in hist[cat]):
                    status = label
                    break

            r1, r2, r3, r4, r5 = st.columns([2.1, 3.4, 0.9, 0.9, 0.9])
            with r1:
                st.markdown(f"**{idx + 1}. {item['word']}** `{status}`")
            with r2:
                if show_defs:
                    st.caption(
                        f"**{item['definition']}**\n"
                        f"1) {item['example']} ({item['example_ko']})\n"
                        f"2) {item['example2']} ({item['example2_ko']})"
                    )
                else:
                    st.caption(f"[{item['pos']}]")
            with r3:
                if st.button("앎", key=f"{spec.key}_sk_k_{idx}", use_container_width=True):
                    classify_item(spec.key, b_idx, item, "known")
                    st.rerun()
            with r4:
                if st.button("애매", key=f"{spec.key}_sk_v_{idx}", use_container_width=True):
                    classify_item(spec.key, b_idx, item, "vague")
                    st.rerun()
            with r5:
                if st.button("모름", key=f"{spec.key}_sk_u_{idx}", use_container_width=True):
                    classify_item(spec.key, b_idx, item, "unknown")
                    st.rerun()

    with sub_weak:
        wq_scope = st.radio(
            "약점 큐 범위",
            options=["current_batch", "all_batches"],
            format_func=lambda x: "현재 묶음 약점만" if x == "current_batch" else "전체 묶음 약점 모으기",
            horizontal=True,
            key=f"{spec.key}_wq_scope",
        )
        if st.button("약점 큐 새로 만들기", key=f"{spec.key}_wq_rebuild"):
            build_weak_queue(spec.key, scope=wq_scope)
            st.rerun()

        queue = state["weak_queue"]
        w_idx = state["weak_idx"]
        if not queue:
            st.info("현재 약점 큐가 비어 있습니다. 모르는 것/애매한 것을 분류한 뒤 생성해 보세요.")
        elif w_idx < len(queue):
            st.caption(f"약점 재도전 {w_idx + 1} / {len(queue)}")
            item = queue[w_idx]
            render_card_box(item, state["weak_flip"])

            w_tts1, w_tts2, w_tts3 = st.columns(3)
            with w_tts1:
                speak_button(item["word"], "🔊 단어 듣기", f"{spec.key}_w_{w_idx}_w")
            with w_tts2:
                speak_button(item["example"], "🔊 예문 1 듣기", f"{spec.key}_w_{w_idx}_e1")
            with w_tts3:
                speak_button(item["example2"], "🔊 예문 2 듣기", f"{spec.key}_w_{w_idx}_e2")

            wc1, wc2, wc3, wc4 = st.columns(4)
            with wc1:
                if st.button("뜻 보기", key=f"{spec.key}_wf", use_container_width=True):
                    state["weak_flip"] = not state["weak_flip"]
                    st.rerun()
            with wc2:
                if st.button("모름(유지)", key=f"{spec.key}_wu", use_container_width=True):
                    classify_item(spec.key, b_idx, item, "unknown")
                    state["weak_idx"] += 1
                    state["weak_flip"] = False
                    st.rerun()
            with wc3:
                if st.button("애매(유지)", key=f"{spec.key}_wv", use_container_width=True):
                    classify_item(spec.key, b_idx, item, "vague")
                    state["weak_idx"] += 1
                    state["weak_flip"] = False
                    st.rerun()
            with wc4:
                if st.button("극복(앎)", key=f"{spec.key}_wk", use_container_width=True, type="primary"):
                    classify_item(spec.key, b_idx, item, "known")
                    state["weak_idx"] += 1
                    state["weak_flip"] = False
                    st.rerun()
        else:
            st.success("약점 큐 1회전 완료!")
            if st.button("남은 약점 다시 돌리기", key=f"{spec.key}_wq_again", type="primary"):
                build_weak_queue(spec.key, scope=wq_scope)
                st.rerun()


def render_review_tab() -> None:
    st.subheader("📊 묶음별·파트별 모아보기 & CSV 내보내기")
    chosen_title = st.radio("파트 선택", [s.title for s in DECK_SPECS], horizontal=True)
    spec = next(s for s in DECK_SPECS if s.title == chosen_title)
    state = st.session_state.decks_data[spec.key]

    batch_keys = sorted(state["history"].keys(), key=lambda x: int(x))
    selected_key = st.selectbox(
        "묶음 선택",
        options=batch_keys,
        format_func=lambda x: f"묶음 #{int(x) + 1}",
    )
    hist = state["history"][selected_key]

    t_u, t_v, t_k = st.tabs([
        f"❌ 모르는 것 ({len(hist['unknown'])})",
        f"🤔 애매한 것 ({len(hist['vague'])})",
        f"✅ 아는 것 ({len(hist['known'])})",
    ])

    for tab, cat in ((t_u, "unknown"), (t_v, "vague"), (t_k, "known")):
        with tab:
            rows = hist[cat]
            if not rows:
                st.write("항목이 없습니다.")
            else:
                df = pd.DataFrame(rows)[["word", "pos", "definition", "example", "example_ko", "example2", "example2_ko"]]
                df.columns = ["단어/표현", "유형", "뜻", "예문 1", "예문 1 뜻", "예문 2", "예문 2 뜻"]
                st.dataframe(df, use_container_width=True, hide_index=True)
                st.download_button(
                    f"{cat} CSV 다운로드",
                    data=df.to_csv(index=False).encode("utf-8-sig"),
                    file_name=f"{spec.key}_batch{int(selected_key)+1}_{cat}.csv",
                    mime="text/csv",
                    key=f"dl_{spec.key}_{selected_key}_{cat}",
                )


def main() -> None:
    vocab = ensure_vocab_file()
    init_decks_state(vocab)
    inject_keyboard_shortcuts()

    today_str = date.today().isoformat()
    with st.sidebar:
        st.title("📚 플래시카드 v2.3")
        st.metric("오늘 분류한 카드", f"{st.session_state.daily_count.get(today_str, 0)}개")
        st.caption(f"저장 파일: `{PROGRESS_PATH.name}`")

        st.divider()
        st.markdown("**외부 단어장 불러오기 (JSON/CSV)**")
        uploaded = st.file_uploader("vocab.json 또는 csv", type=["json", "csv"], label_visibility="collapsed")
        if uploaded is not None and st.button("단어장 적용", use_container_width=True):
            parsed = parse_uploaded_vocab(uploaded)
            if parsed:
                VOCAB_PATH.write_text(json.dumps(parsed, ensure_ascii=False, indent=2), encoding="utf-8")
                st.session_state.vocab_data = parsed
                for spec in DECK_SPECS:
                    reshuffle_deck(spec.key, spec.vocab_key)
                st.success("외부 단어장을 적용했습니다.")
                st.rerun()
            else:
                st.error("형식을 확인해 주세요. (JSON: toeic_words/speaking_phrases, CSV: bucket,word,pos,definition,example,example_ko,example2,example2_ko)")

        st.divider()
        st.markdown("**단축키:** `→` 앎 · `←` 모름 · `↑` 애매 · `↓/Space` 뜻")

    tab_toeic, tab_speak, tab_review = st.tabs([
        "⚡ 토익 (단어)",
        "🗣️ 토스·비즈니스 회화",
        "📊 파트별 모아보기",
    ])
    with tab_toeic:
        render_study_tab(DECK_SPECS[0])
    with tab_speak:
        render_study_tab(DECK_SPECS[1])
    with tab_review:
        render_review_tab()


if __name__ == "__main__":
    main()