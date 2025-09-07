# Market Pulse — Rural Market Stall Rent Predictor (MVP)

This is a **copy–paste runnable** demo that trains a tiny regression model on **synthetic data** and serves a `/predict` API. Frontend can be generated with **Lovable** and wired via a single POST request.

## Prerequisites
- Python 3.9+
- VS Code (optional but recommended)
- (Optional) VS Code extensions: *Python*, *REST Client*

## 1) Clone / unzip & open in VS Code
- Unzip this folder or clone your repo
- Open the folder in VS Code

## 2) Create virtual env & install deps
```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 3) Train the model on synthetic data
```bash
python train.py
```
This creates `model.joblib` in the project root.

> **Note**: The training script uses `markets.json` (already included) which has **100 markets** including detailed **Chennai** localities and realistic seasonality.

## 4) Run the API
```bash
uvicorn app:app --reload --port 8000
```
Visit:
- Health: http://127.0.0.1:8000/health
- Docs:   http://127.0.0.1:8000/docs

## 5) Try a prediction (VS Code REST Client or curl)
Open `sample_client.http` and click **Send Request** on the POST call, or run:
```bash
curl -X POST http://127.0.0.1:8000/predict   -H "Content-Type: application/json"   -d '{"market_id":"CHENNAI_T_NAGAR","sqft":150,"floor":0,"corner":1,"month":10}'
```

---

## Lovable Prompt (copy this into Lovable)
> **Title / project brief**: *Market Pulse — Rural Stall Rent Predictor*
>
> **Design requirements**:
> - Minimal, clean landing page with a **Hero** section:
>   - Big headline: “Market Pulse”
>   - Subtext: “Predict your public market stall rent in seconds.”
>   - CTA button: **Get Started**
>   - Light illustration of a marketplace (optional)
> - On **Get Started**, navigate to a **Predict** page with a centered card containing a form:
>   - **Fields**:
>     - Market (select): populate with a few example options (e.g., “Chennai – T Nagar Street Market”, “Chengam Agri Traders Yard”, “Tiruvannamalai Town Market”).
>     - Square Feet (number input)
>     - Floor (select 0/1/2 where 0 = Ground)
>     - Corner Stall (toggle/checkbox)
>     - Month (select 1–12)
>   - **Submit** button: “Get Prediction”
> - After submit, call the backend: `POST https://<API_URL>/predict` with JSON body
> - Show a **Result card** below the form:
>   - “Predicted Monthly Rent: ₹{predicted_rent}”
>   - Small tag: “Method: {model|heuristic}”
> - Add loading states and basic form validation.
> - Responsive, mobile-friendly.
> - Color palette: green accents on white background, clean typography.
>
> **Implementation notes**:
> - Use fetch with `Content-Type: application/json`.
> - Convert numeric inputs with `Number(...)`.
> - `corner` should be 1 (true) or 0 (false).
> - API payload example:
>   ```json
>   {
>     "market_id": "CHENNAI_T_NAGAR",
>     "sqft": 150,
>     "floor": 0,
>     "corner": 1,
>     "month": 10
>   }
>   ```
> - Expected response example:
>   ```json
>   {
>     "predicted_rent": 74200,
>     "currency": "INR",
>     "method": "model"
>   }
>   ```

### Frontend wiring snippet
Use this in your React/Lovable project (update `API_URL`):

```js
export async function fetchPrediction(form) {
  const API_URL = "http://127.0.0.1:8000"; // change to your deployed API
  const payload = {
    market_id: form.market_id,           // e.g., "CHENNAI_T_NAGAR"
    sqft: Number(form.sqft),
    floor: Number(form.floor),
    corner: form.corner ? 1 : 0,
    month: Number(form.month)
  };
  const res = await fetch(`${API_URL}/predict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error("Prediction failed");
  return await res.json();
}
```

---

## Example: end-to-end flow

**User input on Predict page**
- Market: *Chennai – T Nagar Street Market* (`market_id = CHENNAI_T_NAGAR`)
- Square Feet: `150`
- Floor: `0` (Ground)
- Corner Stall: `Yes` (1)
- Month: `10` (October, high season)

**Request body**
```json
{
  "market_id": "CHENNAI_T_NAGAR",
  "sqft": 150,
  "floor": 0,
  "corner": 1,
  "month": 10
}
```

**Backend logic**
- If `model.joblib` exists: preprocess + run linear regression to get rent.
- Else: fallback heuristic = (base_rate × sqft × floor factor × corner factor × seasonality).

**Response**
```json
{
  "predicted_rent": 74000,
  "currency": "INR",
  "method": "model"
}
```
*(Value will vary; shown for illustration.)*

---

## Deploying quickly
- **Backend**: Render/Railway/Fly.io — start command: `uvicorn app:app --host 0.0.0.0 --port 8000`
- **Frontend**: Vercel/Netlify — set `API_URL` env to the deployed backend URL.

## Optional enhancements
- Log requests to SQLite
- Add authentication for admin edits of base rates
- Swap LinearRegression for RandomForestRegressor for a bit more robustness

---

Happy shipping! 🚀
