// Arranca el servidor de Django con el Python del entorno virtual (apps/backend/.venv),
// sin necesidad de activarlo. Funciona en Windows, macOS y Linux.
import { spawn } from "node:child_process";
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const raiz = join(dirname(fileURLToPath(import.meta.url)), "..");
const backend = join(raiz, "apps", "backend");
const python =
  process.platform === "win32"
    ? join(backend, ".venv", "Scripts", "python.exe")
    : join(backend, ".venv", "bin", "python");

if (!existsSync(python)) {
  console.error(
    "No se encontró el entorno virtual en apps/backend/.venv.\n" +
      "Créalo con: cd apps/backend && python -m venv .venv && <activar> && pip install -r requirements.txt",
  );
  process.exit(1);
}

const proceso = spawn(python, ["manage.py", "runserver", ...process.argv.slice(2)], {
  cwd: backend,
  stdio: "inherit",
});

proceso.on("exit", (codigo) => process.exit(codigo ?? 0));
for (const senal of ["SIGINT", "SIGTERM"]) {
  process.on(senal, () => proceso.kill(senal));
}
