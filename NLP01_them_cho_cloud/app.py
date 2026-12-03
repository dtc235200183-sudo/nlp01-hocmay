# -*- coding: utf-8 -*-
"""DEMO – Phân tích cảm xúc review app nhà mạng (học phần Học máy, đề tài NLP-01).

Chạy:  streamlit run app.py        (cần chạy step6_train.py trước để có mô hình)

Bốn tab:
  1) Một review         -> nhãn dự đoán, độ tin cậy, các từ ảnh hưởng, so sánh 3 mô hình, lịch sử.
  2) Nhiều review       -> tải CSV hoặc dán bình luận, thống kê, từ khóa nổi bật, theo nhóm, tải kết quả.
  3) Dữ liệu            -> số liệu tập dữ liệu, biểu đồ EDA, chủ đề tiêu cực (LDA).
  4) Mô hình & đánh giá -> quy trình, so sánh mô hình, ablation, ma trận nhầm lẫn, phân tích lỗi, nhãn tay.
Tab 3–4 đọc trực tiếp các file trong reports/ do step4–step8 sinh ra, nên luôn khớp với báo cáo.
"""
import csv
import io
import json
import os
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))  # để joblib nạp được lớp VietnameseTextPreprocessor trong src/
from src.config import (ALL_MODELS_FILE, APPS, BEST_MODEL_FILE, FIGURES, LABEL_NAMES,  # noqa: E402
                        MODELS_DIR, TABLES)
from src.text_preprocessor import VietnameseTextPreprocessor  # noqa: E402

st.set_page_config(page_title="Cảm xúc review app nhà mạng", page_icon="📶", layout="wide")

# ----------------------------------------------------------------------------- giao diện (CSS)
NAVY, TEAL, RED, GREEN = "#13294B", "#12A4A0", "#D64545", "#2E9E5B"
st.markdown(f"""
<style>
.block-container {{ padding-top: 1.6rem; max-width: 1150px; }}
.hero {{ background: linear-gradient(120deg, {NAVY} 0%, #1d4d7a 55%, {TEAL} 100%);
        border-radius: 18px; padding: 26px 32px; color: white; margin-bottom: 18px; }}
.hero h1 {{ color: white; font-size: 2.05rem; margin: 0 0 6px 0; padding: 0; }}
.hero p {{ color: #dfeef5; margin: 0; font-size: 1.02rem; }}
.chips {{ margin-top: 14px; }}
.chip {{ display: inline-block; background: rgba(255,255,255,0.16); border: 1px solid rgba(255,255,255,0.28);
        border-radius: 999px; padding: 4px 12px; margin: 4px 6px 0 0; font-size: 0.85rem; color: white; }}
.result {{ border-radius: 16px; padding: 22px 26px; color: white; margin: 8px 0 14px 0; }}
.result .lab {{ font-size: 2rem; font-weight: 700; margin: 0; }}
.result .sub {{ font-size: 1rem; opacity: 0.92; margin: 4px 0 0 0; }}
.card {{ background: #F4F7FA; border: 1px solid #E3EAF1; border-radius: 14px; padding: 16px 18px; height: 100%; }}
.card h4 {{ margin: 0 0 6px 0; color: {NAVY}; font-size: 1.02rem; }}
.card p {{ margin: 0; color: #43505e; font-size: 0.93rem; }}
.word {{ display: flex; align-items: center; margin: 6px 0; font-size: 0.95rem; }}
.word .w {{ width: 34%; color: #1B2430; }}
.word .bar {{ height: 14px; border-radius: 7px; }}
.word .v {{ margin-left: 8px; color: #5b6875; font-size: 0.85rem; }}
.foot {{ text-align: center; color: #8a96a3; font-size: 0.82rem; margin-top: 28px; }}
</style>
""", unsafe_allow_html=True)


# ----------------------------------------------------------------------------- mô hình
@st.cache_resource  # nạp mô hình 1 lần cho mọi người dùng
def load():
    """Trả về (các mô hình theo tên, meta). Mô hình tốt nhất luôn có; NB/LR/SVC đã tinh chỉnh
    lấy từ all_tuned_models.joblib (chỉ gồm TF-IDF + bộ phân loại) nên phải gắn thêm bước
    tiền xử lý phía trước, với đúng cấu hình gộp phủ định đã chọn ở Bước 6."""
    meta = json.loads((MODELS_DIR / "model_meta.json").read_text(encoding="utf-8"))
    models = {meta["best_model"]: joblib.load(BEST_MODEL_FILE)}
    if ALL_MODELS_FILE.exists():
        prep = VietnameseTextPreprocessor(use_negation=meta.get("use_negation", True))
        for name, pipe in joblib.load(ALL_MODELS_FILE).items():
            if name != meta["best_model"]:
                models[name] = Pipeline([("prep", prep), *pipe.steps])
    return models, meta


