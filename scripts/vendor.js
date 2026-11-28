// Copia las librerías de Excel y PDF a www/vendor para que la app exporte sin conexión.
const fs = require("fs"), path = require("path");
const libs = [["xlsx", "dist/xlsx.full.min.js", "xlsx.full.min.js"], ["pdf-lib", "dist/pdf-lib.min.js", "pdf-lib.min.js"]];
for (const [pkg, rel, out] of libs) {
  const src = path.join(__dirname, "..", "node_modules", pkg, rel);
  const dst = path.join(__dirname, "..", "www", "vendor", out);
  if (fs.existsSync(src)) { fs.mkdirSync(path.dirname(dst), { recursive: true }); fs.copyFileSync(src, dst); console.log(pkg + " copiado a www/vendor"); }
  else if (fs.existsSync(dst)) console.log(pkg + ": se usa la copia incluida en www/vendor");
  else console.warn("No se encontró node_modules/" + pkg + ": ejecuta npm install");
}
