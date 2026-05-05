# Manual de Usuario — IMOBI Admin

> **Sistema:** IMOBI Admin | **URL:** https://admin.imobi.cl | **Versión:** 2.0 | **Fecha:** May 2026

---

## Tabla de Contenidos

1. [Introducción](#introducción)
2. [Acceso al Sistema](#acceso-al-sistema)
3. [Navegación General](#navegación-general)
4. [Dashboard](#dashboard)
5. [Proyectos](#proyectos)
6. [Inventario](#inventario)
7. [Equipos](#equipos)
8. [Campañas](#campañas)
9. [Configuración](#configuración)
10. [Integraciones](#integraciones)

---

## Introducción

IMOBI Admin es el panel de administración central de la plataforma IMOBI, diseñada para la gestión inmobiliaria.
Desde este sistema es posible administrar proyectos, inventario de unidades, equipos de trabajo,
campañas de marketing y la configuración general de la plataforma.

El sistema muestra en tiempo real el valor de la UF y la temperatura en el encabezado superior.

---

## Acceso al Sistema

Accede a través de: `https://admin.imobi.cl`

Una vez autenticado, el sistema redirige automáticamente al Dashboard.
El nombre del usuario y su rol aparecen en la esquina superior derecha.

---

## Navegación General

![Barra lateral IMOBI Admin](screenshots/admin/dashboard-sidebar.png)

Barra lateral expandida con acceso a todos los módulos del sistema.

El sistema cuenta con una barra lateral izquierda que contiene todos los módulos principales.
Puede expandirse o colapsarse con el botón de menú en la parte superior izquierda.

| Módulo | Descripción |
|--------|-------------|
| **Inicio** | Dashboard con resumen general |
| **Equipos** | Gestión de usuarios y roles |
| **Proyectos** | Administración de proyectos inmobiliarios |
| **Inventario** | Unidades, estacionamientos y bodegas |
| **Campañas** | Gestión de campañas de marketing |
| **Configuración** | Ajustes generales del sistema |

---

## Dashboard

![Dashboard principal](screenshots/admin/dashboard-main.png)

Vista general del dashboard con métricas clave del mes: cotizaciones, reservas y promesas, con indicadores de variación respecto al período anterior.

### Gestión de Proyectos y Usuarios

Muestra tarjetas de acceso rápido con el total de proyectos activos y ejecutivos registrados.

### Resumen General

| Métrica | Descripción |
|---------|-------------|
| **Cotizaciones** | Total de cotizaciones generadas en el mes |
| **Reservas generadas** | Total de reservas en el mes |
| **Promesadas** | Total de promesas de compraventa en el mes |

Cada métrica incluye un indicador de variación porcentual respecto al período anterior (verde = aumento, rojo = disminución).

---

## Proyectos

### Listado de Proyectos

![Listado de proyectos](screenshots/admin/projects-list.png)

Listado completo de proyectos inmobiliarios con estado y acciones rápidas.

### Edición de Proyecto — Paso 1: Información General

![Edición de proyecto paso 1](screenshots/admin/project-edit-step1.png)

Formulario de edición de proyecto — Paso 1: información general del proyecto.

![Edición de proyecto paso 1 (continuación)](screenshots/admin/project-edit-step1b.png)

Continuación del Paso 1 con más campos del formulario al hacer scroll.

### Edición de Proyecto — Paso 2: Multimedia

![Gestión de multimedia](screenshots/admin/project-edit-multimedia.png)

Gestión de imágenes y archivos multimedia del proyecto.

---

## Inventario

### Unidades

![Inventario de unidades](screenshots/admin/inventory-units.png)

Listado de unidades con estado comercial: Disponible, Reservado, Promesado, Escriturado.

| Estado | Color | Descripción |
|--------|-------|-------------|
| **Disponible** | Verde | Unidad disponible para venta |
| **Reservado** | Rojo | Con reserva vigente |
| **Promesado** | Naranja | Con promesa de compraventa firmada |
| **Escriturado** | Azul | Proceso de escrituración completado |

# ¿Cómo modificar las características de una unidad en Imobi?

Aprende cómo editar el precio, m², orientación, tipo, foto de la planta y otros atributos de una unidad.

## Pasos

1. Ubicar la unidad que deseas modificar en el listado de inventario
2. Desplazarse hacia el ícono de los **3 puntos (···)** en la fila de la unidad
3. Seleccionar **Editar**
4. Modificar el campo que necesitas actualizar:

| Campo | Descripción |
|---|---|
| **Precio** | Valor de la unidad en UF |
| **M²** | Superficie en metros cuadrados |
| **Orientación** | Orientación cardinal de la unidad |
| **Tipo** | Tipo de unidad (ej: Departamento, Casa) |
| **Planta** | Planta o tipología asociada a la unidad |

5. Guardar los cambios

## Subir plano de la unidad

Para cargar el plano de una unidad:

1. El archivo debe estar en formato **PNG**
2. Al cargarlo, quedará asignado de forma **masiva** a todas las unidades del mismo tipo

> **Importante:** El plano se asigna automáticamente a **todos los tipos iguales** de la unidad, no solo a la unidad editada.

### Estacionamientos

![Inventario de estacionamientos](screenshots/admin/inventory-parking.png)

Gestión de estacionamientos asociados a los proyectos.

# ¿Cómo modificar las características de una unidad en Imobi?

Aprende cómo editar el precio, m², orientación, tipo, foto de la planta y otros atributos de una unidad.

## Pasos

1. Ubicar la unidad que deseas modificar en el listado de inventario
2. Desplazarse hacia el ícono de los **3 puntos (···)** en la fila de la unidad
3. Seleccionar **Editar**
4. Modificar el campo que necesitas actualizar:

| Campo | Descripción |
|---|---|
| **Precio** | Valor de la unidad en UF |
| **M²** | Superficie en metros cuadrados |
| **Orientación** | Orientación cardinal de la unidad |
| **Tipo** | Tipo de unidad (ej: Departamento, Casa) |


5. Guardar los cambios

### Bodegas

![Inventario de bodegas](screenshots/admin/inventory-bodegas.png)

Gestión de bodegas disponibles en los proyectos.

# ¿Cómo modificar las características de una unidad en Imobi?

Aprende cómo editar el precio, m², orientación, tipo, foto de la planta y otros atributos de una unidad.

## Pasos

1. Ubicar la unidad que deseas modificar en el listado de inventario
2. Desplazarse hacia el ícono de los **3 puntos (···)** en la fila de la unidad
3. Seleccionar **Editar**
4. Modificar el campo que necesitas actualizar:

| Campo | Descripción |
|---|---|
| **Precio** | Valor de la unidad en UF |
| **M²** | Superficie en metros cuadrados |
| **Orientación** | Orientación cardinal de la unidad |
| **Tipo** | Tipo de unidad (ej: Departamento, Casa) |

5. Guardar los cambios

---

## Equipos

### Usuarios

![Gestión de usuarios](screenshots/admin/teams-users.png)

Administración de usuarios del equipo con roles y estado.

### Roles y Permisos

![Roles y permisos](screenshots/admin/teams-roles.png)

Configuración de roles y permisos por perfil de usuario.

---

## Campañas

![Gestión de campañas](screenshots/admin/campaigns.png)

Gestión de campañas de marketing vinculadas a los proyectos.

# ¿Cómo crear una campaña en Imobi?

Aprende de forma fácil cómo crear campañas en IMOBI.

## Pasos

1. Iniciar sesión en la plataforma [admin.imobi.cl](https://admin.imobi.cl)
2. Ingresar el **Correo** y **Contraseña** > Iniciar sesión
3. Seleccionar **Proyecto**, en caso de que lo requiera
4. Una vez en el home de admin.imobi, presionar en la barra lateral **Campañas** > **Nueva campaña**
5. Seleccionar el **proyecto**
6. Seleccionar el **Tipo de campaña**
7. Escribir el **nombre** de la campaña
8. Agregar **Identificador del formulario**, si es que aplica
9. Escribir **descripción** de la campaña u observaciones
10. Hacer clic en **Continuar**
11. Finalmente, solicitar a **soporte IMOBI** para que asigne el colaborador a la campaña

---

## Configuración

### Información de la Organización
![Información de la organización](screenshots/admin/settings-info.png)

Información general de la organización: nombre, logo y datos de contacto.

### Tipos de Actividad
![Tipos de actividad](screenshots/admin/settings-activity.png)

Tipos de actividad disponibles para registrar en el CRM.

Para agregar una nueva campaña al usar el botón **+ Nuevo tipo de actividad**.

### Etapas de Venta
![Etapas de venta](screenshots/admin/settings-sale-stages.png)

Etapas del proceso de venta por las que avanza un lead.

### Estados de Venta
![Estados de venta](screenshots/admin/settings-sale-states.png)

Estados comerciales posibles para un lead durante el proceso de venta.

| Estado | Descripción |
|--------|-------------|
| **No Gestionado** | Estado inicial por defecto |
| **Contacto No Logrado** | Se intentó contactar sin éxito |
| **Contactado** | Se logró contacto con el cliente |
| **Propuesta enviada** | Se envió propuesta comercial |
| **No califica** | El cliente no cumple requisitos |
| **Cierre Ganado** | Venta concretada exitosamente |

### Niveles de Interés
![Niveles de interés](screenshots/admin/settings-interest.png)

Niveles de interés asignables a cada lead para priorizar la gestión.

### Motivos de Cierre
![Motivos de cierre](screenshots/admin/settings-reasons.png)

Motivos de cierre de un lead para análisis de oportunidades perdidas.

### Configuración de Alertas
![Alertas](screenshots/admin/settings-alerts.png)

Alertas automáticas que se envían al cambiar el estado de un lead.

| Columna | Descripción |
|---------|-------------|
| **Estado Origen** | Estado desde el cual se dispara la alerta |
| **Estado Destino** | Estado hacia el cual cambia el lead |
| **Usuarios** | Usuarios que recibirán la notificación |
| **Estado** | Si la alerta está Activa o Inactiva |

---

## Integraciones

### Mercado Libre
![Mercado Libre](screenshots/admin/settings-mercadolibre.png)

Integración con MercadoLibre para sincronizar publicaciones.

> **Importante:** El token de MercadoLibre tiene vigencia limitada. Revisarlo periódicamente.

### Facebook Leads
![Facebook Leads](screenshots/admin/settings-facebook.png)

Integración con Facebook Leads para recibir formularios de Meta Ads.

Configuración en 2 pasos: App ID + App Secret (Paso 1) y URL del Webhook + Token de verificación (Paso 2).

### Leveling (WhatsApp)
![Leveling WhatsApp](screenshots/admin/settings-leveling.png)

Integración con Leveling para gestión de WhatsApp Business.

Requiere: URL del API, App ID y App Secret.

### AirCall (Telefonía)
![AirCall](screenshots/admin/settings-aircall.png)

Integración con AirCall para llamadas salientes desde IMOBI.

Requiere: API ID y API Token.

### Datos de Cliente
![Datos de cliente](screenshots/admin/settings-client-data.png)

Configuración del identificador único de clientes y campos de edición rápida.

| Opción | Descripción |
|--------|-------------|
| **RUT / Documento de identidad** | Identificador único por defecto |
| **Email** | Se usa el email como identificador único |

---

*© 2026 IMOBI. Todos los derechos reservados.*