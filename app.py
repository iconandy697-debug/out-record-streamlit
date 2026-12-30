from pathlib import Path
import re
import streamlit as st

st.set_page_config(
    page_title="麻醉记录单演示",
    layout="wide",
    initial_sidebar_state="expanded",
)

dist_dir = Path(__file__).resolve().parent / "dist"
index_file = dist_dir / "index.html"


def build_inline_html(dist_path: Path, html_path: Path) -> str:
    html = html_path.read_text(encoding="utf-8")

    # 内联本地 CSS
    def replace_css(match):
        rel_path = match.group(1).lstrip("./").lstrip("/")
        target = dist_path / rel_path
        if target.exists():
            return f"<style>{target.read_text(encoding='utf-8')}</style>"
        return match.group(0)

    html = re.sub(
        r'<link[^>]+rel=["\']stylesheet["\'][^>]+href=["\']([^"\']+)["\'][^>]*/?>',
        replace_css,
        html,
        flags=re.IGNORECASE,
    )

    # 内联本地 JS
    def replace_js(match):
        full_tag = match.group(0)
        rel_path = match.group(1).lstrip("./").lstrip("/")
        target = dist_path / rel_path
        if target.exists():
            js_text = target.read_text(encoding="utf-8")
            script_type = ' type="module"' if "module" in full_tag else ""
            return f"<script{script_type}>{js_text}</script>"
        return full_tag

    html = re.sub(
        r'<script[^>]+src=["\']([^"\']+)["\'][^>]*>\s*</script>',
        replace_js,
        html,
        flags=re.IGNORECASE,
    )
    return html


with st.sidebar:
    st.markdown("### 麻醉记录单展示壳")
    record_id = st.text_input("示例记录编号", value="DEMO-001")
    mode = st.selectbox(
        "演示模式",
        options=["demo_local", "readonly"],
        format_func=lambda x: "本地演示（localStorage）" if x == "demo_local" else "只读预览",
    )
    frame_height = st.slider(
        "画布高度 (px)",
        min_value=720,
        max_value=1400,
        value=980,
        step=40,
    )
    st.caption("公网演示默认使用脱敏示例数据；浏览器内打印请使用记录单自带打印按钮。")
    if st.button("清除本地缓存提示", width="stretch"):
        st.info("请在记录单工具栏执行清空/重置，或清理当前域名下的 localStorage（anesthesia_record_full_v1）。")


if index_file.exists():
    rendered_html = build_inline_html(dist_dir, index_file)
    st.iframe(rendered_html, height=frame_height)
else:
    st.error(f"未找到文件：{index_file}")
