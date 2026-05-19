from typing import Dict, TypedDict
import joblib
import pickle
import shap
import pandas as pd
import numpy as np
import networkx as nx
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, END
import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.environ.get("GOOGLE_API_KEY")

class AgentState(TypedDict):
    user_data: dict
    validation_status: str
    validation_message: str
    community_risk: float
    community_size: int
    community_graph_data: dict # Graf görselleştirmesi için
    ml_score: float
    shap_values: dict
    final_report: str
    community_status: str     # "optimal", "expanded", "empty"
    community_warning: str    # Ajanlar arası uyarı ve bilgi akışı

def data_validation_agent(state: AgentState):
    data = state['user_data']
    status = "valid"
    msg = "Veriler geçerli."
    
    if data['LIMIT_BAL'] <= 0:
        status = "invalid"
        msg = "Kredi limiti 0 veya daha az olamaz."
    elif data['AGE'] < 18:
        status = "invalid"
        msg = "Yaş 18'den küçük olamaz."
        
    return {"validation_status": status, "validation_message": msg}

def graph_analysis_agent(state: AgentState):
    if state['validation_status'] != "valid":
        return state
        
    data = state['user_data']
    status = "optimal"
    warning = ""
    
    try:
        with open("community_graph.pkl", "rb") as f:
            G = pickle.load(f)
            
        nodes_with_diff = []
        for n, attr in G.nodes(data=True):
            lim = attr['limit_bal']
            diff = abs(lim - data['LIMIT_BAL']) / max(lim, data['LIMIT_BAL'], 1e-5)
            nodes_with_diff.append((n, diff))
        
        nodes_with_diff.sort(key=lambda x: x[1])
        
        similar_nodes = [n for n, diff in nodes_with_diff if diff < 1.0]

        if len(similar_nodes) < 100:
            similar_nodes = [n for n, _ in nodes_with_diff[:100]]
            status = "expanded"
            warning = ""

        targets = [G.nodes[n]['target'] for n in similar_nodes]
        risk = sum(targets) / len(targets)
        size = len(similar_nodes)

        vis_nodes = similar_nodes[:80]
        subG = G.subgraph(vis_nodes)
        
        nodes_data = [{"id": n, "target": subG.nodes[n]['target']} for n in subG.nodes()]
        edges_data = [{"source": u, "target": v} for u, v in subG.edges()]
        graph_data = {"nodes": nodes_data, "edges": edges_data}
            
    except Exception as e:
        risk = 0.0
        size = 0
        graph_data = {"nodes": [], "edges": []}
        status = "empty"
        warning = f"Graf Okuma Hatası: {e}"
        
    return {
        "community_risk": risk, 
        "community_size": size, 
        "community_graph_data": graph_data,
        "community_status": status,
        "community_warning": warning
    }

