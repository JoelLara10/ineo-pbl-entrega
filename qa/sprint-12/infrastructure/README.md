# Infraestructura sintética de Sprint 12

Terraform administra solo el contenedor y volumen MongoDB del entorno local `ineo-test-s12-joel`, publicado en loopback `127.0.0.1:27122`. Nunca apunta a Render, Vercel ni a una base productiva. Revisa siempre `terraform plan`; el estado y los planes no se deben subir al repositorio.

```powershell
terraform init -backend=false -input=false
terraform fmt -check -recursive
terraform validate
terraform test
terraform plan -input=false
```

Aplicar o destruir requiere una revisión del plan y confirmación del operador que tenga Docker activo. Antes de destruir, conserva el estado local y verifica que el plan enumere exclusivamente `ineo-test-s12-joel` y su volumen sintético. La campaña automatizada de OAT usa Compose con recursos temporales independientes y no ejecuta `terraform apply`.

