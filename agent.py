import streamlit as st
import pickle
import requests

# loading ML Model
@st.cache_resource
def load_files():
    with open('model.pkl', 'rb') as model_file:
        model = pickle.load(model_file)
    with open('vectorizer.pkl', 'rb') as vocab_file:
        vectorizer = pickle.load(vocab_file)
    return model, vectorizer

model, vectorizer = load_files()

url = "https://aicafe.hcl.com/AICafeService/api/v1/subscription/openai/deployments/gpt-4.1/chat/completions?api-version=2024-12-01-preview"

headers = {
    "Content-Type": "application/json",
    "api-key": "08c1951e-09bb-4cb7-9224-c6c8d21446fe"
}

# domain check using API
def check_domain_api(domain):

    prompt = f"""
    Classify this domain as either 'Phishing' or 'Genuine'.
    Respond with ONLY one word. You can Search in the web the domains and generate the output as accurately as possible.

    Domain: {domain}
    """

    data = {
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 5
    }

    try:
        response = requests.post(url, headers=headers, json=data)
        result = response.json()

        answer = result["choices"][0]["message"]["content"].strip().lower()
        print(answer)
        # Normalize output
        if "phish" in answer:
            return "phishing"
        else:
            return "genuine"

    except Exception as e:
        return "error"



st.title("📧 Email Phishing Detector")


# domain check

st.subheader("🌐 Step 1: Check Domain (AI)")

domain_input = st.text_input("Enter Email / Domain")

if st.button("Check Domain"):

    if domain_input.strip() == "":
        st.warning("Please enter domain")

    else:
        clean_domain = domain_input.strip()

        if "@" in clean_domain:
            clean_domain =  clean_domain.split("@")[-1]


        with st.spinner("Checking domain using AI..."):
            result = check_domain_api(clean_domain)

        st.write(f"🌐 Domain: {clean_domain}")

        if result == "phishing":
            st.error("❌ Phishing Domain")

        elif result == "genuine":
            st.success("✅ Genuine Domain")

        else:
            st.warning("⚠️ Could not verify domain (API issue)")


# email check

st.subheader("🧠 Step 2: Check Email Content")

email_text = st.text_area("Paste Email Content", height=200)

if st.button("Check Email"):

    if email_text.strip() == "":
        st.warning("Please enter email content")

    else:
        transformed = vectorizer.transform([email_text])

        prediction = model.predict(transformed)[0]
        prob = model.predict_proba(transformed)[0][1]

        phishing_prob = prob
        genuine_prob = 1 - prob

        if prediction == 1:
            st.error("❌ Phishing Email")
        else:
            st.success("✅ Genuine Email")

        st.subheader("📊 Confidence Scores")
        st.write(f"✅ Genuine: {genuine_prob * 100:.2f}%")
        st.write(f"❌ Phishing: {phishing_prob * 100:.2f}%")