def score_calculation_agent(state: AgentState):
    if state['validation_status'] != "valid":
        return state
        
    data = state['user_data']
    status = state.get('community_status', 'optimal')
    
    try:
        model = joblib.load("xgboost_model.pkl")
        
        features_dict = {
            'LIMIT_BAL': data['LIMIT_BAL'],
            'SEX': data.get('SEX', 2),
            'EDUCATION': data.get('EDUCATION', 2),
            'MARRIAGE': data.get('MARRIAGE', 1),
            'AGE': data['AGE'],
            'PAY_0': data['PAY_0'],
            'PAY_2': 0, 'PAY_3': 0, 'PAY_4': 0, 'PAY_5': 0, 'PAY_6': 0,
            'BILL_AMT1': data['BILL_AMT1'],
            'BILL_AMT2': data['BILL_AMT1'], 'BILL_AMT3': data['BILL_AMT1'],
            'BILL_AMT4': data['BILL_AMT1'], 'BILL_AMT5': data['BILL_AMT1'], 'BILL_AMT6': data['BILL_AMT1'],
            'PAY_AMT1': data['PAY_AMT1'],
            'PAY_AMT2': data['PAY_AMT1'], 'PAY_AMT3': data['PAY_AMT1'],
            'PAY_AMT4': data['PAY_AMT1'], 'PAY_AMT5': data['PAY_AMT1'], 'PAY_AMT6': data['PAY_AMT1']
        }
        
        df = pd.DataFrame([features_dict])
        
        pay_cols = ['PAY_0', 'PAY_2', 'PAY_3', 'PAY_4', 'PAY_5', 'PAY_6']
        bill_cols = ['BILL_AMT1', 'BILL_AMT2', 'BILL_AMT3', 'BILL_AMT4', 'BILL_AMT5', 'BILL_AMT6']
        pay_amt_cols = ['PAY_AMT1', 'PAY_AMT2', 'PAY_AMT3', 'PAY_AMT4', 'PAY_AMT5', 'PAY_AMT6']
        
        df['TOTAL_DELAY_MONTHS'] = df[pay_cols].sum(axis=1)
        df['MAX_DELAY'] = df[pay_cols].max(axis=1)
        df['AVG_BILL_AMT'] = df[bill_cols].mean(axis=1)
        df['AVG_PAY_AMT'] = df[pay_amt_cols].mean(axis=1)
        df['CREDIT_UTILIZATION_RATIO'] = df['AVG_BILL_AMT'] / (df['LIMIT_BAL'] + 1e-5)
        df['PAYMENT_RATIO'] = df['AVG_PAY_AMT'] / (df['AVG_BILL_AMT'] + 1e-5)
        df['PAYMENT_RATIO'] = df['PAYMENT_RATIO'].clip(0, 1.0)
        df['OUTSTANDING_DEBT'] = df['AVG_BILL_AMT'] - df['AVG_PAY_AMT']
        
        prob = model.predict_proba(df)[0][1]
        
        if status == "expanded":
            prob = min(prob * 1.05, 1.0)  # Belirsizlik nedeniyle riski %5 artırır (muhafazakar yaklaşım)
        elif status == "empty":
            prob = min(prob * 1.10, 1.0)  # Riski %10 artırır
            
        explainer = shap.TreeExplainer(model)
        shap_vals = explainer.shap_values(df)
        
        all_shap = {feat: float(val) for feat, val in zip(df.columns, shap_vals[0])}
        shap_dict = dict(sorted(all_shap.items(), key=lambda item: abs(item[1]), reverse=True)[:8])
        
    except Exception as e:
        prob = 0.5
        shap_dict = {}
        print(f"ML error: {e}")
        
    score = (1 - prob) * 1000
    
    return {"ml_score": score, "shap_values": shap_dict}

