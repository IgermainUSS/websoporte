"""
generar-manuales.py  —  IMOBI · Generador de Manuales Admin + CRM
==================================================================
Genera DOS manuales separados en una sola ejecución:

  · manual-admin.md  →  Panel de administración (admin.imobi.cl)
  · manual-crm.md    →  CRM de ventas         (crm.imobi.cl)

Características:
  · Login automático en ambos sistemas (mismas credenciales)
  · Screenshots limpios con espera de red estable
  · Full-page para páginas con contenido largo
  · Manejo de errores por sección (si una falla, continúa)
  · Contenido de los archivos MD integrado en cada capítulo del CRM
  · Descripciones opcionales con IA (Claude) si hay ANTHROPIC_API_KEY
  · Log de errores al finalizar

Variables de entorno:
  IMOBI_EMAIL       — correo de acceso (ambos sistemas)
  IMOBI_PASSWORD    — contraseña
  ANTHROPIC_API_KEY — opcional, para descripciones generadas por IA

Requisitos:
  pip install playwright anthropic
  playwright install chromium
"""

import os
import asyncio
import base64
import time
from pathlib import Path
from playwright.async_api import async_playwright, TimeoutError as PWTimeout

# ── Intento de importar Anthropic ────────────────────────────────────────────
try:
    import anthropic as _anthropic
    _anthropic_available = True
except ImportError:
    _anthropic_available = False

# ── Configuración ────────────────────────────────────────────────────────────
ADMIN_URL  = "https://admin.imobi.cl"
CRM_URL    = "https://crm.imobi.cl"

ADMIN_SHOTS_DIR = Path("screenshots/admin")
CRM_SHOTS_DIR   = Path("screenshots/crm")
ADMIN_MANUAL    = Path("manual-admin.md")
CRM_MANUAL      = Path("manual-crm.md")
LOG_PATH        = Path("manual-errors.log")

EMAIL    = os.getenv("IMOBI_EMAIL", "")
PASSWORD = os.getenv("IMOBI_PASSWORD", "")

ANTHROPIC_API_KEY  = os.getenv("ANTHROPIC_API_KEY", "")
USE_AI = bool(ANTHROPIC_API_KEY) and _anthropic_available

ADMIN_SHOTS_DIR.mkdir(parents=True, exist_ok=True)
CRM_SHOTS_DIR.mkdir(parents=True, exist_ok=True)

errors:   list[str] = []
captured: list[str] = []

ai_client = None
if USE_AI:
    ai_client = _anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


# ══════════════════════════════════════════════════════════════════════════════
# UTILIDADES COMUNES
# ══════════════════════════════════════════════════════════════════════════════

async def wait_stable(page, timeout_ms: int = 8000):
    try:
        await page.wait_for_load_state("networkidle", timeout=timeout_ms)
    except PWTimeout:
        pass
    await page.wait_for_timeout(400)


async def shot(page, shots_dir: Path, filename: str,
               full_page: bool = False, scroll_pause: int = 500) -> str | None:
    filepath = shots_dir / filename
    try:
        await wait_stable(page)
        if full_page:
            await page.evaluate("""async () => {
                await new Promise(resolve => {
                    let total = 0;
                    const step = 300;
                    const timer = setInterval(() => {
                        window.scrollBy(0, step);
                        total += step;
                        if (total >= document.body.scrollHeight) {
                            clearInterval(timer);
                            window.scrollTo(0, 0);
                            resolve();
                        }
                    }, 120);
                });
            }""")
            await page.wait_for_timeout(scroll_pause)
        await page.screenshot(path=str(filepath), full_page=full_page)
        captured.append(filename)
        print(f"  ✓ {filename}")
        return str(filepath)
    except Exception as e:
        msg = f"  ✗ {filename}: {e}"
        print(msg)
        errors.append(msg)
        return None


async def shot_scroll(page, shots_dir: Path, filename: str, scroll_y: int = 350):
    await page.evaluate(f"window.scrollBy(0, {scroll_y})")
    return await shot(page, shots_dir, filename)


def ai_describe(filepath: str, section_name: str, system: str = "Admin") -> str:
    if not ai_client or not filepath or not os.path.exists(filepath):
        return ""
    try:
        with open(filepath, "rb") as f:
            img_b64 = base64.standard_b64encode(f.read()).decode()
        msg = ai_client.messages.create(
            model="claude-opus-4-5",
            max_tokens=350,
            messages=[{
                "role": "user",
                "content": [
                    {"type": "image", "source": {"type": "base64",
                     "media_type": "image/png", "data": img_b64}},
                    {"type": "text", "text": (
                        f"Eres redactor técnico de manuales de usuario. "
                        f"La imagen muestra la sección '{section_name}' del sistema "
                        f"IMOBI {system}. "
                        f"Describe en 2-3 oraciones qué ve el usuario y para qué sirve, "
                        f"en español, tono claro y orientado al usuario final. "
                        f"No menciones que es una captura de pantalla."
                    )}
                ]
            }]
        )
        return msg.content[0].text.strip()
    except Exception as e:
        print(f"    (IA no disponible: {e})")
        return ""


def img(alt: str, filepath: str) -> str:
    return f"![{alt}]({filepath})"


# ══════════════════════════════════════════════════════════════════════════════
# LOGIN
# ══════════════════════════════════════════════════════════════════════════════

async def do_login(page, base_url: str, system_name: str) -> bool:
    print(f"\n  → Accediendo a {system_name}...")
    await page.goto(f"{base_url}/dashboard", wait_until="domcontentloaded")
    await page.wait_for_timeout(1500)

    if "login" not in page.url.lower() and base_url.split("//")[1].split("/")[0] in page.url:
        print(f"  → Sesión activa en {system_name}.")
        return True

    if EMAIL and PASSWORD:
        print(f"  → Login automático en {system_name}...")
        try:
            await page.fill('input[type="email"]',    EMAIL,    timeout=6000)
            await page.fill('input[type="password"]', PASSWORD, timeout=6000)
            await page.keyboard.press("Enter")
            await page.wait_for_timeout(3000)
            await wait_stable(page)
            if "login" not in page.url.lower():
                print(f"  → Login exitoso en {system_name}.")
                return True
        except Exception as e:
            print(f"  → Login automático falló ({e}). Intenta manualmente.")

    print(f"\n  Inicia sesión manualmente en {system_name} y presiona ENTER aquí...")
    input()
    return True


# ══════════════════════════════════════════════════════════════════════════════
# CAPTURAS — ADMIN
# ══════════════════════════════════════════════════════════════════════════════