@st.cache_data
def table(name: str):
    """Đọc một bảng kết quả trong reports/tables; trả về None nếu chưa chạy bước tạo ra nó."""
    f = TABLES / f"{name}.csv"
    return pd.read_csv(f, encoding="utf-8-sig") if f.exists() else None


def figure(name: str, caption: str = ""):
    f = FIGURES / name
    if f.exists():
        st.image(str(f), caption=caption or None, width="stretch")
    else:
        st.info(f"Chưa có hình `{name}` – hãy chạy lại bước tương ứng trong src/.")


def positive_score(pipe, texts) -> np.ndarray:
    """Điểm 0–1 cho lớp Tích cực. SVC không có xác suất -> dùng hàm sigmoid của khoảng cách."""
    if hasattr(pipe.named_steps["clf"], "predict_proba"):
        return pipe.predict_proba(texts)[:, 1]
    return 1 / (1 + np.exp(-pipe.decision_function(texts)))


def weights(clf) -> np.ndarray:
    """Trọng số của từng từ: dương -> Tích cực, âm -> Tiêu cực.
    LR/SVC: coef_. Naive Bayes: log P(từ|Tích cực) - log P(từ|Tiêu cực)."""
    return clf.coef_[0] if hasattr(clf, "coef_") else clf.feature_log_prob_[1] - clf.feature_log_prob_[0]


def explain(pipe, text: str, k: int = 6) -> pd.DataFrame:
    """Đóng góp của từng từ = giá trị TF-IDF trong câu × trọng số của từ đó trong mô hình."""
    clean = pipe.named_steps["prep"].transform([text])
    vec, clf = pipe.named_steps["tfidf"], pipe.named_steps["clf"]
    x = vec.transform(clean)
    w = weights(clf)
    names = vec.get_feature_names_out()
    idx = x.nonzero()[1]
    contrib = pd.DataFrame({"từ / cụm từ": names[idx], "đóng góp": x.toarray()[0, idx] * w[idx]})
    return contrib.reindex(contrib["đóng góp"].abs().sort_values(ascending=False).index).head(k)


def word_bars(df: pd.DataFrame) -> str:
    """Vẽ thanh đóng góp của từng từ: xanh kéo về Tích cực, đỏ kéo về Tiêu cực."""
    if df.empty:
        return "<p style='color:#5b6875'>Không có từ nào trong câu nằm trong từ điển của mô hình.</p>"
    top = max(df["đóng góp"].abs().max(), 1e-9)
    rows = []
    for word, val in zip(df["từ / cụm từ"], df["đóng góp"]):
        color = GREEN if val >= 0 else RED
        width = max(4, int(abs(val) / top * 60))
        rows.append(f"<div class='word'><span class='w'>{word.replace('_', ' ')}</span>"
                    f"<span class='bar' style='width:{width}%;background:{color}'></span>"
                    f"<span class='v'>{val:+.2f}</span></div>")
    return "".join(rows)


def bars_html(words, values, color: str) -> str:
    """Thanh ngang cho danh sách từ khóa (dùng chung một màu)."""
    top = max(max(values, default=0), 1e-9)
    return "".join(
        f"<div class='word'><span class='w'>{w.replace('_', ' ')}</span>"
        f"<span class='bar' style='width:{max(4, int(v / top * 60))}%;background:{color}'></span>"
        f"<span class='v'>{v:.2f}</span></div>" for w, v in zip(words, values))