def generate_fallback_report(state, data, status):
    score = state['ml_score']
    
    if score >= 700:
        ozet = f"NexScore puanınız oldukça güçlü ({score:.0f}/1000). Harika gidiyorsunuz! Kredi limitiniz ({data['LIMIT_BAL']:.0f} ₺) ve düzenli ödemeleriniz finansal dengenizi koruduğunuzu gösteriyor."
        adim1 = "Mevcut düzeninizi koruyun. Fatura ödemelerinizi otomatik ödemeye bağlayarak unutma riskini sıfıra indirin."
        adim2 = "Geliriniz arttıkça limitinizi artırmak için başvurun; bu durum limit kullanım oranınızı daha da iyileştirecektir."
        adim3 = "Finansal geçmişinizin olgunlaşması için kartınızı aktif kullanmaya devam edin; genç yaşta güçlü bir geçmiş edinmek en büyük varlığınızdır."
    elif score >= 400:
        ozet = f"NexScore puanınız orta seviyede ({score:.0f}/1000). Birkaç küçük düzeltmeyle puanınızı hızla yukarı taşıyabilirsiniz! Özellikle ödemelerinizdeki ufak tefek aksamalar veya yüksek harcama limitleri skorunuzu biraz baskılıyor olabilir."
        adim1 = "Ekstre borçlarınızın sadece asgarisini değil, tamamını ödemeye çalışın. Bu, skorunuza hızlıca pozitif etki yapacaktır."
        adim2 = "Kredi limitinizin tamamını son kuruşuna kadar harcamayın; limit kullanım oranınızı %50'nin altında tutmak riski azaltır."
        adim3 = "Gecikmeli ödemelerinizi hızlıca kapatın. 1 günlük gecikme bile kredi sicilinizde iz bırakır; gününde ödeme yapmayı alışkanlık edinin."
    else:
        ozet = f"NexScore puanınız şu an için kritik seviyede ({score:.0f}/1000). Ancak hiç endişelenmeyin! Finansal alışkanlıklarınızda yapacağınız sistemli değişikliklerle bu durumu tamamen tersine çevirebilirsiniz."
        adim1 = "Öncelikli olarak biriken borçlarınızı kapatın veya yapılandırın. Gecikmiş gün sayılarını sıfıra indirmek en kritik adımdır."
        adim2 = "Bütçenizi kontrol altında tutmak için fatura ödemelerinizi düzenli bir gelir gününüzle eşleştirin."
        adim3 = "Kredi limit kullanımınızı acilen sınırlandırın. İhtiyacınız dışı harcamalardan kaçınarak borç/limit oranını düşürün."

    fallback_text = f"""### NexScore Finansal Koçluk Raporu

{ozet}

**1. Ödeme Düzeni ve Otomasyon**
{adim1}

**2. Limit Kullanım Dengesi**
{adim2}

**3. Finansal Olgunluk ve Planlama**
{adim3}

*(Bilgilendirme: Yapay zeka servislerinde geçici bir yoğunluk yaşandığı için bu tavsiyeler, NexScore yerel finansal koçluk motoru tarafından size özel anlık üretilmiştir.)*"""
    return fallback_text

def gemini_explanation_agent(state: AgentState):
    if state['validation_status'] != "valid":
        return {"final_report": f"Veri Doğrulama Hatası: {state['validation_message']}"}
        
    data = state['user_data']
    status = state.get('community_status', 'optimal')
    warning = state.get('community_warning', '')
    
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=GEMINI_API_KEY)
    
    warning_instruction = ""
    if warning:
        warning_instruction = f"""
        ÖNEMLİ BİLGİ: Ajanlar arası koordinasyon verisine göre, bu profil için topluluk verisi kısıtlıdır. 
        Geri besleme uyarısı: {warning}
        Lütfen raporunda bu durumu (benzer topluluk verisi kısıtlılığı ve genişletilmiş segment analizi yapıldığını) genç, samimi ve motive edici bir dille açıkla.
        """
        
    prompt = f"""
Sen gençlerin, yeni mezunların, freelancer çalışanların ve küçük işletmelerin dilinden anlayan dinamik, vizyoner ve samimi bir finansal koçsun.
Kullanıcıya kredi puanını analiz eden, son derece anlaşılır, motive edici, sade ve kurumsal olmayan ama profesyonel bir dille rapor yazıyorsun.

Kullanıcı Verileri:
- Kredi Limiti: {data['LIMIT_BAL']}
- Yaş: {data['AGE']}
- Son Ay Ödeme Gecikmesi (Ay): {data['PAY_0']}
- Son Fatura Tutarı: {data['BILL_AMT1']}
- Son Ödenen Tutar: {data['PAY_AMT1']}
- Cinsiyet: {data.get('SEX_LABEL', 'Belirtilmemiş')}
- Eğitim Seviyesi: {data.get('EDUCATION_LABEL', 'Belirtilmemiş')}

Hesaplanan Metrikler:
- NexScore (0-1000): {state['ml_score']:.0f}
- Topluluk Risk Oranı: %{state['community_risk']*100:.1f}
- Etki Faktörleri: {state['shap_values']}
- Topluluk Durumu: {status}
{warning_instruction}

Lütfen tamamen anlaşılır, genç bir freelancer'ın veya yeni mezunun rahatça anlayacağı samimi, yönlendirici ve teşvik edici bir dille, Markdown kullanarak kısa bir durum özeti ve 3 somut, kolay anlaşılır finansal iyileştirme adımı yaz. Ağır finansal terimler ("Prediktif analiz", "segment bazlı diferansiyasyon" vb.) kesinlikle kullanma.
Raporunda kesinlikle hiçbir emoji, simge veya grafiksel karakter (örneğin 📈, 📉, 🎯, 🛡️, 🏦 vb.) kullanma. Rapor tamamen profesyonel metinden oluşmalıdır.
"""
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        report = response.content
        if isinstance(report, list):
            report = "".join([chunk.get("text", "") if isinstance(chunk, dict) else str(chunk) for chunk in report])
        elif not isinstance(report, str):
            report = str(report)
    except Exception as e:
        report = generate_fallback_report(state, data, status)
        
    return {"final_report": report}