ADMIN_SECTIONS = [
    {
        "name": "Dashboard",
        "url":  "/dashboard",
        "shots": [
            {"file": "dashboard-main.png",   "full_page": False},
            {"file": "dashboard-sidebar.png","full_page": False, "pre": "sidebar_open"},
        ]
    },
    {"name": "Proyectos - Listado",   "url": "/projects",         "shots": [{"file": "projects-list.png",          "full_page": True}]},
    {"name": "Proyectos - Edición 1", "url": "/projects/edit/112","shots": [
        {"file": "project-edit-step1.png",  "full_page": False},
        {"file": "project-edit-step1b.png", "scroll": 350},
    ], "post": "click_continuar"},
    {"name": "Proyectos - Multimedia","url": None,                 "shots": [{"file": "project-edit-multimedia.png","full_page": True}]},
    {"name": "Inventario - Unidades", "url": "/inventory/units",   "shots": [{"file": "inventory-units.png",         "full_page": True}]},
    {"name": "Inventario - Estacion.","url": "/inventory/parks",   "shots": [{"file": "inventory-parking.png",       "full_page": True}]},
    {"name": "Inventario - Bodegas",  "url": "/inventory/storages","shots": [{"file": "inventory-bodegas.png",        "full_page": True}]},
    {"name": "Equipos - Usuarios",    "url": "/teams/users",       "shots": [{"file": "teams-users.png",              "full_page": True}]},
    {"name": "Equipos - Roles",       "url": "/teams/roles-permissions","shots": [{"file": "teams-roles.png",         "full_page": True}]},
    {"name": "Campañas",              "url": "/campaigns",         "shots": [{"file": "campaigns.png",                "full_page": True}]},
    {"name": "Config - Información",        "url": "/settings/information",    "shots": [{"file": "settings-info.png",         "full_page": True}]},
    {"name": "Config - Tipo Actividad",     "url": "/settings/activity-type",  "shots": [{"file": "settings-activity.png",     "full_page": True}]},
    {"name": "Config - Etapas de Venta",    "url": "/settings/sale-stages",    "shots": [{"file": "settings-sale-stages.png",  "full_page": True}]},
    {"name": "Config - Estados de Venta",   "url": "/settings/sale-states",    "shots": [{"file": "settings-sale-states.png",  "full_page": True}]},
    {"name": "Config - Nivel de Interés",   "url": "/settings/interest-level", "shots": [{"file": "settings-interest.png",     "full_page": True}]},
    {"name": "Config - Motivos de Cierre",  "url": "/settings/sale-reason",    "shots": [{"file": "settings-reasons.png",      "full_page": True}]},
    {"name": "Config - Alertas",            "url": "/settings/alerts",         "shots": [{"file": "settings-alerts.png",       "full_page": True}]},
    {"name": "Config - Mercado Libre",      "url": "/settings/mercadolibre",   "shots": [{"file": "settings-mercadolibre.png", "full_page": True}]},
    {"name": "Config - Facebook Leads",     "url": "/settings/facebook-leads", "shots": [{"file": "settings-facebook.png",     "full_page": True}]},
    {"name": "Config - Leveling WhatsApp",  "url": "/settings/leveling",       "shots": [{"file": "settings-leveling.png",     "full_page": True}]},
    {"name": "Config - AirCall",            "url": "/settings/aircall",        "shots": [{"file": "settings-aircall.png",      "full_page": True}]},
    {"name": "Config - Datos de Cliente",   "url": "/settings/client-data",    "shots": [{"file": "settings-client-data.png",  "full_page": True}]},
]

ADMIN_FALLBACK_DESCS = {
    "dashboard-main.png":           "Vista general del dashboard con métricas clave del mes: cotizaciones, reservas y promesas, con indicadores de variación respecto al período anterior.",
    "dashboard-sidebar.png":        "Barra lateral expandida con acceso a todos los módulos del sistema.",
    "projects-list.png":            "Listado completo de proyectos inmobiliarios con estado y acciones rápidas.",
    "project-edit-step1.png":       "Formulario de edición de proyecto — Paso 1: información general del proyecto.",
    "project-edit-step1b.png":      "Continuación del Paso 1 con más campos del formulario al hacer scroll.",
    "project-edit-multimedia.png":  "Gestión de imágenes y archivos multimedia del proyecto.",
    "inventory-units.png":          "Listado de unidades con estado comercial: Disponible, Reservado, Promesado, Escriturado.",
    "inventory-parking.png":        "Gestión de estacionamientos asociados a los proyectos.",
    "inventory-bodegas.png":        "Gestión de bodegas disponibles en los proyectos.",
    "teams-users.png":              "Administración de usuarios del equipo con roles y estado.",
    "teams-roles.png":              "Configuración de roles y permisos por perfil de usuario.",
    "campaigns.png":                "Gestión de campañas de marketing vinculadas a los proyectos.",
    "settings-info.png":            "Información general de la organización: nombre, logo y datos de contacto.",
    "settings-activity.png":        "Tipos de actividad disponibles para registrar en el CRM.",
    "settings-sale-stages.png":     "Etapas del proceso de venta por las que avanza un lead.",
    "settings-sale-states.png":     "Estados comerciales posibles para un lead durante el proceso de venta.",
    "settings-interest.png":        "Niveles de interés asignables a cada lead para priorizar la gestión.",
    "settings-reasons.png":         "Motivos de cierre de un lead para análisis de oportunidades perdidas.",
    "settings-alerts.png":          "Alertas automáticas que se envían al cambiar el estado de un lead.",
    "settings-mercadolibre.png":    "Integración con MercadoLibre para sincronizar publicaciones.",
    "settings-facebook.png":        "Integración con Facebook Leads para recibir formularios de Meta Ads.",
    "settings-leveling.png":        "Integración con Leveling para gestión de WhatsApp Business.",
    "settings-aircall.png":         "Integración con AirCall para llamadas salientes desde IMOBI.",
    "settings-client-data.png":     "Configuración del identificador único de clientes y campos de edición rápida.",
}


async def capture_admin(page) -> dict:
    ai_descs = {}
    for section in ADMIN_SECTIONS:
        name = section["name"]
        url  = section.get("url")
        print(f"\n── {name}")
        try:
            if url:
                await page.goto(f"{ADMIN_URL}{url}", wait_until="domcontentloaded")
                await wait_stable(page)

            for s in section["shots"]:
                filename  = s["file"]
                full_page = s.get("full_page", False)
                scroll_y  = s.get("scroll")
                pre       = s.get("pre")

                if pre == "sidebar_open":
                    try:
                        await page.locator("button").first.click()
                        await page.wait_for_timeout(500)
                    except Exception:
                        pass

                if scroll_y:
                    fp = await shot_scroll(page, ADMIN_SHOTS_DIR, filename, scroll_y)
                else:
                    fp = await shot(page, ADMIN_SHOTS_DIR, filename, full_page)

                if fp and USE_AI:
                    print(f"    → Descripción IA...")
                    desc = ai_describe(fp, name, "Admin")
                    if desc:
                        ai_descs[filename] = desc

            if section.get("post") == "click_continuar":
                try:
                    await page.locator("button:has-text('Continuar')").click(timeout=6000)
                    await wait_stable(page)
                    await page.evaluate("window.scrollTo(0, 0)")
                except Exception:
                    pass

        except Exception as e:
            msg = f"  ✗ Admin '{name}': {e}"
            print(msg)
            errors.append(msg)

    return ai_descs


