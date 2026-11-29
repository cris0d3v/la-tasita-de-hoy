# Instalar y empaquetar el cliente JS / TypeScript

El paquete npm `la-tasita-de-hoy` es independiente: solo publica `index.js`, `index.d.ts` y este `README.md` (campo `files` del `package.json`). No incluye tests, configuración ni otras carpetas del repositorio.

## Desde el proyecto local

```bash
npm install ./lib/js
```

## Generar el tarball local

Desde la raíz del repo (el destino debe existir):

```bash
mkdir npkgs
npm pack ./lib/js --pack-destination ./npkgs
```

Debe aparecer `./npkgs/la-tasita-de-hoy-1.0.0.tgz`. Puedes revisar su contenido sin instalar:

```bash
tar -tf ./npkgs/la-tasita-de-hoy-1.0.0.tgz
```

## Probar la instalación local en otro proyecto

Desde la raíz del repo:

```bash
mkdir demo-js
cd demo-js
npm init -y
npm install ../npkgs/la-tasita-de-hoy-1.0.0.tgz
node --input-type=module -e "import { getUsdRate } from 'la-tasita-de-hoy'; console.log(getUsdRate())"
```

En Windows con PowerShell, si `npm.ps1` está bloqueado, usa `cmd /c npm ...`.

Leer no requiere Python. Para `refresh()`, define `BCV_CORE` o `BCV_FETCH_COMMAND`; el paquete no contiene el descargador.

## Publicar en npm

```bash
npm publish ./npkgs/la-tasita-de-hoy-1.0.0.tgz --access public
```

Antes necesitas `npm login` y que el nombre no esté ocupado. Para probar sin publicar:

```bash
npm publish ./npkgs/la-tasita-de-hoy-1.0.0.tgz --dry-run
```
