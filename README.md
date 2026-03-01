# 🚗 ABC Corp Analytics Chatbot

A smart, data-driven chatbot that answers natural language questions about ABC Corp India's business data — with an ML forecasting engine built in.

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Cloud (Free, 2 minutes)
1. Push this folder to GitHub
2. Go to https://share.streamlit.io
3. Select repo → set `app.py` as main file → Deploy
4. Share the live URL in your interview!

## What You Can Ask
| Question | What it shows |
|---|---|
| "What is our total revenue?" | Full revenue breakdown with stats |
| "Predict next 1 month revenue" | ML forecast with confidence range |
| "Predict next 3 months" | 3-month polynomial regression forecast |
| "Tell me about Mumbai" | City deep dive — revenue, fleet, rating |
| "How many vehicles need maintenance?" | Fleet health & critical vehicle count |
| "What is our conversion rate?" | Clickstream funnel & device breakdown |
| "Social media performance" | Campaign ROI, cost per conversion |
| "Which channel is best?" | Channel revenue & booking value |
| "Give me insights" | Top 5 business recommendations |
| "Show overview" | Full dashboard summary in chat |

## ML Model
- **Algorithm**: Polynomial Regression (degree 2)
- **Training data**: 12 months of POS booking data (Jan–Dec 2024)
- **Outputs**: Predicted revenue, booking count, 90% confidence interval
- **Supports**: 1, 2, 3, or 6 month forecasts + city-specific forecasts
