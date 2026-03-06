import streamlit as st
import pandas as pd
import plotly.express as px
from database import init_db, get_all_vegetables, add_price_report, SessionLocal
from logic import get_reports_as_df, filter_outliers, get_summary_stats, check_subscriptions
from models import User, Subscription, Vegetable

# 初始化資料庫
init_db()

# 頁面配置
st.set_page_config(page_title="菜價小幫手", page_icon="🥬", layout="wide")

# 側邊欄導航
st.sidebar.title("🥬 菜價小幫手")
page = st.sidebar.selectbox("切換功能頁面", ["📊 今日菜價看板", "✍️ 我要回報", "🔔 低價訂閱設定", "🏆 貢獻排行榜"])

# 模擬登入用戶 (MVP 使用 Guest)
db = SessionLocal()
guest_user = db.query(User).filter_by(username="Guest").first()
db.close()

# --- 頁面實作 ---

if page == "📊 今日菜價看板":
    st.header("📊 今日菜價看板")
    df = get_reports_as_df()
    
    if df.empty:
        st.info("目前尚無報價數據，快去成為首位貢獻者吧！")
    else:
        # 數據過濾與統計
        clean_df = filter_outliers(df)
        stats = get_summary_stats(clean_df)
        
        # 數據亮點
        col1, col2, col3 = st.columns(3)
        with col1:
            cheapest = clean_df.loc[clean_df['price'].idxmin()]
            st.metric("今日全台最低價", f"${cheapest['price']}", f"{cheapest['veg_name']} @ {cheapest['location']}")
        with col2:
            st.metric("總回報次數", len(df))
        with col3:
            st.metric("已監控蔬菜種類", len(clean_df['veg_name'].unique()))

        # 圖表展示
        st.subheader("價格分佈圖")
        fig = px.box(clean_df, x="veg_name", y="price", color="veg_name", points="all", labels={"veg_name": "蔬菜", "price": "單價"})
        st.plotly_chart(fig, use_container_width=True)

        # 統計表格
        st.subheader("詳細統計")
        st.dataframe(stats, use_container_width=True)

elif page == "✍️ 我要回報":
    st.header("✍️ 我要回報菜價")
    st.write("填寫您在市場、超市看到的真實價格，幫助鄰里省錢！")
    
    vegs = get_all_vegetables()
    veg_names = {v.name: v.id for v in vegs}
    
    with st.form("report_form", clear_on_submit=True):
        selected_veg = st.selectbox("蔬菜種類", options=list(veg_names.keys()))
        price = st.number_input("購買價格 (台幣)", min_value=1.0, step=1.0)
        location = st.text_input("購買地點 (例如：全聯大安店、南門市場)", placeholder="請輸入店名或市場名")
        
        # 模擬經緯度 (台北 25.0, 121.5)
        submitted = st.form_submit_button("提交回報")
        
        if submitted:
            if not location:
                st.error("請輸入購買地點")
            else:
                report = add_price_report(veg_names[selected_veg], price, location, guest_user.id)
                st.success(f"回報成功！感謝您的貢獻。")
                
                # 檢查訂閱通知
                matched_users = check_subscriptions(veg_names[selected_veg], price)
                if matched_users:
                    st.toast(f"🔔 觸發低價提醒！已通知 {len(matched_users)} 位關注者。")

elif page == "🔔 低價訂閱設定":
    st.header("🔔 低價訂閱設定")
    st.write("設定您的目標價格，當有人報出更低的價格時，我們會通知您！")
    
    vegs = get_all_vegetables()
    veg_names = {v.name: v.id for v in vegs}
    
    col1, col2 = st.columns(2)
    with col1:
        with st.form("sub_form"):
            selected_veg = st.selectbox("我想關注", options=list(veg_names.keys()))
            target_price = st.number_input("當低於此價格時通知我", min_value=1.0, step=1.0)
            sub_submitted = st.form_submit_button("儲存訂閱")
            
            if sub_submitted:
                db = SessionLocal()
                # 簡單檢查重複訂閱 (MVP)
                existing = db.query(Subscription).filter_by(user_id=guest_user.id, veg_id=veg_names[selected_veg]).first()
                if existing:
                    existing.target_price = target_price
                else:
                    new_sub = Subscription(user_id=guest_user.id, veg_id=veg_names[selected_veg], target_price=target_price)
                    db.add(new_sub)
                db.commit()
                db.close()
                st.success(f"已成功設定 {selected_veg} 的低價提醒 ($ {target_price})！")

    with col2:
        st.subheader("我的訂閱清單")
        db = SessionLocal()
        my_subs = db.query(Subscription).filter_by(user_id=guest_user.id).all()
        if not my_subs:
            st.info("您目前尚未設定任何訂閱。")
        else:
            sub_data = [{"蔬菜": s.vegetable.name, "目標價": f"${s.target_price}"} for s in my_subs]
            st.table(sub_data)
        db.close()

elif page == "🏆 貢獻排行榜":
    st.header("🏆 貢獻排行榜")
    st.write("向這些熱心的省錢達人致敬！")
    
    db = SessionLocal()
    # 統計每個用戶的回報次數
    from sqlalchemy import func
    leaderboard = db.query(User.username, func.count(PriceReport.id).label('reports_count'))\
        .join(PriceReport)\
        .group_by(User.username)\
        .order_by(func.count(PriceReport.id).desc())\
        .all()
    db.close()
    
    if not leaderboard:
        st.info("排行榜目前空空如也，快去成為第一位上榜者！")
    else:
        lb_df = pd.DataFrame(leaderboard, columns=["用戶名稱", "總回報次數"])
        st.dataframe(lb_df, use_container_width=True)
