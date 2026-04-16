import streamlit as st
from PIL import Image
import io

# --- 핵심 아스키 아트 변환 함수 ---
def image_to_ascii(image_source, output_width=100, aspect_ratio_correction=0.5):
    # 명암을 매핑하기 위한 ASCII 문자 세트
    ASCII_CHARS = ' .:-=+*#%@'

    try:
        # image_source가 파일 경로(str)이거나 바이트 데이터(bytes/BytesIO)인 경우를 처리합니다.
        if isinstance(image_source, str):
            img = Image.open(image_source)
        elif isinstance(image_source, (bytes, io.BytesIO)):
            # 바이트 데이터를 Pillow Image 객체로 변환
            img = Image.open(io.BytesIO(image_source) if isinstance(image_source, bytes) else image_source)
        else:
            return "오류: 올바른 이미지 데이터 형식이 아닙니다."

    except Exception as e:
        return f"오류: 이미지 처리 중 문제가 발생했습니다: {e}"

    # 가로 세로 비율을 유지하면서 새로운 높이 계산
    width, height = img.size
    aspect_ratio = height / width
    output_height = int(output_width * aspect_ratio * aspect_ratio_correction)

    # 이미지 크기 조정
    img = img.resize((output_width, output_height))

    # 흑백으로 변환
    img = img.convert('L')

    pixels = img.getdata()
    ascii_str = ""

    # 픽셀 명암을 ASCII 문자에 매핑
    for pixel_value in pixels:
        # 픽셀 값을 0-255 범위로 정규화하고 ASCII_CHARS 인덱스에 매핑
        index = int((pixel_value / 255) * (len(ASCII_CHARS) - 1))
        ascii_str += ASCII_CHARS[index]

    # 문자열을 줄 단위로 포맷팅
    ascii_art = ""
    for i in range(0, len(ascii_str), output_width):
        ascii_art += ascii_str[i:i + output_width] + "\n"

    return ascii_art

# --- 웹 앱 UI 설정 ---
st.set_page_config(page_title="아스키 아트 생성기", page_icon="🎨", layout="wide")
st.title("🎨 아스키 아트 생성기")
st.write("이미지를 업로드하고 나만의 아스키 아트를 만들어보세요!")

# --- 사이드바: 컨트롤 위젯 ---
st.sidebar.header("⚙️ 설정")
output_width = st.sidebar.slider(
    "출력 너비 (해상도):", min_value=50, max_value=300, value=150, step=10,
    help="값이 클수록 더 디테일해지지만 화면 밖으로 벗어날 수 있습니다."
)
aspect_correction = st.sidebar.slider(
    "종횡비 보정:", min_value=0.1, max_value=1.0, value=0.5, step=0.01,
    help="결과물이 너무 길쭉하거나 납작해보이면 이 값을 조절하세요."
)

# --- 메인 화면: 파일 업로드 위젯 ---
uploaded_file = st.file_uploader("이미지 파일을 업로드하세요 (JPG, PNG)", type=['png', 'jpg', 'jpeg'])

if uploaded_file is not None:
    col_left, col_right = st.columns([1, 2])
    
    with col_left:
        # 1. 업로드된 이미지 미리보기
        image = Image.open(uploaded_file)
        st.image(image, caption="원본 이미지", use_column_width=True)

    with col_right:
        # 2. 아스키 아트 변환 실행
        with st.spinner("아스키 아트로 변환 중입니다..."):
            image_bytes = uploaded_file.getvalue()
            ascii_result = image_to_ascii(io.BytesIO(image_bytes), output_width, aspect_correction)

        # 3. 아스키 아트 결과 출력
        st.subheader("결과 미리보기")
        
        if ascii_result.startswith("오류"):
            st.error(ascii_result)
        else:
            # HTML과 CSS를 활용해 검은 배경에 모노스페이스 폰트로 예쁘게 출력합니다.
            st.components.v1.html(
                f"""
                <div style="background-color: black; color: white; font-family: monospace; white-space: pre; padding: 15px; overflow-x: auto; font-size: 10px; line-height: 1;">
                    {ascii_result}
                </div>
                """,
                height=500,
                scrolling=True
            )

            # 4. 저장 및 다운로드 버튼 구현
            st.markdown("### 💾 다운로드")
            btn_col1, btn_col2 = st.columns(2)
            
            with btn_col1:
                st.download_button(
                    label="📥 TXT 파일로 다운로드",
                    data=ascii_result,
                    file_name="ascii_art.txt",
                    mime="text/plain"
                )

            with btn_col2:
                html_content = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>ASCII Art</title>
<style>
body {{ background-color: black; color: white; font-family: monospace; white-space: pre; font-size: 12px; line-height: 1; padding: 20px; }}
</style>
</head>
<body>
{ascii_result}
</body>
</html>"""
                st.download_button(
                    label="🌐 HTML 파일로 다운로드",
                    data=html_content,
                    file_name="ascii_art.html",
                    mime="text/html"
                )
else:
    st.info("👆 위 영역에 이미지를 드래그 앤 드롭하거나 클릭해서 업로드해주세요.")