# ══════════════════════════════════════════════════════════════════════════════
# CAPTURAS — CRM
# ══════════════════════════════════════════════════════════════════════════════

CRM_SECTIONS = [
    {
        "name": "Inicio",
        "url":  "/dashboard",
        "shots": [
            {"file": "crm-inicio.png",          "full_page": False},
            {"file": "crm-inicio-sidebar.png",  "full_page": False, "pre": "sidebar_open"},
        ]
    },
    {
        "name": "Reportes",
        "url":  "/reports",
        "shots": [{"file": "crm-reportes.png",  "full_page": True}]
    },
    {
        "name": "Agenda - Mi Agenda",
        "url":  "/agenda",
        "shots": [
            {"file": "crm-agenda-mes.png",      "full_page": False},
            {"file": "crm-agenda-semana.png",   "full_page": False, "pre": "agenda_semana"},
            {"file": "crm-agenda-dia.png",      "full_page": False, "pre": "agenda_dia"},
        ]
    },
    {
        "name": "Agenda - Todas las Agendas",
        "url":  "/agenda/admin",
        "shots": [{"file": "crm-agenda-admin.png", "full_page": True}]
    },
    {
        "name": "Oportunidades - Lista",
        "url":  "/gestiones",
        "shots": [{"file": "crm-oportunidades-lista.png", "full_page": True}]
    },
    {
        "name": "Oportunidades - Kanban",
        "url":  "/gestiones",
        "shots": [{"file": "crm-oportunidades-kanban.png", "full_page": True, "pre": "vista_kanban"}]
    },
    {
        "name": "Nueva Cotización - Paso 1",
        "url":  "/gestiones",
        "shots": [{"file": "crm-cotizacion-paso1.png", "full_page": False, "pre": "nueva_cotizacion"}]
    },
    {
        "name": "Leads - Listado",
        "url":  "/leads/list",
        "shots": [{"file": "crm-leads-lista.png", "full_page": True}]
    },
    {
        "name": "Leads - Carga masiva",
        "url":  "/leads",
        "shots": [{"file": "crm-leads-carga.png", "full_page": True}]
    },
    {
        "name": "Leads - Reglas de reasignación",
        "url":  "/leads/reglas-reasignacion",
        "shots": [{"file": "crm-leads-reglas.png", "full_page": True}]
    },
    {
        "name": "Leads - Historial",
        "url":  "/leads/historial-asignaciones",
        "shots": [{"file": "crm-leads-historial.png", "full_page": True}]
    },
    {
        "name": "Inventario - Unidades",
        "url":  "/inventory/units",
        "shots": [{"file": "crm-inv-unidades.png", "full_page": True}]
    },
    {
        "name": "Inventario - Estacionamientos",
        "url":  "/inventory/parks",
        "shots": [{"file": "crm-inv-estacionamientos.png", "full_page": True}]
    },
    {
        "name": "Inventario - Bodegas",
        "url":  "/inventory/storages",
        "shots": [{"file": "crm-inv-bodegas.png", "full_page": True}]
    },
]

CRM_FALLBACK_DESCS = {
    "crm-inicio.png":                  "Pantalla de inicio del CRM con saludo personalizado al ejecutivo, métricas del día y acceso rápido a los módulos.",
    "crm-inicio-sidebar.png":          "Menú lateral con acceso a todos los módulos: Inicio, Reportes, Agenda, Oportunidades, Leads e Inventario.",
    "crm-reportes.png":                "Módulo de reportes con dashboards de Power BI integrados para visualizar métricas de ventas, inventario y afluencia.",
    "crm-agenda-mes.png":              "Vista mensual del calendario personal del ejecutivo con todos los eventos del mes.",
    "crm-agenda-semana.png":           "Vista semanal de la agenda con detalle de actividades organizadas por hora.",
    "crm-agenda-dia.png":              "Vista diaria de la agenda con detalle completo de actividades programadas.",
    "crm-agenda-admin.png":            "Vista administrativa de todas las agendas de los ejecutivos del equipo.",
    "crm-oportunidades-lista.png":     "Listado de oportunidades en formato tabla con etapa, estado y última actividad de cada gestión.",
    "crm-oportunidades-kanban.png":    "Vista Kanban de oportunidades organizadas en columnas por estado de gestión.",
    "crm-cotizacion-paso1.png":        "Formulario de nueva cotización — Paso 1: ingreso de datos del cliente con autocompletado por RUT.",
    "crm-leads-lista.png":             "Listado de leads con filtros por fecha, estado, proyecto, ejecutivo y canal de origen.",
    "crm-leads-carga.png":             "Módulo de carga masiva de leads mediante archivo CSV o Excel con mapeo de campos.",
    "crm-leads-reglas.png":            "Configuración de reglas automáticas de reasignación de leads según criterios definidos.",
    "crm-leads-historial.png":         "Historial completo de asignaciones y reasignaciones de leads para auditoría.",
    "crm-inv-unidades.png":            "Inventario de unidades con estado (Disponible, Reservado, Vendido), precio en UF y superficie.",
    "crm-inv-estacionamientos.png":    "Inventario de estacionamientos con número, piso, tipo, proyecto y estado.",
    "crm-inv-bodegas.png":             "Inventario de bodegas con número, piso, tipo, proyecto y estado comercial.",
}


async def capture_crm(page) -> dict:
    ai_descs = {}
    for section in CRM_SECTIONS:
        name = section["name"]
        url  = section.get("url")
        print(f"\n── {name}")
        try:
            if url:
                await page.goto(f"{CRM_URL}{url}", wait_until="domcontentloaded")
                await wait_stable(page)

            for s in section["shots"]:
                filename  = s["file"]
                full_page = s.get("full_page", False)
                pre       = s.get("pre")

                # Acciones previas específicas del CRM
                if pre == "sidebar_open":
                    try:
                        await page.locator("button").first.click()
                        await page.wait_for_timeout(500)
                    except Exception:
                        pass
                elif pre == "agenda_semana":
                    try:
                        await page.locator("text=Semana").first.click(timeout=4000)
                        await page.wait_for_timeout(600)
                    except Exception:
                        pass
                elif pre == "agenda_dia":
                    try:
                        await page.locator("text=Día").first.click(timeout=4000)
                        await page.wait_for_timeout(600)
                    except Exception:
                        pass
                elif pre == "vista_kanban":
                    try:
                        await page.locator("[aria-label*='kanban'], button:has-text('Kanban'), [title*='Kanban']").first.click(timeout=4000)
                        await wait_stable(page)
                    except Exception:
                        pass
                elif pre == "nueva_cotizacion":
                    try:
                        await page.locator("text=Nueva cotización, button:has-text('cotización')").first.click(timeout=5000)
                        await wait_stable(page)
                    except Exception:
                        pass

                fp = await shot(page, CRM_SHOTS_DIR, filename, full_page)

                if fp and USE_AI:
                    print(f"    → Descripción IA...")
                    desc = ai_describe(fp, name, "CRM")
                    if desc:
                        ai_descs[filename] = desc

        except Exception as e:
            msg = f"  ✗ CRM '{name}': {e}"
            print(msg)
            errors.append(msg)

    return ai_descs