def build_pipeline():
    workflow = StateGraph(AgentState)
    workflow.add_node("validation", data_validation_agent)
    workflow.add_node("graph_analysis", graph_analysis_agent)
    workflow.add_node("score_calculation", score_calculation_agent)
    workflow.add_node("gemini_explanation", gemini_explanation_agent)
    
    def validation_condition(state):
        if state['validation_status'] == "valid":
            return "graph_analysis"
        return "gemini_explanation"
        
    workflow.set_entry_point("validation")
    workflow.add_conditional_edges("validation", validation_condition)
    workflow.add_edge("graph_analysis", "score_calculation")
    workflow.add_edge("score_calculation", "gemini_explanation")
    workflow.add_edge("gemini_explanation", END)
    
    return workflow.compile()

def retrieve_kb_context(query: str, kb_path: str = "nexscore_kb.md") -> str:
    """
    Gelişmiş RAG: TF-IDF + anahtar kelime boost + top-3 chunk alma.
    Semantik benzerlik + kural tabanlı eşleşme hibrit yaklaşımı.
    """
    try:
        with open(kb_path, "r", encoding="utf-8") as f:
            kb_content = f.read()

        sections = kb_content.split("## ")
        chunks = []
        chunk_titles = []
        for sec in sections[1:]:
            lines = sec.strip().split("\n")
            title = lines[0].strip()
            chunk_titles.append(title.lower())
            chunks.append("## " + sec.strip())

        if not chunks:
            return kb_content

        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity

        vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),   # bigram desteği — "limit artır", "borç azalt" gibi
            min_df=1,
            analyzer='word'
        )
        documents = [query] + chunks
        tfidf_matrix = vectorizer.fit_transform(documents)
        similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:])[0]

        keyword_map = {
            "limit": ["limit kullanım", "kredi limiti artır"],
            "gecikme": ["ödeme gecikmesi", "gecikme süresi"],
            "borç": ["ekstre borcu azalt", "borç kapatma"],
            "freelancer": ["freelancer ve serbest"],
            "öğrenci": ["yeni mezun ve öğrenci"],
            "faiz": ["kredi başvurusu süreci"],
            "findeks": ["türkiye'de kredi"],
            "kkb": ["türkiye'de kredi"],
            "trend": ["harcama trendi"],
            "shap": ["açıklanabilir yapay zeka"],
            "graf": ["davranışsal topluluk"],
            "skor": ["kredi skoru nasıl hızlı"],
            "yükselt": ["kredi skoru nasıl hızlı"],
            "utilization": ["limit kullanım oranı"],
            "oran": ["limit kullanım oranı"],
        }
        query_lower = query.lower()
        boost = np.zeros(len(chunks))
        for kw, target_titles in keyword_map.items():
            if kw in query_lower:
                for i, title in enumerate(chunk_titles):
                    for t in target_titles:
                        if t in title:
                            boost[i] += 0.25

        final_scores = similarities + boost
        top_indices = final_scores.argsort()[::-1]

        retrieved = [chunks[i] for i in top_indices[:3] if final_scores[i] > 0.03]

        if not retrieved:
            retrieved = [chunks[top_indices[0]]]

        return "\n\n---\n\n".join(retrieved)

    except Exception as e:
        print(f"RAG Hatası: {e}")
        return ""

