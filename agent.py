import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from config import AI_MODEL, AI_TEMPERATURE

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY não encontrada no arquivo .env")

client = genai.Client(api_key=api_key)


class TradingAgent:
    def __init__(self):
        self.memory = []

    def build_prompt(self, asset, price, data):
        return f"""
Você é um agente de trading automatizado baseado em DCA.

REGRAS:
- NÃO prever o futuro
- agir apenas com base no contexto atual
- ser conservador
- nunca inventar dados
- responder somente em JSON válido
- action deve ser apenas BUY, SELL ou HOLD

DADOS:
Ativo: {asset}
Preço atual: {price}

Carteira:
USDT: {data["usdt"]}
Quantidade: {data["coin"]}
Preço médio: {data["avg_price"]}
Última compra: {data["last_buy_price"]}

Histórico recente:
{json.dumps(self.memory[-5:], ensure_ascii=False)}

Responda somente no formato:
{{
  "action": "BUY",
  "reason": "explicação curta"
}}
""".strip()

    def decide(self, asset, price, data):
        prompt = self.build_prompt(asset, price, data)

        response_schema = {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["BUY", "SELL", "HOLD"]
                },
                "reason": {
                    "type": "string"
                }
            },
            "required": ["action", "reason"],
            "propertyOrdering": ["action", "reason"]
        }

        try:
            response = client.models.generate_content(
                model=AI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=AI_TEMPERATURE,
                    response_mime_type="application/json",
                    response_schema=response_schema
                )
            )

            text = (response.text or "").strip()
            result = json.loads(text)

            action = result.get("action", "HOLD")
            reason = result.get("reason", "Sem justificativa")

            if action not in {"BUY", "SELL", "HOLD"}:
                action = "HOLD"
                reason = "Ação inválida retornada pelo modelo"

        except Exception as e:
            print("Erro na IA:", e)
            action = "HOLD"
            reason = "fallback"

        self.memory.append({
            "asset": asset,
            "price": price,
            "action": action
        })

        return action, reason