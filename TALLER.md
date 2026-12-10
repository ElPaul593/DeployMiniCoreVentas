# Taller Argo Rollouts

Laboratorio local en Minikube. Construir las imágenes desde la raíz:

```powershell
docker build --build-arg APP_VERSION=v1 -t minicore-ventas:v1 .
docker build --build-arg APP_VERSION=v2 -t minicore-ventas:v2 .
docker build --build-arg APP_VERSION=v2-error --build-arg SIMULATE_ERROR=true -t minicore-ventas:v2-error .
minikube image load minicore-ventas:v1
minikube image load minicore-ventas:v2
minikube image load minicore-ventas:v2-error
```

Con Argo CD y el controlador Argo Rollouts instalados, ejecutar `kubectl apply -f argocd/applications.yml`. Sincronizar Canary primero. Cambiar únicamente la etiqueta v1 a v2 en su manifiesto, hacer commit y push, refrescar y sincronizar. Esperar cada pausa de 60 segundos y luego promover manualmente con `kubectl argo rollouts promote minicore-canary -n minicore`. Validar 20/40/60/80/100%. El peso representa proporciones objetivo de pods, no porcentajes HTTP exactos.

Para rollback, desplegar v2-error del mismo modo. El formulario POST / devuelve HTTP 500 en esa imagen. Abortar con `kubectl argo rollouts abort minicore-canary -n minicore` y restaurar la revisión estable con `kubectl argo rollouts undo minicore-canary -n minicore --to-revision=<revision-estable>` (consultar history antes). Revertir el commit defectuoso en Git y sincronizar.

Para Blue-Green, sincronizar v1 primero, cambiar a v2, subir y sincronizar. Verificar el servicio minicore-active (v1) y minicore-preview (v2) mediante /version desde dentro del clúster. Promover con `kubectl argo rollouts promote minicore-bluegreen -n minicore`; comprobar Active v2. Las imágenes se cargan localmente, por eso imagePullPolicy es Never. SQLite se inicializa por pod; no es persistencia compartida de producción.