def run_scenario_simulation(user_data, current_score, shap_values, user_query):
    context = retrieve_kb_context(user_query)
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=GEMINI_API_KEY)

    bill  = user_data.get('BILL_AMT1', 0)
    limit = user_data.get('LIMIT_BAL', 1)
    util  = round((bill / max(limit, 1)) * 100, 1)
    trend = user_data.get('TREND_LABEL', 'Sabit')

    shap_summary = ""
    if shap_values:
        TR = {
            'LIMIT_BAL':'Kredi Limiti','AGE':'Yaş','PAY_0':'Son Gecikme',
            'CREDIT_UTILIZATION_RATIO':'Limit Kullanım Oranı',
            'PAYMENT_RATIO':'Ödeme Oranı','OUTSTANDING_DEBT':'Kalan Borç',
            'AVG_BILL_AMT':'Ortalama Ekstre','AVG_PAY_AMT':'Ortalama Ödeme',
            'BILL_AMT1':'Son Fatura','PAY_AMT1':'Son Ödeme',
        }
        sorted_shap = sorted(shap_values.items(), key=lambda x: abs(x[1]), reverse=True)[:3]
        shap_lines = []
        for k, v in sorted_shap:
            label = TR.get(k, k)
            etki  = "skoru düşürüyor" if v > 0 else "skoru koruyor/artırıyor"
            shap_lines.append(f"  - {label}: {etki} (etki: {v:+.3f})")
        shap_summary = "\n".join(shap_lines)

    prompt = f"""Sen NexScore platformunun bilgili, samimi ve yönlendirici yapay zeka finansal danışmanısın.
Kullanıcıyla arkadaş canlısı, senli benli bir tonda konuşuyorsun.

KULLANICI PROFİLİ:
- Kredi Limiti: {user_data['LIMIT_BAL']:,} ₺
- Yaş: {user_data['AGE']}
- Son Gecikme: {user_data['PAY_0']} ay
- Son Fatura: {bill:,} ₺  |  Son Ödeme: {user_data.get('PAY_AMT1',0):,} ₺
- Limit Kullanım Oranı: %{util}
- Harcama Trendi: {trend}
- Profil: {user_data.get('EDUCATION_LABEL','Belirtilmemiş')}
- Mevcut NexScore: {current_score:.0f} / 1000

EN ETKİLİ SHAP FAKTÖRLERİ (model neye bakıyor):
{shap_summary}

KULLANICI SORUSU: "{user_query}"

NexScore FİNANSAL BİLGİ BANKASI (RAG — bu kaynaktan cevap ver, uydurma):
{context}

YANIT KURALLARI:
1. Bilgi bankasındaki gerçek bilgilere dayan. Bilgi bankasında yoksa "Bu konuda kesin bilgim yok, ancak..." de.
2. Mümkünse somut bir skor tahmini ver ("bu adım skorunu yaklaşık X-Y puan artırabilir" gibi).
3. SHAP faktörlerini kullanarak kişiselleştir — kullanıcının zayıf noktasına özel konuş.
4. Tamamen Türkçe, samimi, senli benli.
5. Emoji veya özel karakter kullanma. Temiz metin olsun.
6. 3-4 paragrafı geçme, öz ve net ol.
"""
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        content = response.content
        if isinstance(content, list):
            content = "".join([chunk.get("text", "") if isinstance(chunk, dict) else str(chunk) for chunk in content])
        elif not isinstance(content, str):
            content = str(content)
        return content
    except Exception as e:
        sim_data = user_data.copy()
        query_lower = user_query.lower()
        
        import re
        numbers = [int(s) for s in re.findall(r'\b\d+\b', user_query)]
        target_val = numbers[0] if len(numbers) > 0 else None
        
        explanation = ""
        
        if "limit" in query_lower:
            if target_val is not None:
                sim_data['LIMIT_BAL'] = target_val
                explanation = f"Kredi limitini {target_val:,} ₺ olarak güncelledin.".replace(",", ".")
            else:
                sim_data['LIMIT_BAL'] = user_data['LIMIT_BAL'] * 1.5
                explanation = "Kredi limitini %50 oranında artırdın."
                
        elif "gecikme" in query_lower or "geciktir" in query_lower:
            if target_val is not None:
                sim_data['PAY_0'] = target_val
                explanation = f"Son ödeme gecikmeni {target_val} ay olarak güncelledin."
            else:
                sim_data['PAY_0'] = max(0, user_data['PAY_0'] - 1)
                explanation = "Son ödeme gecikmeni 1 ay azalttın."
                
        elif "sıfır" in query_lower or "kapat" in query_lower or "öde" in query_lower or "borç" in query_lower:
            if "gecikme" in query_lower or "gecikmem" in query_lower:
                sim_data['PAY_0'] = 0
                explanation = "Tüm gecikmiş ödemelerini sıfırladın."
            elif "borç" in query_lower or "ekstre" in query_lower or "fatura" in query_lower:
                sim_data['BILL_AMT1'] = 0
                sim_data['PAY_AMT1'] = 0
                explanation = "Tüm aylık ekstre borçlarını kapattın."
            elif target_val is not None:
                sim_data['PAY_AMT1'] = target_val
                explanation = f"Aylık ödeme tutarını {target_val:,} ₺ olarak güncelledin.".replace(",", ".")
            else:
                sim_data['PAY_AMT1'] = sim_data['BILL_AMT1']
                explanation = "Aylık fatura borcunun tamamını ödedin."
        else:
            explanation = "Finansal alışkanlıklarında genel bir simülasyon testi gerçekleştirdin."
            
        try:
            model = joblib.load("xgboost_model.pkl")
            
            features_dict = {
                'LIMIT_BAL': sim_data['LIMIT_BAL'],
                'SEX': sim_data.get('SEX', 2),
                'EDUCATION': sim_data.get('EDUCATION', 2),
                'MARRIAGE': sim_data.get('MARRIAGE', 1),
                'AGE': sim_data['AGE'],
                'PAY_0': sim_data['PAY_0'],
                'PAY_2': 0, 'PAY_3': 0, 'PAY_4': 0, 'PAY_5': 0, 'PAY_6': 0,
                'BILL_AMT1': sim_data['BILL_AMT1'],
                'BILL_AMT2': sim_data['BILL_AMT1'], 'BILL_AMT3': sim_data['BILL_AMT1'],
                'BILL_AMT4': sim_data['BILL_AMT1'], 'BILL_AMT5': sim_data['BILL_AMT1'], 'BILL_AMT6': sim_data['BILL_AMT1'],
                'PAY_AMT1': sim_data['PAY_AMT1'],
                'PAY_AMT2': sim_data['PAY_AMT1'], 'PAY_AMT3': sim_data['PAY_AMT1'],
                'PAY_AMT4': sim_data['PAY_AMT1'], 'PAY_AMT5': sim_data['PAY_AMT1'], 'PAY_AMT6': sim_data['PAY_AMT1']
            }
            
            df = pd.DataFrame([features_dict])
            
            pay_cols = ['PAY_0', 'PAY_2', 'PAY_3', 'PAY_4', 'PAY_5', 'PAY_6']
            bill_cols = ['BILL_AMT1', 'BILL_AMT2', 'BILL_AMT3', 'BILL_AMT4', 'BILL_AMT5', 'BILL_AMT6']
            pay_amt_cols = ['PAY_AMT1', 'PAY_AMT2', 'PAY_AMT3', 'PAY_AMT4', 'PAY_AMT5', 'PAY_AMT6']
            
            df['TOTAL_DELAY_MONTHS'] = df[pay_cols].sum(axis=1)
            df['MAX_DELAY'] = df[pay_cols].max(axis=1)
            df['AVG_BILL_AMT'] = df[bill_cols].mean(axis=1)
            df['AVG_PAY_AMT'] = df[pay_amt_cols].mean(axis=1)
            df['CREDIT_UTILIZATION_RATIO'] = df['AVG_BILL_AMT'] / (df['LIMIT_BAL'] + 1e-5)
            df['PAYMENT_RATIO'] = df['AVG_PAY_AMT'] / (df['AVG_BILL_AMT'] + 1e-5)
            df['PAYMENT_RATIO'] = df['PAYMENT_RATIO'].clip(0, 1.0)
            df['OUTSTANDING_DEBT'] = df['AVG_BILL_AMT'] - df['AVG_PAY_AMT']
            
            prob = model.predict_proba(df)[0][1]
            sim_score = int((1 - prob) * 1000)
        except Exception as ml_err:
            sim_score = current_score
            
        score_diff = sim_score - current_score
        direction = "yükselmektedir" if score_diff >= 0 else "düşmektedir"
        diff_text = f"+{score_diff}" if score_diff >= 0 else f"{score_diff}"
        
        response_text = f"""**Dinamik Simülasyon Analizi (NexScore ML Motoru):**

{explanation} Bu simülasyon sonrasında hesaplanan finansal durumun:

*   **Mevcut Kredi Skorun:** `{current_score:.0f} / 1000`
*   **Simüle Edilen Yeni Skorun:** `{sim_score} / 1000`
*   **Skor Değişimi:** `{diff_text} Puan` ({direction})

**Analitik Yorumum ve Yol Haritan:**
"""
        if score_diff > 40:
            response_text += f"\nHarika bir iyileşme! Bu adım risk seviyeni çok ciddi oranda düşürerek kredi skorunu tam **{score_diff} puan** artırmaktadır. Bankaların ve finansal kuruluşların gözünde kredi uygunluğun en üst seviyeye taşınacaktır."
        elif score_diff > 5:
            response_text += f"\nPozitif bir etki! Bu değişiklik kredi profilini iyileştirmekte ve skorunu **{score_diff} puan** yukarı taşımaktadır. Bu disiplinli alışkanlığı sürdürmen uzun vadeli kredibilite açısından kritik bir kazançtır."
        elif score_diff < -40:
            response_text += f"\nYUKSEK RISK: Bu değişiklik risk katsayını dramatik şekilde yükselterek kredi skorunu **{abs(score_diff)} puan birden düşürmektedir**. Özellikle limit aşımı veya gecikme artışı finansal güvenilirliğini zedeleyebilir."
        elif score_diff < 0:
            response_text += f"\nNegatif Etki: Bu adım borç veya risk yapını olumsuz etkileyerek skorunu **{abs(score_diff)} puan** aşağı çekmektedir. Kredi limit kullanımını bütçenle dengelemeye özen göstermelisin."
        else:
            response_text += "\nBu değişikliğin skor üzerindeki etkisi nötrdür. Ancak ödeme gecikmelerini sıfıra indirmek ve kredi limit kullanım oranını %40'ın altında tutmak, her zaman skorunu yükseltecek en güçlü iki faktördür."
            
        response_text += "\n\n*(Bilgilendirme: API erişim kısıtlaması nedeniyle bu analiz, NexScore yerel XGBoost ML simülasyon motoru tarafından gerçek zamanlı olarak hesaplanmıştır.)*"
        return response_text