# ══════════════════════════════════════════════════════════════════════════════
# GENERACIÓN MANUAL ADMIN
# ══════════════════════════════════════════════════════════════════════════════

def get_desc(filename: str, ai_descs: dict, fallback: dict) -> str:
    return ai_descs.get(filename) or fallback.get(filename, "")


def generar_manual_admin(ai_descs: dict):
    fecha = time.strftime("%B %Y")
    p = lambda *a: "\n".join(a)  # helper para bloques

    def bloque(title: str, filename: str, desc_extra: str = "") -> list:
        d = get_desc(filename, ai_descs, ADMIN_FALLBACK_DESCS)
        return [
            f"![{title}](screenshots/admin/{filename})",
            "",
            d if d else desc_extra,
            "",
        ]

    lineas = [
        "# Manual de Usuario — IMOBI Admin",
        "",
        f"> **Sistema:** IMOBI Admin | **URL:** {ADMIN_URL} | **Versión:** 2.0 | **Fecha:** {fecha}",
        "",
        "---",
        "",
        "## Tabla de Contenidos",
        "",
        "1. [Introducción](#introducción)",
        "2. [Acceso al Sistema](#acceso-al-sistema)",
        "3. [Navegación General](#navegación-general)",
        "4. [Dashboard](#dashboard)",
        "5. [Proyectos](#proyectos)",
        "6. [Inventario](#inventario)",
        "7. [Equipos](#equipos)",
        "8. [Campañas](#campañas)",
        "9. [Configuración](#configuración)",
        "10. [Integraciones](#integraciones)",
        "",
        "---",
        "",
        "## Introducción",
        "",
        "IMOBI Admin es el panel de administración central de la plataforma IMOBI, diseñada para la gestión inmobiliaria.",
        "Desde este sistema es posible administrar proyectos, inventario de unidades, equipos de trabajo,",
        "campañas de marketing y la configuración general de la plataforma.",
        "",
        "El sistema muestra en tiempo real el valor de la UF y la temperatura en el encabezado superior.",
        "",
        "---",
        "",
        "## Acceso al Sistema",
        "",
        f"Accede a través de: `{ADMIN_URL}`",
        "",
        "Una vez autenticado, el sistema redirige automáticamente al Dashboard.",
        "El nombre del usuario y su rol aparecen en la esquina superior derecha.",
        "",
        "---",
        "",
        "## Navegación General",
        "",
        *bloque("Barra lateral IMOBI Admin", "dashboard-sidebar.png"),
        "El sistema cuenta con una barra lateral izquierda que contiene todos los módulos principales.",
        "Puede expandirse o colapsarse con el botón de menú en la parte superior izquierda.",
        "",
        "| Módulo | Descripción |",
        "|--------|-------------|",
        "| **Inicio** | Dashboard con resumen general |",
        "| **Equipos** | Gestión de usuarios y roles |",
        "| **Proyectos** | Administración de proyectos inmobiliarios |",
        "| **Inventario** | Unidades, estacionamientos y bodegas |",
        "| **Campañas** | Gestión de campañas de marketing |",
        "| **Configuración** | Ajustes generales del sistema |",
        "",
        "---",
        "",
        "## Dashboard",
        "",
        *bloque("Dashboard principal", "dashboard-main.png"),
        "### Gestión de Proyectos y Usuarios",
        "",
        "Muestra tarjetas de acceso rápido con el total de proyectos activos y ejecutivos registrados.",
        "",
        "### Resumen General",
        "",
        "| Métrica | Descripción |",
        "|---------|-------------|",
        "| **Cotizaciones** | Total de cotizaciones generadas en el mes |",
        "| **Reservas generadas** | Total de reservas en el mes |",
        "| **Promesadas** | Total de promesas de compraventa en el mes |",
        "",
        "Cada métrica incluye un indicador de variación porcentual respecto al período anterior (verde = aumento, rojo = disminución).",
        "",
        "---",
        "",
        "## Proyectos",
        "",
        "### Listado de Proyectos",
        "",
        *bloque("Listado de proyectos", "projects-list.png"),
        "### Edición de Proyecto — Paso 1: Información General",
        "",
        *bloque("Edición de proyecto paso 1", "project-edit-step1.png"),
        *bloque("Edición de proyecto paso 1 (continuación)", "project-edit-step1b.png"),
        "### Edición de Proyecto — Paso 2: Multimedia",
        "",
        *bloque("Gestión de multimedia", "project-edit-multimedia.png"),
        "---",
        "",
        "## Inventario",
        "",
        "### Unidades",
        "",
        *bloque("Inventario de unidades", "inventory-units.png"),
        "| Estado | Color | Descripción |",
        "|--------|-------|-------------|",
        "| **Disponible** | Verde | Unidad disponible para venta |",
        "| **Reservado** | Rojo | Con reserva vigente |",
        "| **Promesado** | Naranja | Con promesa de compraventa firmada |",
        "| **Escriturado** | Azul | Proceso de escrituración completado |",
        "",
        "### Estacionamientos",
        "",
        *bloque("Inventario de estacionamientos", "inventory-parking.png"),
        "### Bodegas",
        "",
        *bloque("Inventario de bodegas", "inventory-bodegas.png"),
        "---",
        "",
        "## Equipos",
        "",
        "### Usuarios",
        "",
        *bloque("Gestión de usuarios", "teams-users.png"),
        "### Roles y Permisos",
        "",
        *bloque("Roles y permisos", "teams-roles.png"),
        "---",
        "",
        "## Campañas",
        "",
        *bloque("Gestión de campañas", "campaigns.png"),
        "---",
        "",
        "## Configuración",
        "",
        "### Información de la Organización",
        *bloque("Información de la organización", "settings-info.png"),
        "### Tipos de Actividad",
        *bloque("Tipos de actividad", "settings-activity.png"),
        "Para agregar uno nuevo usar el botón **+ Nuevo tipo de actividad**.",
        "",
        "### Etapas de Venta",
        *bloque("Etapas de venta", "settings-sale-stages.png"),
        "### Estados de Venta",
        *bloque("Estados de venta", "settings-sale-states.png"),
        "| Estado | Descripción |",
        "|--------|-------------|",
        "| **No Gestionado** | Estado inicial por defecto |",
        "| **Contacto No Logrado** | Se intentó contactar sin éxito |",
        "| **Contactado** | Se logró contacto con el cliente |",
        "| **Propuesta enviada** | Se envió propuesta comercial |",
        "| **No califica** | El cliente no cumple requisitos |",
        "| **Cierre Ganado** | Venta concretada exitosamente |",
        "",
        "### Niveles de Interés",
        *bloque("Niveles de interés", "settings-interest.png"),
        "### Motivos de Cierre",
        *bloque("Motivos de cierre", "settings-reasons.png"),
        "### Configuración de Alertas",
        *bloque("Alertas", "settings-alerts.png"),
        "| Columna | Descripción |",
        "|---------|-------------|",
        "| **Estado Origen** | Estado desde el cual se dispara la alerta |",
        "| **Estado Destino** | Estado hacia el cual cambia el lead |",
        "| **Usuarios** | Usuarios que recibirán la notificación |",
        "| **Estado** | Si la alerta está Activa o Inactiva |",
        "",
        "---",
        "",
        "## Integraciones",
        "",
        "### Mercado Libre",
        *bloque("Mercado Libre", "settings-mercadolibre.png"),
        "> **Importante:** El token de MercadoLibre tiene vigencia limitada. Revisarlo periódicamente.",
        "",
        "### Facebook Leads",
        *bloque("Facebook Leads", "settings-facebook.png"),
        "Configuración en 2 pasos: App ID + App Secret (Paso 1) y URL del Webhook + Token de verificación (Paso 2).",
        "",
        "### Leveling (WhatsApp)",
        *bloque("Leveling WhatsApp", "settings-leveling.png"),
        "Requiere: URL del API, App ID y App Secret.",
        "",
        "### AirCall (Telefonía)",
        *bloque("AirCall", "settings-aircall.png"),
        "Requiere: API ID y API Token.",
        "",
        "### Datos de Cliente",
        *bloque("Datos de cliente", "settings-client-data.png"),
        "| Opción | Descripción |",
        "|--------|-------------|",
        "| **RUT / Documento de identidad** | Identificador único por defecto |",
        "| **Email** | Se usa el email como identificador único |",
        "",
        "---",
        "",
        f"*© {time.strftime('%Y')} IMOBI. Todos los derechos reservados.*",
    ]

    ADMIN_MANUAL.write_text("\n".join(lineas), encoding="utf-8")
    print(f"  ✓ {ADMIN_MANUAL}")


