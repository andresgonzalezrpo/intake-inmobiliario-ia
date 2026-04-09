import json
import streamlit as st
from pydantic import ValidationError

from claude_client import call_claude
from models import IntakeParsedProperty, IntakeParsedBuyerRequest
from prompts import get_property_prompt, get_buyer_prompt

st.set_page_config(page_title="Intake Inmobiliario IA", page_icon="🏠", layout="wide")

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("⚙️ Configuración")
    api_key = st.text_input("Anthropic API Key", type="password", placeholder="sk-ant-...")
    mode = st.radio("Tipo de intake", ["Propiedad en venta", "Solicitud de comprador"])
    if st.button("Limpiar resultado"):
        st.session_state.pop("result", None)
        st.session_state.pop("error", None)
        st.rerun()

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
st.title("🏠 Intake Inmobiliario con IA")
st.caption("Pega el texto libre (chat de WhatsApp, descripción, etc.) y extrae los datos estructurados.")

user_text = st.text_area(
    "Texto de entrada",
    height=200,
    placeholder="Ej: Vendo apto en El Poblado, 3 hab, 2 baños, piso 4, 72m², estrato 5, precio 450 millones, admin 300mil...",
)

run = st.button("Procesar", type="primary", disabled=not api_key or not user_text)

if run:
    with st.spinner("Consultando a Claude Haiku..."):
        try:
            system_prompt = get_property_prompt() if mode == "Propiedad en venta" else get_buyer_prompt()
            raw = call_claude(system_prompt, user_text, api_key)

            if mode == "Propiedad en venta":
                parsed = IntakeParsedProperty(**raw["parsed_data"], raw_payload=user_text)
            else:
                parsed = IntakeParsedBuyerRequest(**raw["parsed_data"], raw_payload=user_text)

            st.session_state["result"] = {
                "parsed_data": parsed.model_dump(exclude={"raw_payload"}),
                "warnings": raw.get("warnings", []),
                "raw_payload": user_text,
            }
            st.session_state.pop("error", None)

        except ValidationError as e:
            st.session_state["error"] = f"Error de validación Pydantic:\n{e}"
        except json.JSONDecodeError as e:
            st.session_state["error"] = f"Claude no devolvió JSON válido:\n{e}"
        except Exception as e:
            st.session_state["error"] = f"Error inesperado:\n{e}"

# ---------------------------------------------------------------------------
# Resultado
# ---------------------------------------------------------------------------
if "error" in st.session_state:
    st.error(st.session_state["error"])

if "result" in st.session_state:
    result = st.session_state["result"]
    st.divider()

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Datos extraídos")
        rows = [
            {"Campo": k, "Valor": json.dumps(v, ensure_ascii=False) if v is not None else "null"}
            for k, v in result["parsed_data"].items()
        ]
        st.table(rows)

    with col2:
        st.subheader("Warnings")
        warnings = result["warnings"]
        if warnings:
            for w in warnings:
                st.warning(w)
        else:
            st.success("Sin warnings")

    st.divider()
    with st.expander("Ver JSON completo"):
        output = {
            "parsed_data": result["parsed_data"],
            "warnings": result["warnings"],
        }
        st.code(json.dumps(output, ensure_ascii=False, indent=2), language="json")

    if mode == "Solicitud de comprador":
        st.divider()
        st.subheader("JSON listo para Swagger")
        st.caption("POST /api/v1/buyer-requests — completa `customer_id` antes de enviar.")
        pd = result["parsed_data"]
        swagger_body = {
            "customer_id": None,
            "status_buyer_request_id": 1,
            "budget": pd.get("budget"),
            "min_bedrooms": pd.get("min_bedrooms"),
            "min_bathrooms": pd.get("min_bathrooms"),
            "min_parking_spaces": pd.get("min_parking_spaces"),
            "storage_room": pd.get("storage_room"),
            "has_elevator": pd.get("has_elevator"),
            "own_resources_amount": pd.get("own_resources_amount"),
            "payment_method_id": pd.get("payment_method_id"),
            "property_type_ids": pd.get("property_type_ids") or [],
            "neighborhood_ids": pd.get("neighborhood_ids") or [],
            "comuna_ids": pd.get("comuna_ids") or [],
            "city_ids": pd.get("city_ids") or [],
            "raw_payload": result["raw_payload"],
        }
        st.code(json.dumps(swagger_body, ensure_ascii=False, indent=2), language="json")

    if mode == "Propiedad en venta":
        st.divider()
        st.subheader("JSON listo para Swagger")
        st.caption("POST /api/v1/properties — completa `customer_id` antes de enviar.")
        pd = result["parsed_data"]
        swagger_body = {
            "customer_id": None,
            "status_property_id": 1,
            "neighborhood_id": pd.get("neighborhood_id"),
            "property_type_id": pd.get("property_type_id"),
            "price": pd.get("price"),
            "built_area": pd.get("built_area"),
            "bedrooms": pd.get("bedrooms"),
            "bathrooms": pd.get("bathrooms"),
            "parking_spaces": pd.get("parking_spaces"),
            "floor_level": pd.get("floor_level"),
            "built_year": pd.get("built_year"),
            "estrato": pd.get("estrato"),
            "storage_room": pd.get("storage_room"),
            "has_elevator": pd.get("has_elevator"),
            "hoa_fee": pd.get("hoa_fee"),
            "property_tax": pd.get("property_tax"),
            "link": pd.get("link"),
            "commission_rate": pd.get("commission_rate"),
            "payment_method_id": pd.get("payment_method_id"),
            "raw_payload": result["raw_payload"],
        }
        st.code(json.dumps(swagger_body, ensure_ascii=False, indent=2), language="json")
