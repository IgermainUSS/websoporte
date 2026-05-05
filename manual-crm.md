# Manual de Usuario — IMOBI CRM

> **Sistema:** IMOBI CRM | **URL:** https://crm.imobi.cl | **Versión:** 2.0 | **Fecha:** May 2026

---

## Tabla de Contenidos

1. [Introducción](#introducción)
2. [Acceso al Sistema](#acceso-al-sistema)
3. [Navegación General](#navegación-general)
4. [Inicio](#inicio)
5. [Reportes](#reportes)
6. [Agenda](#agenda)
7. [Oportunidades](#oportunidades)
8. [Leads](#leads)
9. [Inventario](#inventario)
10. [Preguntas Frecuentes](#preguntas-frecuentes)

---

## Introducción

IMOBI CRM es el sistema de gestión comercial de la plataforma IMOBI, diseñado para que los
ejecutivos de venta gestionen su pipeline completo: desde el primer contacto con un lead hasta
la escrituración de una propiedad.

El sistema integra agenda, cotizaciones, reservas, plan de pagos, inventario en tiempo real
y reportes avanzados en un solo lugar.

---

## Acceso al Sistema

Accede a través de: `https://crm.imobi.cl`

El acceso se realiza mediante SSO (Single Sign-On) de IMOBI. Una vez autenticado,
el sistema redirige automáticamente a la página de Inicio.
El nombre del ejecutivo y su rol aparecen en la barra superior.

---

## Navegación General

![Menú lateral CRM](screenshots/crm/crm-inicio-sidebar.png)

Menú lateral con acceso a todos los módulos: Inicio, Reportes, Agenda, Oportunidades, Leads e Inventario.

El menú lateral izquierdo da acceso a todos los módulos del sistema:

| Módulo | Descripción |
|--------|-------------|
| **Inicio** | Resumen de métricas y accesos rápidos |
| **Reportes** | Dashboards de negocio integrados con Power BI |
| **Agenda** | Gestión de actividades y citas |
| **Oportunidades** | Pipeline completo de ventas |
| **Leads** | Gestión, importación y reasignación de leads |
| **Estacionamientos** | Inventario de estacionamientos |
| **Unidades** | Inventario de unidades |
| **Bodegas** | Inventario de bodegas |

---

## Inicio

![Pantalla de Inicio CRM](screenshots/crm/crm-inicio.png)

Pantalla de inicio del CRM con saludo personalizado al ejecutivo, métricas del día y acceso rápido a los módulos.

Al ingresar al sistema, la barra superior muestra:

- **Saludo personalizado** con el nombre del ejecutivo
- **Fecha y hora** actual
- **Valor de la UF** del día (ej: $40.146,82)
- **Temperatura** actual

Desde el menú lateral izquierdo se accede a todos los módulos del sistema.

---

## Reportes

![Módulo de Reportes](screenshots/crm/crm-reportes.png)

Módulo de reportes con dashboards de Power BI integrados para visualizar métricas de ventas, inventario y afluencia.

El módulo de Reportes permite visualizar métricas e indicadores del negocio a través de
dashboards integrados con Power BI.

**Ruta:** `Menú lateral > Reportes` — URL: `{CRM_URL}/reports`

### Reportes disponibles

| N° | Nombre | Descripción |
|---|---|---|
| 1 | Inventario | Stock disponible de unidades, estacionamientos y bodegas |
| 2 | Ventas | Métricas de ventas por período y ejecutivo |
| 3 | Resumen Proyectos | Vista general por proyecto |
| 4 | Control de Oportunidades | Seguimiento del pipeline de ventas |
| 5 | Canales de Afluencia | Análisis de origen de leads y clientes |
| 6 | QA - Análisis de Clientes | Indicadores de calidad y comportamiento de clientes |

### Reporte de Inventario (ejemplo)

El reporte de inventario muestra en tiempo real el estado del stock:

- **Bienes:** 3.315 disponibles / 4.243 totales
- **Estacionamientos:** 2.884 disponibles / 3.921 totales
- **Bodegas:** 2.302 disponibles / 3.205 totales

---

## Agenda

El módulo de Agenda permite gestionar las actividades y citas de los ejecutivos de venta.

**Ruta:** `Menú lateral > Agenda` — URL: `{CRM_URL}/agenda`

### Mi Agenda

![Agenda - Vista Mensual](screenshots/crm/crm-agenda-mes.png)

Vista mensual del calendario personal del ejecutivo con todos los eventos del mes.

Vista personal del ejecutivo conectado. Disponible en cuatro formatos:

| Vista | Descripción |
|-------|-------------|
| **Mes** | Todos los eventos del mes en formato calendario |
| **Semana** | Detalle de la semana con horario por hora |
| **Día** | Detalle del día con actividades por hora |
| **Agenda** | Lista cronológica de próximos eventos |

![Agenda - Vista Semanal](screenshots/crm/crm-agenda-semana.png)

Vista semanal de la agenda con detalle de actividades organizadas por hora.

![Agenda - Vista Diaria](screenshots/crm/crm-agenda-dia.png)

Vista diaria de la agenda con detalle completo de actividades programadas.

**Filtros disponibles:**
- Mostrar actividades Completadas
- Mostrar actividades Canceladas

### Todas las Agendas (Administrador)

![Agenda - Vista Administrativa](screenshots/crm/crm-agenda-admin.png)

Vista administrativa de todas las agendas de los ejecutivos del equipo.

Vista administrativa disponible en: `{CRM_URL}/agenda/admin`

Permite ver las agendas de todos los ejecutivos, arrastrar y soltar eventos para reagendarlos.
Solo disponible para perfiles con permisos de administrador.

### Crear una Actividad

Para agregar una nueva actividad, hacer clic en el día/hora deseado en el calendario
o en el botón de nueva actividad. Se pueden asociar actividades a clientes o gestiones específicas.

---

## Oportunidades

El módulo de Oportunidades permite gestionar el ciclo completo de ventas:
desde la creación de cotizaciones hasta la escrituración de propiedades.

**Ruta:** `Menú lateral > Oportunidades` — URL: `{CRM_URL}/gestiones`

### Vistas disponibles

#### Vista Lista

![Oportunidades - Vista Lista](screenshots/crm/crm-oportunidades-lista.png)

Listado de oportunidades en formato tabla con etapa, estado y última actividad de cada gestión.

Muestra todas las oportunidades en formato tabla con:
N° de gestión, Cliente, Ejecutivo asignado, Etapa de gestión, Estado, Última actividad, Fecha de creación.

**Filtros disponibles:** Rango de fechas, última actividad, estado de gestión, toggle "Mostrar mis oportunidades".

#### Vista Kanban

![Oportunidades - Vista Kanban](screenshots/crm/crm-oportunidades-kanban.png)

Vista Kanban de oportunidades organizadas en columnas por estado de gestión.

Organiza las oportunidades en columnas por estado: No Gestionado, Contacto No logrado, Contactado.
Permite arrastrar tarjetas entre columnas para actualizar el estado.

---

## Proceso de Venta Completo

```
Nueva Cotización → Generar Reserva → Cargar Plan de Pago → Promesar → Escriturar
```

### 1. Nueva Cotización

![Nueva Cotización - Paso 1](screenshots/crm/crm-cotizacion-paso1.png)

Formulario de nueva cotización — Paso 1: ingreso de datos del cliente con autocompletado por RUT.

Hacer clic en **"+ Nueva cotización"**. El formulario tiene **3 pasos**:

#### Paso 1 — Información del cliente

Ingresar el **RUT** del cliente y presionar Tab.
- Si el RUT **existe**: el sistema autocompleta nombre, apellidos, email y teléfono.
- Si el RUT es **nuevo**: completar manualmente.

> **Todos los campos son obligatorios**, excepto Región y Comuna.

**Campos:** RUT, Nombres, Apellido paterno, Apellido materno, Email, Teléfono, Región *(opcional)*, Comuna *(opcional)*

#### Paso 2 — Información del proyecto y unidad

| Campo | Descripción |
|---|---|
| Tipo de bien | Departamento, Casa, etc. |
| Proyecto | Proyecto al que pertenece la unidad |
| Unidad | N° de unidad (ej: 1107) |
| Bodegas | Cantidad — se escribe manualmente |
| Estacionamientos | Cantidad — se escribe manualmente |
| Monto reserva | Monto en pesos (ej: 500.000) |
| Pie | Porcentaje de pie (ej: 20) |
| Afluencia | Canal de entrada del cliente (ej: Sala de Ventas) |
| Descuento | Porcentaje de descuento (ej: 5) |
| Bono pie | Porcentaje de bono sobre el pie (ej: 5%) |
| Tasa | Tasa de crédito hipotecario (ej: 4.6) |
| Comentarios | Campo libre, opcional |

#### Paso 3 — Plan de pago

Agregar plan de pago con cuotas, monto y fecha, o hacer clic en **"Finalizar sin plan de pago"**.
El plan puede cargarse posteriormente desde la pestaña Cotizaciones.

**Opciones al confirmar:** Descargar cotización (PDF), Ir a las solicitudes, Enviar por correo, Compartir por WhatsApp.

### 2. Generar Reserva

Desde la pestaña **Cotizaciones**, hacer clic en **"Generar reserva"**.

#### Paso 1 — Información avanzada del cliente

| Campo | Ejemplo |
|---|---|
| Nacionalidad | Chileno |
| Región | Metropolitana |
| Comuna | La Reina |
| Estado civil | Soltero |

#### Paso 2 — Datos de la reserva

| Campo | Descripción |
|---|---|
| Fecha de reserva | Fecha en que se realiza la reserva |
| Lista valor UF | Fecha de referencia para el valor de la UF |
| Estacionamientos | Seleccionar del inventario (ej: Nº104, Nº128) |
| Bodega | Seleccionar del inventario (ej: Nº114) |
| Monto reserva | Monto en pesos (ej: $500.000) |
| Banco | Banco con el que se paga (ej: BICE) |
| Método de pago | Ej: Tarjeta de crédito |
| N° de documento | Código del comprobante |

Hacer clic en **"Finalizar"** para confirmar.

### 3. Cargar Plan de Pago

Una vez generada la reserva, aparece el botón **"Cargar plan de pago"** en la pestaña Cotizaciones.

| Campo | Descripción |
|---|---|
| N° de cuotas | Cantidad de cuotas (ej: 20) |
| Valor de cada cuota | Monto en **pesos chilenos** — se convierte a UF automáticamente |
| Fecha primera cuota | Fecha de pago de la primera cuota |
| Método de pago | Ej: Tarjeta de crédito |
| Banco | Ej: Banco Santander Chile |
| Cubrir saldo restante | No = valor exacto / Sí = última cuota cubre el saldo pendiente |

> El valor de cada cuota se ingresa en **pesos chilenos (CLP)**. La columna UF es solo referencial.

Hacer clic en **"Generar cuotas"** para previsualizar la tabla, luego **"Finalizar"** para confirmar.

### 4. Promesar

1. En la pestaña Cotizaciones, hacer clic en los **3 puntos (···)** de la cotización
2. Seleccionar **"Promesar"**
3. Ingresar la fecha de promesa en el modal
4. Hacer clic en **"Confirmar"**

> La cotización cambia de estado a **PROMESADO**.

### 5. Escriturar

1. En la pestaña Cotizaciones, hacer clic en los **3 puntos (···)** de la cotización
2. Seleccionar **"Escriturar"**
3. Ingresar la fecha de escritura en el modal
4. Hacer clic en **"Confirmar"**

> La cotización cambia de estado a **ESCRITURADO**. Este es el paso final del proceso de venta.


# ¿Cómo liberar unidades y eliminar una venta en IMOBI?

Aprende cómo revertir el estado de una unidad y eliminar una venta del sistema.

---

## Liberar una unidad

Para devolver una unidad al estado **Disponible**, primero debes desistir del proceso en el que se encuentra.

### Si la unidad está Reservada — Desistir Reserva

1. Ir a la pestaña **Cotizaciones** del cliente
2. Hacer clic en los **3 puntos (···)** de la cotización
3. Seleccionar **"Desistir Reserva"**
4. Hacer clic en **"Confirmar"**

> La unidad vuelve al estado **Disponible**.

### Si la unidad está Promesada — Desistir Promesa

1. Ir a la pestaña **Cotizaciones** del cliente
2. Hacer clic en los **3 puntos (···)** de la cotización
3. Seleccionar **"Desistir Promesa"**
4. Hacer clic en **"Confirmar"**

> La unidad vuelve al estado **Reservado**. Si necesitas liberarla completamente, realiza también el **Desistir Reserva**.

### Si la unidad está Escriturada — Desistir Escritura

1. Ir a la pestaña **Cotizaciones** del cliente
2. Hacer clic en los **3 puntos (···)** de la cotización
3. Seleccionar **"Desistir Escritura"**
4. Hacer clic en **"Confirmar"**

> La unidad vuelve al estado **Promesado**.

---

## Eliminar venta

Para eliminar por completo una cotización del sistema:

1. Ir a la pestaña **Cotizaciones** del cliente
2. Hacer clic en los **3 puntos (···)** de la cotización
3. Seleccionar **"Eliminar"**
4. Hacer clic en **"Confirmar"**

> **Importante:** Esta acción elimina la cotización de forma permanente y libera la unidad asociada.





### Opciones del menú (···) por cotización

Descargar cotización · Enviar cotización · Descargar carta · Enviar carta ·
Descargar Plan de pago · Enviar plan de pago · Desistir Reserva · Promesar ·
Desistir Promesa · Escriturar · Desistir Escritura · Eliminar · Oportunidad cerrada






---

## Leads

El módulo de Leads permite gestionar, importar y reasignar los leads que ingresan al sistema
desde distintos canales.

**Ruta:** `Menú lateral > Leads` — URL: `{CRM_URL}/leads`

### Listado de Leads

![Leads - Listado](screenshots/crm/crm-leads-lista.png)

Listado de leads con filtros por fecha, estado, proyecto, ejecutivo y canal de origen.

Muestra todos los leads en formato de tabla.

**Filtros disponibles:** fecha, estado, proyecto, ejecutivo asignado, canal de origen.
Permite buscar por nombre, correo o RUT.

### Carga Masiva de Leads

![Leads - Carga Masiva](screenshots/crm/crm-leads-carga.png)

Módulo de carga masiva de leads mediante archivo CSV o Excel con mapeo de campos.

Importación masiva mediante archivo CSV o Excel.
Se mapean los campos del archivo con los campos del sistema.

### Reglas de Reasignación

![Leads - Reglas de Reasignación](screenshots/crm/crm-leads-reglas.png)

Configuración de reglas automáticas de reasignación de leads según criterios definidos.

Define reglas automáticas para asignar leads a ejecutivos según criterios configurables
(proyecto, zona, canal, etc.).

### Historial de Asignaciones

![Leads - Historial de Asignaciones](screenshots/crm/crm-leads-historial.png)

Historial completo de asignaciones y reasignaciones de leads para auditoría.

Registro completo de todas las asignaciones y reasignaciones de leads.
Permite auditar quién recibió cada lead y cuándo.

---

## Inventario

El módulo de Inventario permite consultar el stock disponible de unidades,
estacionamientos y bodegas por proyecto.

### Unidades

![Inventario de Unidades](screenshots/crm/crm-inv-unidades.png)

Inventario de unidades con estado (Disponible, Reservado, Vendido), precio en UF y superficie.

| Campo | Descripción |
|---|---|
| N° | Número de la unidad |
| Tipo | Departamento, Casa, etc. |
| Proyecto | Proyecto al que pertenece |
| Precio | Precio en UF |
| M2 | Superficie en metros cuadrados |
| Orientación | Orientación cardinal |
| Estado | Disponible / Reservado / Vendido |

### Estacionamientos

![Inventario de Estacionamientos](screenshots/crm/crm-inv-estacionamientos.png)

Inventario de estacionamientos con número, piso, tipo, proyecto y estado.

| Campo | Descripción |
|---|---|
| N° | Número identificador |
| Piso | Piso donde se ubica |
| Tipo | Tipo de estacionamiento |
| Proyecto | Proyecto al que pertenece |
| Precio | Precio en UF |
| Estado | Disponible / Reservado / Vendido |

### Bodegas

![Inventario de Bodegas](screenshots/crm/crm-inv-bodegas.png)

Inventario de bodegas con número, piso, tipo, proyecto y estado comercial.

| Campo | Descripción |
|---|---|
| N° | Número identificador |
| Piso | Piso donde se ubica |
| Tipo | Tipo de bodega |
| Proyecto | Proyecto al que pertenece |
| Precio | Precio en UF |
| Estado | Disponible / Reservado / Vendido |

---

## Preguntas Frecuentes

### 💰 Planes y Precios

#### ¿Cuál es el costo de la plataforma?

**Plan Inmobiliaria** — Asiento adicional: 0,25 UF

| N° Proyectos | Usuarios | Límite Bienes | Costo UF | Costo CLP | Dcto. Máx | Precio c/Dcto. CLP |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 3 | 1–20 | 600 | 10 UF | $383.697 | 10% | $345.327 |
| 1 | 3 | 200 | 4 UF | $153.479 | 10% | $138.131 |

**Plan Broker** — Asiento adicional: 0,4 UF

| Usuarios | Límite Bienes | Costo UF | Costo CLP | Dcto. Máx | Precio c/Dcto. CLP |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 0–4 | 60 | 1,6 UF | $61.391 | 10% | $55.252 |
| 5–8 | 120 | 3,2 UF | $122.783 | 10% | $110.505 |
| 9–12 | 240 | 4,8 UF | $184.174 | 10% | $165.757 |
| 13–15 | 360 | 6 UF | $230.218 | 10% | $207.196 |

> La suscripción incluye todas las funcionalidades por proyecto: manejo de prospectos,
> flujo de cotización, carta de oferta y plan de pago. Sin letra chica.

#### Servicios Extra

| Servicio | Costo UF | Observación |
|---|:---:|---|
| Reporte nuevo basado en Sistema | 10 UF | Única vez |
| Perfil Administrador del Sistema | 10 UF/mes | Soporte con dedicación exclusiva |
| Reportes a la medida | 10+ UF | Única vez |
| Planos interactivos | Cotización | A la medida |
| Integraciones con otros sistemas | Cotización | A la medida |

#### ¿Existe una versión gratuita?

No contamos con período de prueba gratuito. Puedes solicitar una **demo personalizada**:
- 📧 ventas@imobi.cl
- 💬 WhatsApp: +56 9 9540 4494

---

### 📦 Límites y Bienes

#### ¿Puedo incluir unidades secundarias como bodegas, estacionamientos o bicicleteros?

Sí. Las unidades secundarias **no ocupan espacio dentro del límite de bienes** y **no tienen costo adicional**.

---

### 💳 Pagos y Facturación

| Pregunta | Respuesta |
|---|---|
| ¿Frecuencia de pago? | Mensual o anual, cargo automático vía Reveniu |
| ¿Emiten factura? | Sí, factura en pesos chilenos por el valor UF del día |
| ¿Varias tarjetas? | Sí, una por proyecto |
| ¿Cobran si elimino un proyecto? | No, los cobros cesan en la siguiente fecha de facturación |

---

### 👤 Usuarios y Permisos

| Tipo de Usuario | Permisos |
|---|---|
| **Administrador** | Acceso completo: cotizaciones, promesas, control de precios, inventarios, usuarios, carga masiva, personalización y reportería avanzada. |
| **Agente de Ventas** | Cotizar, reservar, enviar y descargar cotizaciones, acceder a la bitácora de clientes. |

---

### 🔒 Privacidad y Seguridad

IMOBI garantiza la seguridad mediante un protocolo de encriptación de datos avanzado,
asegurando el cumplimiento de regulaciones de privacidad y el resguardo de la información sensible.

- [Políticas de Privacidad](#)
- [Términos y Condiciones](#)

---

*¿Tienes más preguntas? Contáctanos en ventas@imobi.cl o al WhatsApp +56 9 9540 4494.*

---

*© 2026 IMOBI. Todos los derechos reservados.*