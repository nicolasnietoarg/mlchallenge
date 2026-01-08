"""
MeLi Description Enricher - GenAI
App multi-vendedor con prompt personalizable y exportacion
"""
import os, sys, json, time, csv, io, requests
from datetime import datetime
from flask import Flask, render_template, request, jsonify, session, Response

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

app = Flask(__name__)
app.secret_key = os.urandom(24)
app.config['JSON_AS_ASCII'] = False

DEFAULT_PROMPT = """You are an e-commerce product description specialist.
Generate an enhanced description based ONLY on the given attributes. DO NOT invent specifications.

PRODUCT:
- Title: {title}
- Brand: {brand}
- Model: {model}
- Price: {price} {currency}
- Condition: {condition}
- Attributes: {attributes_text}

Return ONLY valid JSON (no markdown):
{"short_title": "max 60 chars", "one_liner": "one descriptive sentence", "bullets": ["feature 1", "feature 2"], "use_cases": ["use case 1"]}"""

def normalize_product(raw):
    attrs = {a.get("id", ""): a.get("value_name", "") for a in raw.get("attributes", [])}
    attrs_text = ", ".join([f"{k}: {v}" for k, v in attrs.items() if v][:10])
    return {
        "id": raw.get("id", ""),
        "title": raw.get("title", ""),
        "price": raw.get("price", 0),
        "currency": raw.get("currency_id", "ARS"),
        "condition": raw.get("condition", ""),
        "brand": attrs.get("BRAND", attrs.get("MARCA", "")),
        "model": attrs.get("MODEL", attrs.get("MODELO", "")),
        "attributes_text": attrs_text,
        "thumbnail": raw.get("thumbnail", ""),
    }

def generate_description(openai_key, product, prompt_template, model):
    import re
    from openai import OpenAI
    client = OpenAI(api_key=openai_key)
    # Usar $variable$ en vez de {variable} para evitar conflicto con JSON
    prompt = prompt_template.replace('$title$', str(product.get('title', '')))
    prompt = prompt.replace('$brand$', str(product.get('brand', '')))
    prompt = prompt.replace('$model$', str(product.get('model', '')))
    prompt = prompt.replace('$price$', str(product.get('price', '')))
    prompt = prompt.replace('$currency$', str(product.get('currency', '')))
    prompt = prompt.replace('$condition$', str(product.get('condition', '')))
    prompt = prompt.replace('$attributes_text$', str(product.get('attributes_text', '')))
    
    response = client.chat.completions.create(
        model=model,
        messages=[{'role': 'user', 'content': prompt}],
        temperature=0.3,
        response_format={"type": "json_object"}
    )
    raw_text = response.choices[0].message.content.strip()
    return json.loads(raw_text), response.usage.total_tokens

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/docs')
def docs():
    return render_template('docs.html')

@app.route('/api/exchange_code', methods=['POST'])
def exchange_code():
    data = request.json
    token_data = {
        "grant_type": "authorization_code",
        "client_id": data.get('app_id'),
        "client_secret": data.get('client_secret'),
        "code": data.get('code'),
        "redirect_uri": data.get('redirect_uri')
    }
    r = requests.post("https://api.mercadolibre.com/oauth/token", data=token_data)
    if r.status_code == 200:
        tokens = r.json()
        session['access_token'] = tokens["access_token"]
        session['refresh_token'] = tokens.get("refresh_token", "")
        session['app_id'] = data.get('app_id')
        session['client_secret'] = data.get('client_secret')
        headers = {"Authorization": f"Bearer {tokens['access_token']}"}
        me = requests.get("https://api.mercadolibre.com/users/me", headers=headers)
        if me.status_code == 200:
            user = me.json()
            session['user_id'] = user['id']
            return jsonify({"success": True, "nickname": user.get("nickname"), "user_id": user['id']})
    return jsonify({"success": False, "error": r.text[:200]})

