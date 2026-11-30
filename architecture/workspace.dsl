/*
 * Arquitectura de referencia de la LPS EduLínea — C4 Nivel 2 (Contenedores)
 * Renderizar en https://structurizr.com/dsl o con Structurizr Lite.
 * Los elementos con tag "VP" son puntos de variación (se despliegan/activan según la configuración).
 */
workspace "EduLínea LPS" "Arquitectura de referencia de la línea de productos LMS" {
  model {
    estudiante = person "Estudiante"
    docente = person "Docente / Instructor"
    admin = person "Administrador del tenant"
    representante = person "Representante" "Accede si PortalPadres está activo" "VP"

    idp = softwareSystem "Proveedor de identidad" "LDAP/SAML institucional, Google/Microsoft" "Externo"
    pasarelas = softwareSystem "Pasarelas de pago" "PayPhone, PayPal" "Externo"
    mensajeria = softwareSystem "Mensajería externa" "SMTP, Firebase Cloud Messaging, SMS" "Externo"
    video = softwareSystem "Videoconferencia" "Zoom, Google Meet, Jitsi" "Externo"
    sis = softwareSystem "SIS / RRHH institucional" "" "Externo"

    edulinea = softwareSystem "Plataforma EduLínea" "Núcleo común + variantes" {
      web = container "Aplicación Web" "UI modular; menús según features activas" "Angular SPA"
      movil = container "App Móvil" "VP AppMovil — build flavors" "Flutter" "VP"
      gateway = container "API Gateway" "Ruteo, JWT; TenantResolver solo en perfil CloudSaaS" "Spring Cloud Gateway"
      core = container "Core LMS API" "Usuarios, Cursos, Evaluación, Calificaciones. Strategy (auth, grading), plugin registry (contenidos), feature toggles" "Spring Boot (monolito modular)"
      notificaciones = container "Servicio de Notificaciones" "Canales Email/Push/SMS — Strategy + Adapter" "Spring Boot"
      pagos = container "Servicio de Pagos" "VP Monetizacion — PaymentGateway Adapter" "Spring Boot" "VP"
      analitica = container "Servicio de Analítica" "VP Analitica — perfil de despliegue" "Python FastAPI" "VP"
      integracion = container "Servicio de Integración" "VP Integraciones — Adapter condicional" "Spring Boot" "VP"
      envivo = container "Módulo Clases en Vivo y Certificados" "VP ClasesEnVivo (Adapter XOR) y Certificados (Strategy)" "Spring Boot plugin" "VP"
      db = container "Base de datos" "Schema por tenant (CloudSaaS) o única (OnPremise)" "PostgreSQL" "Database"
      objetos = container "Almacén de objetos" "Videos, documentos, paquetes SCORM" "MinIO / S3" "Database"
      broker = container "Broker de eventos" "Eventos de dominio" "RabbitMQ" "Queue"
    }

    estudiante -> web "Usa"
    estudiante -> movil "Usa"
    docente -> web "Usa"
    admin -> web "Configura"
    representante -> movil "Consulta asistencia y notas"
    web -> gateway "HTTPS/JSON"
    movil -> gateway "HTTPS/JSON"
    gateway -> core "REST"
    gateway -> pagos "REST" "" "VP"
    gateway -> analitica "REST" "" "VP"
    gateway -> envivo "REST" "" "VP"
    core -> db "JPA"
    core -> objetos "S3 API"
    core -> broker "Publica eventos"
    core -> idp "OIDC / SAML / LDAP"
    broker -> notificaciones "Consume"
    broker -> analitica "Consume" "" "VP"
    broker -> integracion "Consume" "" "VP"
    pagos -> broker "Publica pagos" "" "VP"
    envivo -> db "JPA" "" "VP"
    notificaciones -> mensajeria "SMTP / HTTPS"
    pagos -> pasarelas "HTTPS" "" "VP"
    envivo -> video "API" "" "VP"
    integracion -> sis "REST / SOAP" "" "VP"
  }
  views {
    container edulinea "C4-L2" {
      include *
      autolayout tb
    }
    styles {
      element "Person" { shape person; background #08427b; color #ffffff }
      element "Container" { background #438dd5; color #ffffff }
      element "Externo" { background #999999; color #ffffff }
      element "Database" { shape cylinder }
      element "Queue" { shape pipe }
      element "VP" { border dashed; stroke #e67e22; strokeWidth 6 }
      relationship "VP" { dashed true }
    }
  }
}