# ══════════════════════════════════════════════════════════════════════════════
# GENERACIÓN MANUAL CRM
# ══════════════════════════════════════════════════════════════════════════════

def generar_manual_crm(ai_descs: dict):
    fecha = time.strftime("%B %Y")

    def bloque(title: str, filename: str) -> list:
        d = get_desc(filename, ai_descs, CRM_FALLBACK_DESCS)
        return [
            f"![{title}](screenshots/crm/{filename})",
            "",
            d,
            "",
        ]

    lineas = [
        "# Manual de Usuario — IMOBI CRM",
        "",
        f"> **Sistema:** IMOBI CRM | **URL:** {CRM_URL} | **Versión:** 2.0 | **Fecha:** {fecha}",
        "",
        "---",
        "",
        "## Tabla de Contenidos",
        "",
        "1. [Introducción](#introducción)",
        "2. [Acceso al Sistema](#acceso-al-sistema)",
        "3. [Navegación General](#navegación-general)",
        "4. [Inicio](#inicio)",
        "5. [Reportes](#reportes)",
        "6. [Agenda](#agenda)",
        "7. [Oportunidades](#oportunidades)",
        "8. [Leads](#leads)",
        "9. [Inventario](#inventario)",
        "10. [Preguntas Frecuentes](#preguntas-frecuentes)",
        "",
        "---",
        "",
        "## Introducción",
        "",
        "IMOBI CRM es el sistema de gestión comercial de la plataforma IMOBI, diseñado para que los",
        "ejecutivos de venta gestionen su pipeline completo: desde el primer contacto con un lead hasta",
        "la escrituración de una propiedad.",
        "",
        "El sistema integra agenda, cotizaciones, reservas, plan de pagos, inventario en tiempo real",
        "y reportes avanzados en un solo lugar.",
        "",
        "---",
        "",
        "## Acceso al Sistema",
        "",
        f"Accede a través de: `{CRM_URL}`",
        "",
        "El acceso se realiza mediante SSO (Single Sign-On) de IMOBI. Una vez autenticado,",
        "el sistema redirige automáticamente a la página de Inicio.",
        "El nombre del ejecutivo y su rol aparecen en la barra superior.",
        "",
        "---",
        "",
        "## Navegación General",
        "",
        *bloque("Menú lateral CRM", "crm-inicio-sidebar.png"),
        "El menú lateral izquierdo da acceso a todos los módulos del sistema:",
        "",
        "| Módulo | Descripción |",
        "|--------|-------------|",
        "| **Inicio** | Resumen de métricas y accesos rápidos |",
        "| **Reportes** | Dashboards de negocio integrados con Power BI |",
        "| **Agenda** | Gestión de actividades y citas |",
        "| **Oportunidades** | Pipeline completo de ventas |",
        "| **Leads** | Gestión, importación y reasignación de leads |",
        "| **Estacionamientos** | Inventario de estacionamientos |",
        "| **Unidades** | Inventario de unidades |",
        "| **Bodegas** | Inventario de bodegas |",
        "",
        "---",
        "",

        # ── Capítulo 1: Inicio ────────────────────────────────────────────
        "## Inicio",
        "",
        *bloque("Pantalla de Inicio CRM", "crm-inicio.png"),
        "Al ingresar al sistema, la barra superior muestra:",
        "",
        "- **Saludo personalizado** con el nombre del ejecutivo",
        "- **Fecha y hora** actual",
        "- **Valor de la UF** del día (ej: $40.146,82)",
        "- **Temperatura** actual",
        "",
        "Desde el menú lateral izquierdo se accede a todos los módulos del sistema.",
        "",
        "---",
        "",

        # ── Capítulo 2: Reportes ──────────────────────────────────────────
        "## Reportes",
        "",
        *bloque("Módulo de Reportes", "crm-reportes.png"),
        "El módulo de Reportes permite visualizar métricas e indicadores del negocio a través de",
        "dashboards integrados con Power BI.",
        "",
        "**Ruta:** `Menú lateral > Reportes` — URL: `{CRM_URL}/reports`",
        "",
        "### Reportes disponibles",
        "",
        "| N° | Nombre | Descripción |",
        "|---|---|---|",
        "| 1 | Inventario | Stock disponible de unidades, estacionamientos y bodegas |",
        "| 2 | Ventas | Métricas de ventas por período y ejecutivo |",
        "| 3 | Resumen Proyectos | Vista general por proyecto |",
        "| 4 | Control de Oportunidades | Seguimiento del pipeline de ventas |",
        "| 5 | Canales de Afluencia | Análisis de origen de leads y clientes |",
        "| 6 | QA - Análisis de Clientes | Indicadores de calidad y comportamiento de clientes |",
        "",
        "### Reporte de Inventario (ejemplo)",
        "",
        "El reporte de inventario muestra en tiempo real el estado del stock:",
        "",
        "- **Bienes:** 3.315 disponibles / 4.243 totales",
        "- **Estacionamientos:** 2.884 disponibles / 3.921 totales",
        "- **Bodegas:** 2.302 disponibles / 3.205 totales",
        "",
        "---",
        "",

        # ── Capítulo 3: Agenda ────────────────────────────────────────────
        "## Agenda",
        "",
        "El módulo de Agenda permite gestionar las actividades y citas de los ejecutivos de venta.",
        "",
        "**Ruta:** `Menú lateral > Agenda` — URL: `{CRM_URL}/agenda`",
        "",
        "### Mi Agenda",
        "",
        *bloque("Agenda - Vista Mensual", "crm-agenda-mes.png"),
        "Vista personal del ejecutivo conectado. Disponible en cuatro formatos:",
        "",
        "| Vista | Descripción |",
        "|-------|-------------|",
        "| **Mes** | Todos los eventos del mes en formato calendario |",
        "| **Semana** | Detalle de la semana con horario por hora |",
        "| **Día** | Detalle del día con actividades por hora |",
        "| **Agenda** | Lista cronológica de próximos eventos |",
        "",
        *bloque("Agenda - Vista Semanal", "crm-agenda-semana.png"),
        *bloque("Agenda - Vista Diaria", "crm-agenda-dia.png"),
        "**Filtros disponibles:**",
        "- Mostrar actividades Completadas",
        "- Mostrar actividades Canceladas",
        "",
        "### Todas las Agendas (Administrador)",
        "",
        *bloque("Agenda - Vista Administrativa", "crm-agenda-admin.png"),
        "Vista administrativa disponible en: `{CRM_URL}/agenda/admin`",
        "",
        "Permite ver las agendas de todos los ejecutivos, arrastrar y soltar eventos para reagendarlos.",
        "Solo disponible para perfiles con permisos de administrador.",
        "",
        "### Crear una Actividad",
        "",
        "Para agregar una nueva actividad, hacer clic en el día/hora deseado en el calendario",
        "o en el botón de nueva actividad. Se pueden asociar actividades a clientes o gestiones específicas.",
        "",
        "---",
        "",

        # ── Capítulo 4: Oportunidades ─────────────────────────────────────
        "## Oportunidades",
        "",
        "El módulo de Oportunidades permite gestionar el ciclo completo de ventas:",
        "desde la creación de cotizaciones hasta la escrituración de propiedades.",
        "",
        "**Ruta:** `Menú lateral > Oportunidades` — URL: `{CRM_URL}/gestiones`",
        "",
        "### Vistas disponibles",
        "",
        "#### Vista Lista",
        "",
        *bloque("Oportunidades - Vista Lista", "crm-oportunidades-lista.png"),
        "Muestra todas las oportunidades en formato tabla con:",
        "N° de gestión, Cliente, Ejecutivo asignado, Etapa de gestión, Estado, Última actividad, Fecha de creación.",
        "",
        "**Filtros disponibles:** Rango de fechas, última actividad, estado de gestión, toggle \"Mostrar mis oportunidades\".",
        "",
        "#### Vista Kanban",
        "",
        *bloque("Oportunidades - Vista Kanban", "crm-oportunidades-kanban.png"),
        "Organiza las oportunidades en columnas por estado: No Gestionado, Contacto No logrado, Contactado.",
        "Permite arrastrar tarjetas entre columnas para actualizar el estado.",
        "",
        "---",
        "",
        "## Proceso de Venta Completo",
        "",
        "```",
        "Nueva Cotización → Generar Reserva → Cargar Plan de Pago → Promesar → Escriturar",
        "```",
        "",
        "### 1. Nueva Cotización",
        "",
        *bloque("Nueva Cotización - Paso 1", "crm-cotizacion-paso1.png"),
        "Hacer clic en **\"+ Nueva cotización\"**. El formulario tiene **3 pasos**:",
        "",
        "#### Paso 1 — Información del cliente",
        "",
        "Ingresar el **RUT** del cliente y presionar Tab.",
        "- Si el RUT **existe**: el sistema autocompleta nombre, apellidos, email y teléfono.",
        "- Si el RUT es **nuevo**: completar manualmente.",
        "",
        "> **Todos los campos son obligatorios**, excepto Región y Comuna.",
        "",
        "**Campos:** RUT, Nombres, Apellido paterno, Apellido materno, Email, Teléfono, Región *(opcional)*, Comuna *(opcional)*",
        "",
        "#### Paso 2 — Información del proyecto y unidad",
        "",
        "| Campo | Descripción |",
        "|---|---|",
        "| Tipo de bien | Departamento, Casa, etc. |",
        "| Proyecto | Proyecto al que pertenece la unidad |",
        "| Unidad | N° de unidad (ej: 1107) |",
        "| Bodegas | Cantidad — se escribe manualmente |",
        "| Estacionamientos | Cantidad — se escribe manualmente |",
        "| Monto reserva | Monto en pesos (ej: 500.000) |",
        "| Pie | Porcentaje de pie (ej: 20) |",
        "| Afluencia | Canal de entrada del cliente (ej: Sala de Ventas) |",
        "| Descuento | Porcentaje de descuento (ej: 5) |",
        "| Bono pie | Porcentaje de bono sobre el pie (ej: 5%) |",
        "| Tasa | Tasa de crédito hipotecario (ej: 4.6) |",
        "| Comentarios | Campo libre, opcional |",
        "",
        "#### Paso 3 — Plan de pago",
        "",
        "Agregar plan de pago con cuotas, monto y fecha, o hacer clic en **\"Finalizar sin plan de pago\"**.",
        "El plan puede cargarse posteriormente desde la pestaña Cotizaciones.",
        "",
        "**Opciones al confirmar:** Descargar cotización (PDF), Ir a las solicitudes, Enviar por correo, Compartir por WhatsApp.",
        "",
        "### 2. Generar Reserva",
        "",
        "Desde la pestaña **Cotizaciones**, hacer clic en **\"Generar reserva\"**.",
        "",
        "#### Paso 1 — Información avanzada del cliente",
        "",
        "| Campo | Ejemplo |",
        "|---|---|",
        "| Nacionalidad | Chileno |",
        "| Región | Metropolitana |",
        "| Comuna | La Reina |",
        "| Estado civil | Soltero |",
        "",
        "#### Paso 2 — Datos de la reserva",
        "",
        "| Campo | Descripción |",
        "|---|---|",
        "| Fecha de reserva | Fecha en que se realiza la reserva |",
        "| Lista valor UF | Fecha de referencia para el valor de la UF |",
        "| Estacionamientos | Seleccionar del inventario (ej: Nº104, Nº128) |",
        "| Bodega | Seleccionar del inventario (ej: Nº114) |",
        "| Monto reserva | Monto en pesos (ej: $500.000) |",
        "| Banco | Banco con el que se paga (ej: BICE) |",
        "| Método de pago | Ej: Tarjeta de crédito |",
        "| N° de documento | Código del comprobante |",
        "",
        "Hacer clic en **\"Finalizar\"** para confirmar.",
        "",
        "### 3. Cargar Plan de Pago",
        "",
        "Una vez generada la reserva, aparece el botón **\"Cargar plan de pago\"** en la pestaña Cotizaciones.",
        "",
        "| Campo | Descripción |",
        "|---|---|",
        "| N° de cuotas | Cantidad de cuotas (ej: 20) |",
        "| Valor de cada cuota | Monto en **pesos chilenos** — se convierte a UF automáticamente |",
        "| Fecha primera cuota | Fecha de pago de la primera cuota |",
        "| Método de pago | Ej: Tarjeta de crédito |",
        "| Banco | Ej: Banco Santander Chile |",
        "| Cubrir saldo restante | No = valor exacto / Sí = última cuota cubre el saldo pendiente |",
        "",
        "> El valor de cada cuota se ingresa en **pesos chilenos (CLP)**. La columna UF es solo referencial.",
        "",
        "Hacer clic en **\"Generar cuotas\"** para previsualizar la tabla, luego **\"Finalizar\"** para confirmar.",
        "",
        "### 4. Promesar",
        "",
        "1. En la pestaña Cotizaciones, hacer clic en los **3 puntos (···)** de la cotización",
        "2. Seleccionar **\"Promesar\"**",
        "3. Ingresar la fecha de promesa en el modal",
        "4. Hacer clic en **\"Confirmar\"**",
        "",
        "> La cotización cambia de estado a **PROMETIDO**.",
        "",
        "### 5. Escriturar",
        "",
        "1. En la pestaña Cotizaciones, hacer clic en los **3 puntos (···)** de la cotización",
        "2. Seleccionar **\"Escriturar\"**",
        "3. Ingresar la fecha de escritura en el modal",
        "4. Hacer clic en **\"Confirmar\"**",
        "",
        "> La cotización cambia de estado a **ESCRITURADO**. Este es el paso final del proceso de venta.",
        "",
        "### Opciones del menú (···) por cotización",
        "",
        "Descargar cotización · Enviar cotización · Descargar carta · Enviar carta ·",
        "Descargar Plan de pago · Enviar plan de pago · Desistir Reserva · Promesar ·",
        "Desistir Promesa · Escriturar · Desistir Escritura · Eliminar · Oportunidad cerrada",
        "",
        "---",
        "",

        # ── Capítulo 5: Leads ─────────────────────────────────────────────
        "## Leads",
        "",
        "El módulo de Leads permite gestionar, importar y reasignar los leads que ingresan al sistema",
        "desde distintos canales.",
        "",
        "**Ruta:** `Menú lateral > Leads` — URL: `{CRM_URL}/leads`",
        "",
        "### Listado de Leads",
        "",
        *bloque("Leads - Listado", "crm-leads-lista.png"),
        "Muestra todos los leads en formato de tabla.",
        "",
        "**Filtros disponibles:** fecha, estado, proyecto, ejecutivo asignado, canal de origen.",
        "Permite buscar por nombre, correo o RUT.",
        "",
        "### Carga Masiva de Leads",
        "",
        *bloque("Leads - Carga Masiva", "crm-leads-carga.png"),
        "Importación masiva mediante archivo CSV o Excel.",
        "Se mapean los campos del archivo con los campos del sistema.",
        "",
        "### Reglas de Reasignación",
        "",
        *bloque("Leads - Reglas de Reasignación", "crm-leads-reglas.png"),
        "Define reglas automáticas para asignar leads a ejecutivos según criterios configurables",
        "(proyecto, zona, canal, etc.).",
        "",
        "### Historial de Asignaciones",
        "",
        *bloque("Leads - Historial de Asignaciones", "crm-leads-historial.png"),
        "Registro completo de todas las asignaciones y reasignaciones de leads.",
        "Permite auditar quién recibió cada lead y cuándo.",
        "",
        "---",
        "",

        # ── Capítulo 6: Inventario ────────────────────────────────────────
        "## Inventario",
        "",
        "El módulo de Inventario permite consultar el stock disponible de unidades,",
        "estacionamientos y bodegas por proyecto.",
        "",
        "### Unidades",
        "",
        *bloque("Inventario de Unidades", "crm-inv-unidades.png"),
        "| Campo | Descripción |",
        "|---|---|",
        "| N° | Número de la unidad |",
        "| Tipo | Departamento, Casa, etc. |",
        "| Proyecto | Proyecto al que pertenece |",
        "| Precio | Precio en UF |",
        "| M2 | Superficie en metros cuadrados |",
        "| Orientación | Orientación cardinal |",
        "| Estado | Disponible / Reservado / Vendido |",
        "",
        "### Estacionamientos",
        "",
        *bloque("Inventario de Estacionamientos", "crm-inv-estacionamientos.png"),
        "| Campo | Descripción |",
        "|---|---|",
        "| N° | Número identificador |",
        "| Piso | Piso donde se ubica |",
        "| Tipo | Tipo de estacionamiento |",
        "| Proyecto | Proyecto al que pertenece |",
        "| Precio | Precio en UF |",
        "| Estado | Disponible / Reservado / Vendido |",
        "",
        "### Bodegas",
        "",
        *bloque("Inventario de Bodegas", "crm-inv-bodegas.png"),
        "| Campo | Descripción |",
        "|---|---|",
        "| N° | Número identificador |",
        "| Piso | Piso donde se ubica |",
        "| Tipo | Tipo de bodega |",
        "| Proyecto | Proyecto al que pertenece |",
        "| Precio | Precio en UF |",
        "| Estado | Disponible / Reservado / Vendido |",
        "",
        "---",
        "",

        # ── Capítulo 7: FAQ / Políticas ───────────────────────────────────
        "## Preguntas Frecuentes",
        "",
        "### 💰 Planes y Precios",
        "",
        "#### ¿Cuál es el costo de la plataforma?",
        "",
        "**Plan Inmobiliaria** — Asiento adicional: 0,25 UF",
        "",
        "| N° Proyectos | Usuarios | Límite Bienes | Costo UF | Costo CLP | Dcto. Máx | Precio c/Dcto. CLP |",
        "|:---:|:---:|:---:|:---:|:---:|:---:|:---:|",
        "| 3 | 1–20 | 600 | 10 UF | $383.697 | 10% | $345.327 |",
        "| 1 | 3 | 200 | 4 UF | $153.479 | 10% | $138.131 |",
        "",
        "**Plan Broker** — Asiento adicional: 0,4 UF",
        "",
        "| Usuarios | Límite Bienes | Costo UF | Costo CLP | Dcto. Máx | Precio c/Dcto. CLP |",
        "|:---:|:---:|:---:|:---:|:---:|:---:|",
        "| 0–4 | 60 | 1,6 UF | $61.391 | 10% | $55.252 |",
        "| 5–8 | 120 | 3,2 UF | $122.783 | 10% | $110.505 |",
        "| 9–12 | 240 | 4,8 UF | $184.174 | 10% | $165.757 |",
        "| 13–15 | 360 | 6 UF | $230.218 | 10% | $207.196 |",
        "",
        "> La suscripción incluye todas las funcionalidades por proyecto: manejo de prospectos,",
        "> flujo de cotización, carta de oferta y plan de pago. Sin letra chica.",
        "",
        "#### Servicios Extra",
        "",
        "| Servicio | Costo UF | Observación |",
        "|---|:---:|---|",
        "| Reporte nuevo basado en Sistema | 10 UF | Única vez |",
        "| Perfil Administrador del Sistema | 10 UF/mes | Soporte con dedicación exclusiva |",
        "| Reportes a la medida | 10+ UF | Única vez |",
        "| Planos interactivos | Cotización | A la medida |",
        "| Integraciones con otros sistemas | Cotización | A la medida |",
        "",
        "#### ¿Existe una versión gratuita?",
        "",
        "No contamos con período de prueba gratuito. Puedes solicitar una **demo personalizada**:",
        "- 📧 ventas@imobi.cl",
        "- 💬 WhatsApp: +56 9 9540 4494",
        "",
        "---",
        "",
        "### 📦 Límites y Bienes",
        "",
        "#### ¿Puedo incluir unidades secundarias como bodegas, estacionamientos o bicicleteros?",
        "",
        "Sí. Las unidades secundarias **no ocupan espacio dentro del límite de bienes** y **no tienen costo adicional**.",
        "",
        "---",
        "",
        "### 💳 Pagos y Facturación",
        "",
        "| Pregunta | Respuesta |",
        "|---|---|",
        "| ¿Frecuencia de pago? | Mensual o anual, cargo automático vía Reveniu |",
        "| ¿Emiten factura? | Sí, factura en pesos chilenos por el valor UF del día |",
        "| ¿Varias tarjetas? | Sí, una por proyecto |",
        "| ¿Cobran si elimino un proyecto? | No, los cobros cesan en la siguiente fecha de facturación |",
        "",
        "---",
        "",
        "### 👤 Usuarios y Permisos",
        "",
        "| Tipo de Usuario | Permisos |",
        "|---|---|",
        "| **Administrador** | Acceso completo: cotizaciones, promesas, control de precios, inventarios, usuarios, carga masiva, personalización y reportería avanzada. |",
        "| **Agente de Ventas** | Cotizar, reservar, enviar y descargar cotizaciones, acceder a la bitácora de clientes. |",
        "",
        "---",
        "",
        "### 🔒 Privacidad y Seguridad",
        "",
        "IMOBI garantiza la seguridad mediante un protocolo de encriptación de datos avanzado,",
        "asegurando el cumplimiento de regulaciones de privacidad y el resguardo de la información sensible.",
        "",
        "- [Políticas de Privacidad](#)",
        "- [Términos y Condiciones](#)",
        "",
        "---",
        "",
        "*¿Tienes más preguntas? Contáctanos en ventas@imobi.cl o al WhatsApp +56 9 9540 4494.*",
        "",
        "---",
        "",
        f"*© {time.strftime('%Y')} IMOBI. Todos los derechos reservados.*",
    ]

    CRM_MANUAL.write_text("\n".join(lineas), encoding="utf-8")
    print(f"  ✓ {CRM_MANUAL}")


# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════

async def main():
    print("=" * 65)
    print("  IMOBI — Generador de Manuales  (Admin + CRM)")
    print("=" * 65)

    if USE_AI:
        print("  ✓ Descripciones con IA activadas (Claude)")
    else:
        print("  ℹ  Sin ANTHROPIC_API_KEY — usando descripciones predefinidas")

    async with async_playwright() as p:
        # ── Navegador compartido para ambos sistemas ──────────────────────
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            ignore_https_errors=True,
            viewport={"width": 1280, "height": 800},
        )

        # ── ADMIN ─────────────────────────────────────────────────────────
        print("\n" + "─" * 65)
        print("  SISTEMA: ADMIN")
        print("─" * 65)
        page_admin = await context.new_page()
        await do_login(page_admin, ADMIN_URL, "Admin")

        print("\n[Admin] Capturando pantallas...")
        admin_ai_descs = await capture_admin(page_admin)
        await page_admin.close()

        # ── CRM ───────────────────────────────────────────────────────────
        print("\n" + "─" * 65)
        print("  SISTEMA: CRM")
        print("─" * 65)
        page_crm = await context.new_page()
        await do_login(page_crm, CRM_URL, "CRM")

        print("\n[CRM] Capturando pantallas...")
        crm_ai_descs = await capture_crm(page_crm)
        await page_crm.close()

        await browser.close()

    # ── Generar manuales ──────────────────────────────────────────────────
    print("\n" + "─" * 65)
    print("  Generando manuales Markdown...")
    print("─" * 65)
    generar_manual_admin(admin_ai_descs)
    generar_manual_crm(crm_ai_descs)

    # ── Resumen ───────────────────────────────────────────────────────────
    print("\n" + "=" * 65)
    print(f"  Capturas exitosas : {len(captured)}")
    print(f"  Errores           : {len(errors)}")
    print(f"  Manual Admin      : {ADMIN_MANUAL.resolve()}")
    print(f"  Manual CRM        : {CRM_MANUAL.resolve()}")
    print(f"  Screenshots Admin : {ADMIN_SHOTS_DIR.resolve()}")
    print(f"  Screenshots CRM   : {CRM_SHOTS_DIR.resolve()}")

    if errors:
        LOG_PATH.write_text("\n".join(errors), encoding="utf-8")
        print(f"  Log de errores    : {LOG_PATH.resolve()}")
        print("\n  Errores encontrados:")
        for e in errors:
            print(f"    {e}")

    print("=" * 65)
    print("  ¡Listo!")


asyncio.run(main())