@app.route('/api/preview', methods=['POST'])
def preview_products():
    access_token = session.get('access_token')
    if not access_token:
        return jsonify({"success": False, "error": "No conectado"})
    headers = {"Authorization": f"Bearer {access_token}"}
    user_id = session.get('user_id')
    max_items = request.json.get('max_items', 10)
    url = f"https://api.mercadolibre.com/users/{user_id}/items/search"
    r = requests.get(url, headers=headers, params={"limit": max_items})
    if r.status_code != 200:
        return jsonify({"success": False, "error": "Error obteniendo productos"})
    item_ids = r.json().get("results", [])
    products = []
    for item_id in item_ids:
        detail = requests.get(f"https://api.mercadolibre.com/items/{item_id}", headers=headers)
        if detail.status_code == 200:
            products.append(normalize_product(detail.json()))
        time.sleep(0.1)
    return jsonify({"success": True, "products": products})

@app.route('/api/enrich', methods=['POST'])
def enrich():
    try:
        data = request.json
        openai_key = data.get('openai_key')
        max_items = data.get('max_items', 5)
        prompt_template = data.get('prompt', DEFAULT_PROMPT)
        model = data.get('model', 'gpt-4o-mini')
        
        access_token = session.get('access_token')
        if not access_token:
            return jsonify({"success": False, "error": "No conectado a MercadoLibre"})
        
        headers = {"Authorization": f"Bearer {access_token}"}
        user_id = session.get('user_id')
        
        # Refresh si expiro
        me = requests.get("https://api.mercadolibre.com/users/me", headers=headers)
        if me.status_code == 401:
            refresh_data = {
                "grant_type": "refresh_token",
                "client_id": session.get('app_id'),
                "client_secret": session.get('client_secret'),
                "refresh_token": session.get('refresh_token')
            }
            r = requests.post("https://api.mercadolibre.com/oauth/token", data=refresh_data)
            if r.status_code == 200:
                tokens = r.json()
                session['access_token'] = tokens["access_token"]
                access_token = tokens["access_token"]
                headers = {"Authorization": f"Bearer {access_token}"}
            else:
                return jsonify({"success": False, "error": "Token expirado"})
        
        url = f"https://api.mercadolibre.com/users/{user_id}/items/search"
        r = requests.get(url, headers=headers, params={"limit": max_items})
        item_ids = r.json().get("results", [])
        
        if not item_ids:
            return jsonify({"success": False, "error": "No hay productos"})
        
        products = []
        for item_id in item_ids:
            detail = requests.get(f"https://api.mercadolibre.com/items/{item_id}", headers=headers)
            if detail.status_code == 200:
                products.append(detail.json())
            time.sleep(0.1)
        
        normalized = [normalize_product(p) for p in products]
        results = []
        
        for product in normalized:
            try:
                start = time.time()
                enhanced, tokens = generate_description(openai_key, product, prompt_template, model)
                latency = time.time() - start
                results.append({
                    "item_id": product["id"],
                    "original_title": product["title"],
                    "thumbnail": product.get("thumbnail", ""),
                    "price": product.get("price", 0),
                    "enhanced": enhanced,
                    "latency_seconds": round(latency, 2),
                    "tokens": tokens,
                    "status": "success",
                })
            except Exception as e:
                results.append({
                    "item_id": product["id"],
                    "original_title": product.get("title", ""),
                    "status": "error",
                    "error": str(e)[:100],
                })
            time.sleep(0.3)
        
        return jsonify({"success": True, "results": results, "metadata": {"model": model, "generated_at": datetime.now().isoformat()}})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/export_csv', methods=['POST'])
def export_csv():
    data = request.json.get('results', [])
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['item_id', 'original_title', 'short_title', 'one_liner', 'bullets', 'use_cases', 'price', 'latency'])
    for r in data:
        if r.get('status') == 'success':
            e = r.get('enhanced', {})
            writer.writerow([r.get('item_id'), r.get('original_title'), e.get('short_title', ''), e.get('one_liner', ''),
                ' | '.join(e.get('bullets', [])), ' | '.join(e.get('use_cases', [])), r.get('price', ''), r.get('latency_seconds', '')])
    output.seek(0)
    return Response(output.getvalue(), mimetype='text/csv', headers={'Content-Disposition': 'attachment; filename=productos.csv'})

if __name__ == '__main__':
    print("="*50)
    print("Data & AI Services - Meli Challenge - Nicolas Nieto")
    print("Abri http://localhost:5000")
    print("="*50)
    app.run(debug=True, port=5000)
