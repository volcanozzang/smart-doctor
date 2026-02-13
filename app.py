import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
import json

# 1. 환경 변수 로드 및 페이지 설정
load_dotenv()
st.set_page_config(page_title="Smart Doctor Pro", page_icon="🩺", layout="wide")

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    st.error("OPENAI_API_KEY를 확인해주세요.")
    st.stop()

client = OpenAI(api_key=api_key)

# 3. UI 구성
st.title("Smart Doctor Pro")
st.subheader("심층 차트 분석 및 상세 Clinical Plan")

col1, col2 = st.columns([1, 1.2])

with col1:
    st.error("⚠️ 주의: 환자의 이름, 주민번호 등 개인식별정보는 입력하지 마세요.")
    st.markdown("### 진료 기록 입력")
    
    c1, c2 = st.columns(2)
    with c1:
        age = st.text_input("나이", placeholder="예: 50")
    with c2:
        gender = st.selectbox("성별", ["M", "F"], index=1)
    
    chart_record = st.text_area(
        "Chart Record (자유롭게 입력하세요)", 
        height=450, 
        placeholder="증상, V/S, 검사결과, 과거력 등을 편하게 적어주세요..."
    )
    
    submit_btn = st.button("심층 분석 시작", type="primary", use_container_width=True)

with col2:
    st.markdown("### AI 전문의 심층 분석 결과")
    if submit_btn:
        if not chart_record:
            st.warning("분석할 차트 내용을 입력해 주세요.")
        else:
            with st.spinner("임상적 추론을 통해 상세 플랜을 수립 중입니다..."):
                try:
                    patient_info = f"{age}/{gender}"
                    
                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[
                            {"role": "system", "content": """당신은 20년 경력의 베테랑 내과 전문의입니다. 
                            입력된 차트를 바탕으로 감별진단 3개를 도출하되, 각 진단별로 다음 3가지를 반드시 포함하여 상세히 설명하세요:
                            1. 추론 근거 (Reasoning): 차트의 어떤 부분에서 이 진단을 유추했는지 의학적 논리 설명
                            2. 추가 검사 (Investigations): 확진을 위해 필요한 Lab, Imaging, 또는 타과 협진 제안
                            3. 치료 및 관리 (Treatment & Plan): 약물 처방, 생활 습관 교정, 추적 관찰 시점 등
                            
                            반드시 다음 JSON 형식으로만 답변하세요:
                            {
                              'ddx_list': [
                                {
                                  'title': '진단명',
                                  'reasoning': '상세한 의학적 추론 근거',
                                  'investigations': '필요한 추가 검사 리스트와 이유',
                                  'treatment': '구체적인 약물 및 치료 계획'
                                }
                              ]
                            }"""},
                            {"role": "user", "content": f"환자 정보: {patient_info}\n차트 내용: {chart_record}"}
                        ],
                        response_format={ "type": "json_object" }
                    )
                    
                    result = json.loads(response.choices[0].message.content)
                    
                    st.success(f"✅ {patient_info} 환자 케이스 분석 완료")

                    for i, item in enumerate(result['ddx_list']):
                        with st.expander(f"**{i+1}순위: {item['title']}**", expanded=(i==0)):
                            # 1. 추론 근거
                            st.markdown("#### 🧐 1. 추론한 이유 (Reasoning)")
                            st.write(item['reasoning'])
                            
                            # 2. 추가 검사
                            st.markdown("#### 🧪 2. 추가적인 검사 (Investigations)")
                            st.info(item['investigations'])
                            
                            # 3. 치료 계획
                            st.markdown("#### 💊 3. 치료 및 관리 (Treatment & Plan)")
                            st.warning(item['treatment'])
                            
                except Exception as e:
                    st.error(f"분석 중 오류가 발생했습니다: {e}")