def read_csv_any(up) -> pd.DataFrame:
    """Đọc CSV từ nhiều nguồn: thử UTF-8 trước, rồi bảng mã Windows tiếng Việt (CSV của Excel);
    đoán dấu phân cách trong số , ; tab | (mặc định là dấu phẩy)."""
    raw = up.getvalue()
    for enc in ("utf-8-sig", "cp1258", "cp1252"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError("không nhận ra bảng mã của file")
    try:
        sep = csv.Sniffer().sniff(text[:5000], delimiters=",;\t|").delimiter
    except csv.Error:  # file chỉ có 1 cột -> không có dấu phân cách
        sep = ","
    return pd.read_csv(io.StringIO(text), sep=sep)


def keyword_impact(pipe, texts, k: int = 10):
    """Cộng dồn đóng góp (TF-IDF × trọng số) của từng từ trên toàn bộ file.
    Âm nhiều nhất = từ kéo khách về phía chê; dương nhiều nhất = từ kéo về phía khen."""
    clean = pipe.named_steps["prep"].transform(list(texts))
    vec, clf = pipe.named_steps["tfidf"], pipe.named_steps["clf"]
    total = np.asarray(vec.transform(clean).multiply(weights(clf)).sum(axis=0)).ravel()
    names = vec.get_feature_names_out()
    neg = [(names[i], -total[i]) for i in np.argsort(total)[:k] if total[i] < 0]
    pos = [(names[i], total[i]) for i in np.argsort(total)[::-1][:k] if total[i] > 0]
    return neg, pos


if not BEST_MODEL_FILE.exists():
    st.error("Chưa có mô hình. Hãy chạy: python src/step6_train.py")
    st.stop()

models, meta = load()
best = meta["best_model"]
n_total = meta["n_train"] + meta["n_test"]
# Azure App Service tự đặt biến môi trường WEBSITE_SITE_NAME -> biết app đang chạy trên cloud hay trên máy
ON_AZURE = bool(os.environ.get("WEBSITE_SITE_NAME"))

# ----------------------------------------------------------------------------- thanh bên
with st.sidebar:
    st.markdown("### 📶 NLP01 · Sentiment")
    names = list(models)
    model_name = st.selectbox("Mô hình dùng để dự đoán", names, index=names.index(best),
                              help=f"{best} được chọn theo Macro F1 cross-validation trên tập train. "
                                   "Có thể đổi sang mô hình khác để so sánh.")
    pipe = models[model_name]
    cmp = table("b6_model_comparison")
    row = cmp[cmp["mo_hinh"] == model_name] if cmp is not None else pd.DataFrame()
    if len(row):  # số liệu đúng của mô hình đang chọn, lấy từ Bước 6
        f1, acc = float(row["test_macro_f1"].iloc[0]), float(row["test_accuracy"].iloc[0])
    else:
        f1, acc = meta["test_metrics"]["test_macro_f1"], meta["test_metrics"]["test_accuracy"]
    st.metric("Macro F1 (tập test)", f"{f1:.4f}")
    st.metric("Accuracy (tập test)", f"{acc:.4f}")
    st.caption(f"TF-IDF + **{model_name}** · huấn luyện trên {meta['n_train']:,} review")
    st.divider()
    st.markdown("**📚 Dữ liệu**")
    st.caption(f"{n_total:,} review của {len(APPS)} ứng dụng ({', '.join(APPS)}) trên Google Play "
               "và App Store · nhãn theo số sao: 1–2★ Tiêu cực, 4–5★ Tích cực · chia 80/20 phân tầng")
    if ON_AZURE:
        st.divider()
        st.markdown("**☁️ Triển khai**")
        st.caption("Microsoft Azure App Service · Linux · Python 3.12 · CI/CD bằng GitHub Actions: "
                   "mỗi lần push lên nhánh main, app tự build và cập nhật.")
    st.divider()
    st.markdown("**📖 Cách dùng**")
    st.caption("1. Tab *Một review*: nhập câu hoặc bấm câu mẫu → **Phân tích**.\n\n"
               "2. Tab *Nhiều review*: tải CSV hoặc dán bình luận → xem tổng quan, từ khóa, thống kê → tải kết quả.\n\n"
               "3. Tab *Dữ liệu* và *Mô hình & đánh giá*: số liệu thực nghiệm của đề tài.")
    st.divider()
    st.caption("Nhóm: Tráng Văn Đạt · Lường Thị Nga · Sùng A Chính · Heuangsombat Koymany\n\n"
               "Học phần Học máy · ICTU")

# ----------------------------------------------------------------------------- tiêu đề
st.markdown(f"""
<div class="hero">
  <h1>📶 Phân tích cảm xúc review ứng dụng nhà mạng</h1>
  <p>Nhập review của khách hàng về My Viettel, My VNPT, My MobiFone… mô hình cho biết khách đang khen hay chê, và vì sao.</p>
  <div class="chips">
    <span class="chip">🤖 {model_name} + TF-IDF</span>
    <span class="chip">🎯 Macro F1 {f1:.4f}</span>
    <span class="chip">📚 {n_total:,} review · {len(APPS)} ứng dụng</span>
    <span class="chip">🧪 Học máy · NLP-01</span>
    {'<span class="chip">☁️ Azure App Service</span>' if ON_AZURE else ''}
  </div>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["✍️ Một review", "📄 Nhiều review", "📊 Dữ liệu", "🧠 Mô hình & đánh giá"])

# ----------------------------------------------------------------------------- tab 1
SAMPLES = {
    "😡 Câu chê": "App hay bị trừ tiền data vô lý, gọi tổng đài ko ai nghe",
    "😊 Câu khen": "App dùng rất tiện, đăng ký gói cước nhanh, giao diện dễ dùng",
    "😐 Vừa khen vừa chê": "Giao diện đẹp nhưng hay bị lỗi đăng nhập, phải thử lại mấy lần",
}
if "review" not in st.session_state:
    st.session_state["review"] = SAMPLES["😡 Câu chê"]
if "history" not in st.session_state:
    st.session_state["history"] = []  # lịch sử phân tích trong phiên làm việc hiện tại


def use_sample(text: str):
    st.session_state["review"] = text


with tab1:
    st.caption("Thử nhanh với câu mẫu:")
    cols = st.columns(len(SAMPLES))
    for c, (name, text) in zip(cols, SAMPLES.items()):
        c.button(name, on_click=use_sample, args=(text,), width="stretch")

    txt = st.text_area("Nội dung review", key="review", height=110,
                       placeholder="Ví dụ: mạng chập chờn, nạp tiền xong không thấy cộng…")
    if st.button("🔍 Phân tích", type="primary") and txt.strip():
        p = float(positive_score(pipe, [txt])[0])
        lab = int(p >= 0.5)
        conf = max(p, 1 - p)
        color = GREEN if lab == 1 else RED
        icon = "😊" if lab == 1 else "😡"
        left, right = st.columns([1, 1.15], gap="large")
        with left:
            st.markdown(f"""
            <div class="result" style="background:{color}">
              <p class="lab">{icon} {LABEL_NAMES[lab]}</p>
              <p class="sub">Độ tin cậy {conf:.0%} · điểm tích cực {p:.2f} · {model_name}</p>
            </div>""", unsafe_allow_html=True)
            st.progress(p, text="Thang điểm: 0 = rất tiêu cực · 1 = rất tích cực (ngưỡng 0,5)")
            with st.expander("Văn bản sau tiền xử lý (mô hình 'nhìn thấy' gì?)"):
                st.code(pipe.named_steps["prep"].transform([txt])[0])
        with right:
            st.markdown("**Từ ảnh hưởng nhiều nhất**")
            st.caption("🟩 kéo về Tích cực · 🟥 kéo về Tiêu cực")
            st.markdown(word_bars(explain(pipe, txt)), unsafe_allow_html=True)

        if len(models) > 1:  # cùng một câu, các mô hình đã học có đồng ý với nhau không?
            st.markdown("**⚖️ So sánh các mô hình trên câu này**")
            rows = []
            for name, m in models.items():
                s = float(positive_score(m, [txt])[0])
                rows.append({"Mô hình": name + (" ⭐" if name == best else ""),
                             "Dự đoán": LABEL_NAMES[int(s >= 0.5)], "Điểm tích cực": round(s, 3)})
            st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True, column_config={
                "Điểm tích cực": st.column_config.ProgressColumn(
                    "Điểm tích cực", min_value=0.0, max_value=1.0, format="%.2f")})
            st.caption("⭐ mô hình được chọn theo cross-validation. NB và LR cho xác suất thật; "
                       "điểm của Linear SVC là sigmoid của khoảng cách tới siêu phẳng.")

        st.session_state["history"].insert(0, {
            "Thời gian": pd.Timestamp.now(tz="Asia/Ho_Chi_Minh").strftime("%H:%M:%S"),
            "Review": txt.strip(), "Mô hình": model_name, "Kết quả": LABEL_NAMES[lab],
            "Điểm tích cực": round(p, 3)})
        st.session_state["history"] = st.session_state["history"][:20]

    hist = st.session_state["history"]
    if hist:
        st.markdown("---")
        h1, h2 = st.columns([4, 1])
        h1.markdown(f"**🕘 Lịch sử phân tích trong phiên** ({len(hist)} câu)")
        if h2.button("Xóa lịch sử", width="stretch"):
            st.session_state["history"] = []
            st.rerun()
        hdf = pd.DataFrame(hist)
        n_pos_h = int((hdf["Kết quả"] == LABEL_NAMES[1]).sum())
        st.caption(f"😊 {n_pos_h} tích cực · 😡 {len(hdf) - n_pos_h} tiêu cực")
        st.dataframe(hdf, width="stretch", hide_index=True, column_config={
            "Điểm tích cực": st.column_config.ProgressColumn(
                "Điểm tích cực", min_value=0.0, max_value=1.0, format="%.2f")})

# ----------------------------------------------------------------------------- tab 2
with tab2:
    mode = st.radio("Nguồn dữ liệu", ["📁 Tải file CSV", "📋 Dán bình luận"], horizontal=True,
                    help="Dán bình luận: copy bình luận từ Google Play, Facebook, Shopee… mỗi dòng một bình luận.")
    df, col = None, None
    if mode == "📁 Tải file CSV":
        st.session_state.pop("pasted_df", None)
        up = st.file_uploader("Chọn file CSV có cột chứa nội dung review", type="csv")
        if up is None:
            st.info("Tải lên file CSV. Ứng dụng tự nhận mã hóa (UTF-8 hoặc CSV của Excel) và dấu phân cách, "
                    "rồi tự chọn cột có nội dung chữ dài nhất làm cột review. "
                    "File thử có sẵn: `data/interim/telecom_reviews_3star.csv` (review 3★ mô hình chưa từng thấy).")
        else:
            try:
                df = read_csv_any(up)
            except Exception as e:  # file hỏng hoặc không phải CSV
                st.error(f"Không đọc được file: {e}. Hãy lưu lại bằng Excel → Save As → **CSV UTF-8**.")
            if df is not None and len(df.columns) > 0:
                # Tự chọn sẵn cột chữ có nội dung dài nhất (thường là cột review), người dùng vẫn đổi được
                text_cols = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]
                default = (max(text_cols, key=lambda c: df[c].astype(str).str.len().mean())
                           if text_cols else df.columns[0])
                col = st.selectbox("Cột chứa nội dung review", df.columns,
                                   index=list(df.columns).index(default))
    else:
        pasted = st.text_area("Dán bình luận vào đây (mỗi dòng một bình luận)", height=200,
                              placeholder="Mạng chập chờn cả tuần nay\nNạp thẻ nhanh, app dễ dùng\n…")
        if st.button("🔍 Phân tích các bình luận", type="primary"):
            lines = [ln.strip() for ln in pasted.splitlines() if ln.strip()]
            if lines:
                st.session_state["pasted_df"] = pd.DataFrame({"Noi_dung": lines})
            else:
                st.warning("Chưa có bình luận nào.")
        if "pasted_df" in st.session_state:
            df, col = st.session_state["pasted_df"].copy(), "Noi_dung"

    if df is not None and col is not None and len(df) > 0:
        texts = df[col].fillna("").astype(str)
        df["diem_tich_cuc"] = positive_score(pipe, texts).round(3)
        df["du_doan"] = (df["diem_tich_cuc"] >= 0.5).astype(int).map(LABEL_NAMES)

        n = len(df)
        n_neg = int((df.du_doan == LABEL_NAMES[0]).sum())
        n_pos = n - n_neg
        m1, m2, m3 = st.columns(3)
        m1.metric("Tổng số review", f"{n:,}")
        m2.metric("😡 Tiêu cực", f"{n_neg:,}", f"{n_neg / max(n, 1):.0%}", delta_color="off")
        m3.metric("😊 Tích cực", f"{n_pos:,}", f"{n_pos / max(n, 1):.0%}", delta_color="off")

        t_over, t_kw, t_grp, t_data = st.tabs(
            ["📊 Tổng quan", "🔑 Từ khóa nổi bật", "🗂️ Theo nhóm / thời gian", "📋 Dữ liệu"])

        with t_over:
            chart = pd.DataFrame({"Số review": [n_neg, n_pos]}, index=[LABEL_NAMES[0], LABEL_NAMES[1]])
            st.bar_chart(chart, horizontal=True, height=180, color=TEAL)
            bins = pd.cut(df["diem_tich_cuc"], bins=[0, .2, .4, .6, .8, 1.0], include_lowest=True,
                          labels=["0–0,2", "0,2–0,4", "0,4–0,6", "0,6–0,8", "0,8–1"])
            st.markdown("**Phân bố điểm tích cực**")
            st.caption("Cột ở giữa (0,4–0,6) là các review mô hình phân vân, nên đọc lại bằng mắt.")
            st.bar_chart(bins.value_counts(sort=False).rename("Số review"), height=220, color=NAVY)

        with t_kw:
            st.caption("Cộng dồn ảnh hưởng của từng từ trên toàn bộ file: cho biết khách chê vì điều gì, khen vì điều gì.")
            neg_kw, pos_kw = keyword_impact(pipe, texts)
            k1, k2 = st.columns(2, gap="large")
            with k1:
                st.markdown("**😡 Từ khóa khiến khách chê**")
                st.markdown(bars_html([w for w, _ in neg_kw], [v for _, v in neg_kw], RED)
                            or "<p>Không có.</p>", unsafe_allow_html=True)
            with k2:
                st.markdown("**😊 Từ khóa khiến khách khen**")
                st.markdown(bars_html([w for w, _ in pos_kw], [v for _, v in pos_kw], GREEN)
                            or "<p>Không có.</p>", unsafe_allow_html=True)

        with t_grp:
            base = [c for c in df.columns if c not in (col, "du_doan", "diem_tich_cuc")]
            group_cols = [c for c in base if 2 <= df[c].nunique() <= 15]
            date_cols = [c for c in base if any(key in c.lower() for key in ("ngay", "date", "time", "thoi_gian"))]
            order = [LABEL_NAMES[0], LABEL_NAMES[1]]
            if group_cols:
                gcol = st.selectbox("Thống kê theo cột", group_cols,
                                    index=next((i for i, c in enumerate(group_cols)
                                                if any(key in c.lower() for key in ("app", "ung_dung", "sao"))), 0))
                ct = pd.crosstab(df[gcol].astype(str), df["du_doan"]).reindex(columns=order, fill_value=0)
                st.bar_chart(ct, color=[RED, GREEN], height=300)
            if date_cols:
                dates = pd.to_datetime(df[date_cols[0]], errors="coerce")
                if dates.notna().mean() > 0.5:
                    st.markdown(f"**Số review theo ngày** (cột `{date_cols[0]}`)")
                    ct_d = pd.crosstab(dates.dt.date, df["du_doan"]).reindex(columns=order, fill_value=0)
                    st.line_chart(ct_d, color=[RED, GREEN], height=260)
            if not group_cols and not date_cols:
                st.info("File chưa có cột phân nhóm (ví dụ tên ứng dụng, số sao) hoặc cột ngày để thống kê thêm.")

        with t_data:
            show = st.radio("Hiển thị", ["Tất cả", LABEL_NAMES[0], LABEL_NAMES[1]], horizontal=True)
            view = df if show == "Tất cả" else df[df.du_doan == show]
            st.dataframe(
                view[[col, "du_doan", "diem_tich_cuc"]].head(300),
                width="stretch", hide_index=True,
                column_config={
                    col: st.column_config.TextColumn("Nội dung review", width="large"),
                    "du_doan": st.column_config.TextColumn("Dự đoán"),
                    "diem_tich_cuc": st.column_config.ProgressColumn(
                        "Điểm tích cực", min_value=0.0, max_value=1.0, format="%.2f"),
                },
            )
        st.download_button("⬇️ Tải kết quả (CSV)", df.to_csv(index=False).encode("utf-8-sig"),
                           "ket_qua_du_doan.csv", "text/csv", type="primary")

# ----------------------------------------------------------------------------- tab 3: dữ liệu
# Tên chủ đề do nhóm đặt sau khi đọc từ khóa LDA (Bước 7). Nếu chạy lại LDA ra thứ tự khác,
# hãy điền tên vào cột ten_chu_de_(nhom_tu_dat) của b7_lda_topics_negative.csv – cột đó được ưu tiên.
TOPIC_NAMES = {1: "Chất lượng mạng", 2: "Chuẩn hóa thông tin thuê bao / đổi SIM", 3: "Gói cước – data",
               4: "Tổng đài – chăm sóc khách hàng", 5: "Trừ tiền – gia hạn", 6: "Lỗi đăng nhập / OTP"}

with tab3:
    split = table("b6_split")
    log = table("b3_cleaning_log")
    if split is not None:
        sp = split.set_index(split.columns[0])
        neg_all, pos_all = int(sp.loc[:, LABEL_NAMES[0]].sum()), int(sp.loc[:, LABEL_NAMES[1]].sum())
        d1, d2, d3, d4 = st.columns(4)
        d1.metric("Review sau làm sạch", f"{neg_all + pos_all:,}")
        d2.metric("😡 Tiêu cực (1–2★)", f"{neg_all:,}")
        d3.metric("😊 Tích cực (4–5★)", f"{pos_all:,}")
        d4.metric("Tỉ lệ lệch lớp", f"{neg_all / max(pos_all, 1):.2f} : 1")
        st.caption(f"Chia phân tầng 80/20: train {int(sp.loc['Train', 'Tổng']):,} · "
                   f"test {int(sp.loc['Test', 'Tổng']):,} review. Lớp lệch nên dùng Macro F1 làm thước đo chính.")

    st.markdown("#### Phân bố dữ liệu")
    e1, e2 = st.columns(2, gap="large")
    with e1:
        figure("b4_01_rating_distribution.png", "Số review theo số sao")
    with e2:
        figure("b4_02_label_by_app.png", "Tỉ lệ nhãn theo ứng dụng")
    e3, e4 = st.columns(2, gap="large")
    with e3:
        figure("b4_03_length_by_label.png", "Độ dài review theo nhãn")
    with e4:
        figure("b4_04_reviews_over_time.png", "Số review theo thời gian (dữ liệu lấy mẫu theo số sao)")

    if log is not None:
        with st.expander("Quy trình làm sạch dữ liệu (Bước 3)"):
            st.dataframe(log, width="stretch", hide_index=True)

    st.markdown("#### Sau tiền xử lý: từ và cụm từ phổ biến")
    g1, g2 = st.columns(2, gap="large")
    with g1:
        figure("b5_01_top_unigrams.png")
    with g2:
        figure("b5_02_top_bigrams.png")
    samples = table("b5_before_after_samples")
    if samples is not None:
        with st.expander("Ví dụ câu trước và sau tiền xử lý 7 giai đoạn (Bước 5)"):
            st.dataframe(samples, width="stretch", hide_index=True)

    lda = table("b7_lda_topics_negative")
    if lda is not None:
        st.markdown("#### Khách hàng chê về điều gì? (LDA – 6 chủ đề trong review tiêu cực)")
        name_col = next((c for c in lda.columns if c.startswith("ten_chu_de")), None)
        lda["Chủ đề"] = [(str(r[name_col]) if name_col and pd.notna(r[name_col]) and str(r[name_col]).strip()
                          else TOPIC_NAMES.get(int(r["chu_de"]), f"Chủ đề {r['chu_de']}")) for _, r in lda.iterrows()]
        lda = lda.sort_values("so_review", ascending=False)
        st.bar_chart(lda.set_index("Chủ đề")["so_review"].rename("Số review"), horizontal=True,
                     height=260, color=RED)
        st.dataframe(lda[["Chủ đề", "so_review", "tu_khoa"]].rename(
            columns={"so_review": "Số review", "tu_khoa": "Từ khóa đặc trưng"}), width="stretch", hide_index=True)

# ----------------------------------------------------------------------------- tab 4: mô hình
with tab4:
    st.markdown("#### Quy trình xử lý một review")
    steps = [
        ("1 · Tiền xử lý", "7 giai đoạn: che PII, chuẩn hóa Unicode và dấu thanh, emoji, teencode viễn thông, "
                           "tách từ pyvi, từ dừng có kiểm soát."),
        ("2 · TF-IDF", "Biến câu thành vector thưa theo tần suất từ và cụm n-gram, có sublinear_tf."),
        ("3 · Phân loại", "Naive Bayes, Logistic Regression, Linear SVC tinh chỉnh bằng GridSearchCV 5-fold, "
                          "chọn theo Macro F1 CV."),
        ("4 · Giải thích", "Đóng góp của từng từ = TF-IDF × trọng số mô hình."),
    ]
    cols = st.columns(len(steps))
    for c, (h, d) in zip(cols, steps):
        c.markdown(f"<div class='card'><h4>{h}</h4><p>{d}</p></div>", unsafe_allow_html=True)

    st.markdown("#### So sánh các mô hình")
    if cmp is not None:
        chart = cmp.set_index("mo_hinh")[["cv_macro_f1", "test_macro_f1"]].rename(
            columns={"cv_macro_f1": "Macro F1 CV (train)", "test_macro_f1": "Macro F1 test"})
        st.bar_chart(chart, stack=False, color=[NAVY, TEAL], height=300)
        st.dataframe(cmp.rename(columns={
            "mo_hinh": "Mô hình", "cv_macro_f1": "Macro F1 CV", "test_accuracy": "Accuracy test",
            "test_macro_f1": "Macro F1 test", "test_f1_tieu_cuc": "F1 Tiêu cực", "test_f1_tich_cuc": "F1 Tích cực",
            "thoi_gian_s": "Thời gian (s)"}), width="stretch", hide_index=True)
        st.caption(f"Mô hình được chọn: **{best}** – có Macro F1 cross-validation cao nhất. "
                   "Không chọn theo tập test để tránh 'nhìn trộm' dữ liệu kiểm tra.")
    else:
        st.info("Chưa có `reports/tables/b6_model_comparison.csv` – hãy chạy `python src/step6_train.py`.")

    params, abl = table("b6_best_params"), table("b6_ablation")
    p1, p2 = st.columns(2, gap="large")
    with p1:
        if params is not None:
            st.markdown("**Tham số tốt nhất (GridSearchCV)**")
            st.dataframe(params.rename(columns={"mo_hinh": "Mô hình", "so_to_hop_thu": "Số tổ hợp thử",
                                                "tham_so_tot_nhat": "Tham số"}), width="stretch", hide_index=True)
    with p2:
        if abl is not None:
            st.markdown("**Ablation: gộp từ phủ định (G6)**")
            st.dataframe(abl[["cau_hinh", "cv_macro_f1_train", "test_macro_f1", "duoc_chon_theo_CV"]].rename(
                columns={"cau_hinh": "Cấu hình", "cv_macro_f1_train": "Macro F1 CV", "test_macro_f1": "Macro F1 test",
                         "duoc_chon_theo_CV": "Được chọn"}), width="stretch", hide_index=True)

    st.markdown(f"#### Đánh giá {best} trên tập test")
    t = meta["test_metrics"]
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Macro F1", f"{t['test_macro_f1']:.4f}")
    k2.metric("Accuracy", f"{t['test_accuracy']:.4f}")
    k3.metric("F1 Tiêu cực", f"{t['test_f1_tieu_cuc']:.4f}")
    k4.metric("F1 Tích cực", f"{t['test_f1_tich_cuc']:.4f}")
    figure("b7_01_confusion_matrices.png", "Ma trận nhầm lẫn của các mô hình trên tập test")
    rep = table("b7_classification_report")
    if rep is not None:
        with st.expander("Báo cáo phân loại chi tiết (precision / recall / F1)"):
            st.dataframe(rep.rename(columns={rep.columns[0]: ""}), width="stretch", hide_index=True)
    figure("b7_02_top_features.png", "Các từ có trọng số lớn nhất của mỗi lớp")

    st.markdown("#### Phân tích lỗi và kiểm tra nhãn")
    by_star, audit = table("b7_error_by_rating"), table("b8_audit_result")
    a1, a2 = st.columns(2, gap="large")
    with a1:
        if by_star is not None:
            st.markdown("**Tỉ lệ lỗi theo số sao**")
            st.bar_chart(by_star.assign(rating=by_star["rating"].astype(str) + "★").set_index("rating")
                         ["ti_le_loi_%"].rename("Tỉ lệ lỗi (%)"), height=240, color=RED)
            st.caption("Review 4★ bị đoán sai nhiều nhất: nhiều câu 4★ thực chất là góp ý, phàn nàn nhẹ.")
    with a2:
        if audit is not None:
            st.markdown("**Gán nhãn tay mù (Bước 8)**")
            st.dataframe(audit.rename(columns={"so_sanh": "So sánh", "accuracy": "Accuracy",
                                               "macro_f1": "Macro F1"}), width="stretch", hide_index=True)
            st.caption("So với nhãn do người đọc gán, mô hình đạt Macro F1 cao hơn nhiều so với khi đo bằng "
                       "nhãn số sao, cho thấy một phần 'lỗi' thực ra do nhãn số sao bị nhiễu.")
    if by_star is None and audit is None:
        st.info("Chưa có kết quả Bước 7–8 trong reports/tables.")

st.markdown("<div class='foot'>Nhóm NLP01 · Học phần Học máy · Trường ĐH CNTT & Truyền thông – ĐH Thái Nguyên</div>",
            unsafe_allow_html=True)
