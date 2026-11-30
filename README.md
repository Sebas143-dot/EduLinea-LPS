# EduLínea — Línea de Productos de Software para plataformas educativas (LMS)

Trabajo de la asignatura **Fábrica de Software** (UTN · FICA): *Diseño de una LPS para el Proyecto Integrador*.

EduLínea es una familia de plataformas de aprendizaje con cuatro productos:

| Producto | Mercado objetivo |
|---|---|
| **EduEscuela** | Unidades educativas: asistencia, portal de padres, app móvil |
| **EduU** | Universidades: SSO, integración con el sistema académico, SCORM, rúbricas, on-premise |
| **EduCursos** | Academias en línea: pagos, suscripciones, certificados verificables, gamificación |
| **EduCorp** | Capacitación empresarial: SSO corporativo, integración con RRHH, analítica |

## Estructura

```
/feature-model   model.xml (FeatureIDE) · diagrama (.dot/.png) · analisis/ (script de validación)
/architecture    Diagrama C4 nivel 2: workspace.dsl (Structurizr) · c4-containers.dot/.png/.svg
/configs         EduEscuela, EduU, EduCursos (.config y .xml de FeatureIDE)
/configs/invalidas  4 configuraciones que violan C1, C5, C6 y C7 (prueba negativa)
/docs            informe.pdf (formato IEEE) · src/ (LaTeX) · figuras/
```

## Resumen del modelo

- 54 características (17 abstractas, 37 concretas) y 8 restricciones transversales (C1–C8).
- Sin *dead features* ni *false-optional features*; 47 087 040 configuraciones válidas.
- Punto de equilibrio económico: 2,11 productos (escenario base).

## Cómo abrir el modelo en FeatureIDE

1. Eclipse → *Help → Eclipse Marketplace* → instalar **FeatureIDE**.
2. *File → New → FeatureIDE Project* (composer **None**).
3. Reemplazar el `model.xml` del proyecto por `feature-model/model.xml` y refrescar (F5).
4. Copiar los archivos de `configs/` a la carpeta `configs/` del proyecto y abrirlos: deben aparecer como válidos.
5. Prueba negativa: abrir los archivos de `configs/invalidas/`. Deben aparecer como *conflicting/invalid*.

> **Nota sobre formatos:** en `.config` solo se listan las features seleccionadas. Una feature ausente queda *indefinida* (no descartada), y FeatureIDE la completa automáticamente si otra la requiere. Por eso las violaciones de tipo *requires* (C1, C7) se entregan solo en `.xml`, que guarda la deselección manual.

## Validación automática (opcional)

```bash
pip install -r feature-model/analisis/requirements.txt
python feature-model/analisis/analizar_modelo.py feature-model/model.xml 2>/dev/null
```

## Compilar el informe

- Local: `cd docs/src && pdflatex main.tex` (formato IEEE emulado).
- Plantilla oficial: subir `docs/src` y `docs/figuras` a Overleaf y compilar `main_ieeetran.tex` (usa `IEEEtran.cls`).

## Integrantes

- Mateo Sebastián Rocha Pupiales (@Sebas143-dot)
- Carlos Daniel Puentestar Chamorro (@cdp122)